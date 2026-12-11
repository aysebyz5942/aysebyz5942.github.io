(function () {
  const BASE = document.currentScript.dataset.base || "";
  const box = document.getElementById("wotd");
  if (!box) return;

  // today's date in Turkey time -> day number
  const ymd = new Date().toLocaleDateString("en-CA", {timeZone: "Europe/Istanbul"});
  const [y, m, d] = ymd.split("-").map(Number);
  const day = Math.floor(Date.UTC(y, m - 1, d) / 86400000);

  fetch(BASE + "/wotd.json").then(r => r.json()).then(list => {
    if (!list.length) return;
    const w = list[day % list.length];
    const el = (tag, cls, text) => {
      const n = document.createElement(tag);
      if (cls) n.className = cls;
      if (text) n.textContent = text;
      return n;
    };
    const title = el("a", "wotd-word", w.w);
    title.href = BASE + "/es-anlamli/" + w.s + "/";
    box.appendChild(title);
    box.appendChild(el("div", "type", w.t));
    box.appendChild(el("p", "def", w.d));
    const syns = el("p", "syns");
    for (const s of w.y) syns.appendChild(el("span", "syn", s));
    box.appendChild(syns);
    box.appendChild(el("p", "ex", w.e));
    box.hidden = false;
  }).catch(() => {});
})();