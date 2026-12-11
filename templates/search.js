(function () {
  const BASE = document.currentScript.dataset.base || "";
  const form = document.getElementById("sf");
  const input = document.getElementById("q");
  const out = document.getElementById("res");
  if (!form || !input) return;
  if (document.body.classList.contains("home")) input.focus();

  const MAP = {"ç":"c","ğ":"g","ı":"i","ö":"o","ş":"s","ü":"u","â":"a","î":"i","û":"u"};
  const fold = s => s.replace(/I/g, "ı").replace(/İ/g, "i").toLowerCase()
                     .replace(/[çğıöşüâîû]/g, c => MAP[c]);

  let idx = null;
  const load = () => idx || (idx = fetch(BASE + "/search-index.json").then(r => r.json()));
  input.addEventListener("focus", load);

  const url = x => BASE + "/es-anlamli/" + x.s + "/";

  function show(list, msg) {
    out.textContent = "";
    if (msg) {
      const d = document.createElement("div");
      d.className = "msg";
      d.textContent = msg;
      out.appendChild(d);
    }
    for (const x of list) {
      const a = document.createElement("a");
      a.href = url(x);
      a.textContent = x.w;
      out.appendChild(a);
    }
  }

  // exact first, then prefix, then contains (index is pre-sorted by length)
  function rank(data, q) {
    const exact = [], pre = [], sub = [];
    for (const x of data) {
      if (x.k === q) exact.push(x);
      else if (x.k.startsWith(q)) pre.push(x);
      else if (sub.length < 10 && x.k.includes(q)) sub.push(x);
    }
    return exact.concat(pre, sub).slice(0, 10);
  }

  // edit distance (typos)
  function lev(a, b) {
    let prev = Array.from({length: b.length + 1}, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i];
      for (let j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1,
                          prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      }
      prev = cur;
    }
    return prev[b.length];
  }

  function similar(data, q) {
    const maxD = q.length <= 3 ? 1 : 2;
    const scored = [];
    for (const x of data) {
      if (Math.abs(x.k.length - q.length) > maxD) continue;
      const d = lev(x.k, q);
      if (d <= maxD) scored.push([d, x]);
    }
    scored.sort((a, b) => a[0] - b[0]);
    return scored.map(s => s[1]);
  }

  // live suggestions while typing
  input.addEventListener("input", async () => {
    const q = fold(input.value.trim());
    if (!q) { out.textContent = ""; return; }
    show(rank(await load(), q));
  });

  // search button / Enter
  form.addEventListener("submit", async e => {
    e.preventDefault();
    const raw = input.value.trim();
    const q = fold(raw);
    if (!q) return;
    const data = await load();
    const exact = data.find(x => x.k === q);
    if (exact) { location.href = url(exact); return; }

    const seen = new Set(), list = [];
    for (const x of similar(data, q).concat(rank(data, q))) {
      if (!seen.has(x.s)) { seen.add(x.s); list.push(x); }
    }
    const top = list.slice(0, 10);
    show(top, top.length
      ? "“" + raw + "” bulunamadı. Benzer kelimeler:"
      : "“" + raw + "” bulunamadı.");
  });

  document.addEventListener("click", e => {
    if (!form.contains(e.target) && !out.contains(e.target)) out.textContent = "";
  });
})();