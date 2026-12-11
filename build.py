import sqlite3, os, re, json, shutil
from collections import defaultdict, Counter
from jinja2 import Environment, FileSystemLoader

# ---- Settings ----
SITE_URL = "https://aysebyz5942.github.io"   # change later
BASE = ""            # "" for domain root; "/reponame" for a GitHub project page
INCLUDE_IDIOMS = True
ARCHAIC_WORDS = {"ab", "âb"}
POS_LABELS = {"n": "isim", "v": "fiil", "a": "sıfat", "b": "zarf",
              "i": "deyim/atasözü", "r": "zamir", "c": "bağlaç", "p": "edat"}

# ---- Turkish helpers ----
def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()

def ascii_fold(s):
    t = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")
    return tr_lower(s).translate(t)

def slugify(key):
    s = re.sub(r"\s+", "-", key.strip())
    return re.sub(r"[^a-z0-9-]", "", s).strip("-")

def is_archaic(w):
    return w in ARCHAIC_WORDS or any(c in w for c in "âîûÂÎÛ")

# ---- Load data ----
db = sqlite3.connect("words.db")
synsets = {sid: (pos, d, e) for sid, pos, d, e in
           db.execute("SELECT id, pos, definition, example FROM synsets")}
by_syn = defaultdict(list)    # synset_id -> [words]
by_key = defaultdict(list)    # word_key -> [(word, synset_id, sense_no)]
for sid, word, key, sense_no in db.execute(
        "SELECT synset_id, word, word_key, sense_no FROM senses"):
    by_syn[sid].append(word)
    by_key[key].append((word, sid, sense_no or 99))

# ---- Build page data ----
pages = {}
for key, entries in by_key.items():
    slug = slugify(key)
    if not slug:
        continue
    meanings = []
    for word, sid, sense_no in sorted(entries, key=lambda e: e[2]):
        pos, definition, example = synsets[sid]
        if pos == "i" and not INCLUDE_IDIOMS:
            continue
        others = []
        for w in by_syn[sid]:
            if w != word and w not in others and slugify(ascii_fold(w)) != slug:
                others.append(w)
        if others:
            meanings.append({"word": word, "pos": POS_LABELS.get(pos, pos),
                             "definition": definition, "example": example,
                             "synonyms": others})
    if not meanings:
        continue

    # show each synonym only once per page
    seen, final = set(), []
    for m in meanings:
        new = [s for s in m["synonyms"] if s not in seen]
        if not new:
            continue
        seen.update(new)
        new.sort(key=is_archaic)          # normal words first, archaic last
        m["synonyms"] = new
        final.append(m)
    if not final:
        continue
    title = Counter(m["word"] for m in final).most_common(1)[0][0]
    pages[slug] = {"key": key, "title": title, "meanings": final}

def word_slug(word):
    s = slugify(ascii_fold(word))
    return s if s in pages else None

# ---- Render ----
env = Environment(loader=FileSystemLoader("templates"), autoescape=True)
env.globals.update(word_slug=word_slug, is_archaic=is_archaic,
                   base=BASE, site=SITE_URL + BASE)
word_tpl = env.get_template("word.html")
index_tpl = env.get_template("index.html")
notfound_tpl = env.get_template("404.html")

shutil.rmtree("dist", ignore_errors=True)
os.makedirs("dist/es-anlamli")

def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

search_index = []
for slug, p in pages.items():
    os.makedirs(f"dist/es-anlamli/{slug}", exist_ok=True)
    write(f"dist/es-anlamli/{slug}/index.html", word_tpl.render(slug=slug, p=p))
    search_index.append({"w": p["title"], "s": slug, "k": p["key"]})
search_index.sort(key=lambda x: (len(x["k"]), x["k"]))
import random

# ---- Popular words (edit this list by hand for now) ----
POPULAR_WORDS = ["güzel", "sevgi", "mutlu", "hızlı", "merhaba"]

popular = []
for w in POPULAR_WORDS:
    s = slugify(ascii_fold(w))
    if s in pages:
        popular.append({"s": s, "w": pages[s]["title"]})
    else:
        print(f"Warning: popular word '{w}' has no page")

# ---- Word-of-the-day candidates ----
WOTD_COUNT = 1000
candidates = []
for slug, p in pages.items():
    m = p["meanings"][0]
    if m["pos"] == "deyim/atasözü" or " " in p["title"] or is_archaic(p["title"]):
        continue
    if not m["definition"] or not m["example"]:
        continue
    syns = [s for s in m["synonyms"] if not is_archaic(s)]
    if len(syns) < 2:
        continue
    candidates.append({"s": slug, "w": p["title"], "t": m["pos"],
                       "d": m["definition"], "e": m["example"], "y": syns[:5]})
candidates.sort(key=lambda c: c["s"])
random.Random(2026).shuffle(candidates)      # fixed seed: same order every build
candidates = candidates[:WOTD_COUNT]
write("dist/wotd.json", json.dumps(candidates, ensure_ascii=False, separators=(",", ":")))
shutil.copy("templates/home.js", "dist/home.js")

write("dist/index.html", index_tpl.render(popular=popular))
#write("dist/index.html", index_tpl.render())
write("dist/404.html", notfound_tpl.render())
write("dist/search-index.json",
      json.dumps(search_index, ensure_ascii=False, separators=(",", ":")))
write("dist/robots.txt",
      f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}{BASE}/sitemap.xml\n")
write("dist/.nojekyll", "")
shutil.copy("templates/style.css", "dist/style.css")
shutil.copy("templates/search.js", "dist/search.js")

urls = [f"{SITE_URL}{BASE}/"] + [f"{SITE_URL}{BASE}/es-anlamli/{s}/" for s in pages]
write("dist/sitemap.xml",
      '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>")
print(f"Built {len(pages)} pages")

#python build.py
#python -m http.server -d dist