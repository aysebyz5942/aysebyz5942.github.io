import sqlite3, sys
import xml.etree.ElementTree as ET

def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()

def ascii_fold(s):
    table = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")
    return tr_lower(s).translate(table)

xml_path = sys.argv[1]
db = sqlite3.connect("words.db")
db.executescript("""
DROP TABLE IF EXISTS synsets;
DROP TABLE IF EXISTS senses;
CREATE TABLE synsets (id TEXT PRIMARY KEY, pos TEXT, definition TEXT, example TEXT);
CREATE TABLE senses (
    synset_id TEXT, word TEXT, word_key TEXT, sense_no INTEGER, grp TEXT
);
""")

n_syn = n_sense = 0
for _, el in ET.iterparse(xml_path, events=("end",)):
    if el.tag != "SYNSET":
        continue
    sid = el.findtext("ID")
    pos = el.findtext("POS")
    definition = el.findtext("DEF")
    example = el.findtext("EXAMPLE")

    literals = []
    for lit in el.findall("SYNONYM/LITERAL"):
        word = (lit.text or "").strip()
        if not word or (word.startswith("(") and word.endswith(")")):
            continue  # skip placeholder categories like "(zaman)"
        sense_no = lit.findtext("SENSE")
        grp = lit.findtext("GROUP")
        literals.append((sid, word, ascii_fold(word),
                         int(sense_no) if sense_no else None, grp))

    if literals:
        db.execute("INSERT INTO synsets VALUES (?,?,?,?)",
                   (sid, pos, definition, example))
        db.executemany("INSERT INTO senses VALUES (?,?,?,?,?)", literals)
        n_syn += 1
        n_sense += len(literals)
    el.clear()  # free memory

db.execute("CREATE INDEX idx_senses_key ON senses(word_key)")
db.execute("CREATE INDEX idx_senses_syn ON senses(synset_id)")
db.commit()
print(f"Imported {n_syn} synsets, {n_sense} word entries")