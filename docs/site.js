// Sambidhancheck: the project page. Hero crossfade, entrances, the menu, and the reader of every article and schedule.
(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const DEV = "०१२३४५६७८९";
  const dev = n => String(n).replace(/[0-9]/g, d => DEV[d]);

  /* ---------- menu on the phone ---------- */
  const menu = $(".menu-word"), links = $("#links");
  menu.addEventListener("click", () => {
    const open = links.classList.toggle("open");
    menu.setAttribute("aria-expanded", open);
  });
  links.addEventListener("click", e => { if (e.target.closest("a")) { links.classList.remove("open"); menu.setAttribute("aria-expanded", false); } });

  /* ---------- hero: the same first page in three editions ---------- */
  const frames = $$(".hero-view .frame");
  const caption = $("[data-caption]");
  const captions = [
    "Page one, as promulgated on 3 Asoj 2072.",
    "Page one after the First Amendment, as the Ministry of Law printed it in 2073.",
    "Page one in the Law Commission's edition of Bhadra 2081, listing both amendments.",
  ];
  if (!reduce && frames.length > 1) {
    let k = 0;
    setInterval(() => {
      if (document.hidden) return;
      frames[k].classList.remove("is-on");
      k = (k + 1) % frames.length;
      frames[k].classList.add("is-on");
      caption.textContent = captions[k];
    }, 6400);
  }

  /* ---------- entrances ---------- */
  const risers = $$("[data-rise]");
  risers.forEach(el => { if (el.matches("h2, p") || !el.children.length) el.classList.add("solo"); });
  if ("IntersectionObserver" in window && !reduce) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }), { rootMargin: "0px 0px -8% 0px" });
    risers.forEach(el => io.observe(el));
  } else risers.forEach(el => el.classList.add("in"));

  /* ---------- the reader: the preamble, articles 1 to 308, then schedules 1 to 9 ---------- */
  const reading = $("#reading"), art = $("#art"), part = $("#part"), find = $("#find"), results = $("#results");
  const state = { key: "286", view: "lc" };
  let data = null, items = [];
  const at = new Map();
  const ACT = { 1: "the First Amendment, 2072", 2: "the Second Amendment, 2077" };
  const isS = a => a.s != null;
  const name = a => isS(a) ? `Schedule ${a.s}` : a.n === 0 ? "Preamble" : `Article ${a.n}`;
  const what = a => isS(a) ? "schedule" : "article";

  const fromHash = () => {
    const m = /^#reader:(\d+|s[1-9]):(2072|now|lc)$/.exec(location.hash);
    if (m) { state.key = m[1][0] === "s" ? m[1] : String(Math.min(308, +m[1])); state.view = m[2]; return true; }
    return false;
  };

  const shown = a => a[state.view].filter(p => p[0] !== "-").map(p => p[1]).join("").replace(/\s+/g, " ");

  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  const ne = text => Object.assign(el("span", null, text), { lang: "ne" });
  const same = a => a.edits.length > 0 && a.edits.every(e => e.same);

  function legend(a) {
    const p = el("p", "legend");
    if (state.view === "2072") p.textContent = "The text as promulgated on 3 Asoj 2072.";
    else if (state.view === "now") {
      if (same(a)) p.textContent = `The Second Amendment replaced this ${what(a)} with one in the same words, and Lean checks that its letters are the 2072 text's. What it changed is the emblem's picture.`;
      else if (a.edits.length) p.innerHTML = "As amended. <del>Struck</del> words were taken out by an amendment, <ins>underlined</ins> words put in. Lean checks that the result is the Ministry of Law's current text.";
      else p.textContent = `No amendment has changed this ${what(a)}. Lean checks that this is the Ministry of Law's current text, letter for letter.`;
    } else {
      if (a.lcDiffers) p.innerHTML = "The Law Commission's text against the law. <del>Struck</del>: the law's words it leaves out. <ins>Underlined</ins>: words it prints that the law does not have. Spacing is not compared.";
      else p.textContent = "Here the Law Commission's text is the law's, letter for letter.";
    }
    return p;
  }

  // Schedule 3 is a picture with a note under it. The Second Amendment replaced the picture.
  function emblems() {
    const f = el("div", "emblems");
    for (const [src, w, h, cap] of [["assets/emblem-2072.png", 229, 195, "As promulgated, 2072"],
                                    ["assets/emblem-2077.png", 331, 287, "Since the Second Amendment, 2077"]]) {
      const fig = el("figure");
      fig.append(Object.assign(el("img"), { src, width: w, height: h, loading: "lazy", alt: `The national emblem of Nepal, ${cap.toLowerCase()}` }),
                 el("figcaption", null, cap));
      f.append(fig);
    }
    return f;
  }

  function render() {
    const a = items[at.get(state.key)];
    if (!a) return;
    art.value = isS(a) ? "" : a.n;
    part.value = isS(a) ? `s${a.s}` : `p${a.part}`;
    $$('input[name="view"]').forEach(r => { r.checked = r.value === state.view; });
    reading.replaceChildren();
    const h = el("h3");
    h.append(a.n === 0 ? "The preamble: " : `${name(a)}: `, ne(a.n === 0 ? "प्रस्तावना" : a.title));
    const meta = el("p", "meta");
    if (isS(a)) meta.append(`Schedule ${a.s} of 9, after the articles`);
    else if (a.n === 0) meta.append("Before Part 1");
    else meta.append(`Part ${a.part}: `, ne(data.parts.find(p => p.n === a.part).title));
    for (const n of [...new Set(a.edits.map(e => e.act))]) {
      const secs = [...new Set(a.edits.filter(e => e.act === n).map(e => e.sec))];
      meta.append(`. ${same(a) ? "Replaced" : "Amended"} by ${ACT[n]}, section${secs.length > 1 ? "s" : ""} `, ne(secs.join(", ")));
    }
    meta.append(".");
    const text = el("div", "text"); text.lang = "ne";
    let para = el("p");
    const push = () => {
      const t = para.textContent.trim();
      if (t) { if (/^\([०-९]+\)/.test(t)) para.className = "sub"; else if (/^\([क-ह]\)/.test(t)) para.className = "clause"; text.append(para); }
      para = el("p");
    };
    for (const [k, t] of a[state.view]) {
      t.split("\n").forEach((chunk, j) => {
        if (j > 0) push();
        if (!chunk) return;
        if (k === "=" || state.view === "2072") para.append(chunk);
        else para.append(el(k === "-" ? "del" : "ins", null, chunk));
      });
    }
    push();
    if (a.s === 3) text.insertBefore(emblems(), text.children[3] || null);   // after the heading, articles and title
    reading.append(h, meta, legend(a), text);
  }

  function search() {
    const q = find.value.trim().replace(/\s+/g, " ");
    results.replaceChildren();
    if (q.length < 2 || !data) return;
    const hits = [];
    for (const a of items) {
      const t = shown(a), i = t.indexOf(q);
      if (i >= 0) hits.push([a, t, i]);
    }
    const head = el("p", null, hits.length ? `Found in ${hits.length} place${hits.length > 1 ? "s" : ""}${hits.length > 40 ? "; the first 40:" : "."}` : "Not in this edition.");
    results.append(head);
    for (const [a, t, i] of hits.slice(0, 40)) {
      const b = el("button"); b.type = "button";
      b.append(el("b", null, name(a)), " ");
      const s = ne("…" + t.slice(Math.max(0, i - 30), i));
      s.append(el("mark", null, q), t.slice(i + q.length, i + q.length + 30) + "…");
      b.append(s);
      b.addEventListener("click", () => { state.key = a.key; render(); remember(); if (!matchMedia("(min-width: 761px)").matches) reading.scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); });
      results.append(b);
    }
  }

  const remember = () => history.replaceState(null, "", `#reader:${state.key}:${state.view}`);
  const go = i => { state.key = items[Math.min(items.length - 1, Math.max(0, i))].key; render(); remember(); };

  $$("[data-step]").forEach(b => b.addEventListener("click", () => { if (data) go(at.get(state.key) + +b.dataset.step); }));
  art.addEventListener("change", () => { if (art.value !== "" && data) go(at.get(String(Math.min(308, Math.max(0, art.value | 0))))); });
  part.addEventListener("change", () => {
    const v = part.value;
    const a = v[0] === "s" ? items[at.get(v)] : items.find(x => !isS(x) && x.part === +v.slice(1));
    if (a) go(at.get(a.key));
  });
  $$('input[name="view"]').forEach(r => r.addEventListener("change", () => { state.view = r.value; render(); remember(); search(); }));
  let timer;
  find.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(search, 150); });
  $$("[data-open]").forEach(a => a.addEventListener("click", () => {
    const [k, v] = a.dataset.open.split(":"); state.key = k; state.view = v; if (data) { render(); search(); }
    setTimeout(remember, 0);
  }));

  const opened = fromHash();
  fetch("data/articles.json?v=be64ef5673").then(r => r.json()).then(d => {
    data = d;
    items = [...d.articles.map(a => ({ ...a, key: String(a.n) })), ...d.schedules.map(a => ({ ...a, key: `s${a.s}` }))];
    items.forEach((a, i) => at.set(a.key, i));
    for (const p of d.parts) {
      const o = el("option"); o.value = `p${p.n}`;
      o.textContent = p.n === 0 ? "Preamble" : `Part ${p.n}: ${p.title}`;
      part.append(o);
    }
    const g = Object.assign(el("optgroup"), { label: "Schedules" });
    for (const a of d.schedules) {
      const o = el("option"); o.value = `s${a.s}`; o.textContent = `Schedule ${a.s}: ${a.title}`; g.append(o);
    }
    part.append(g);
    render();
    if (opened) $("#reader").scrollIntoView();
  }).catch(() => {
    reading.replaceChildren(el("p", "reading-note", "The texts could not be loaded. They are in the repository's data folder."));
  });
})();
