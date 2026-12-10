// Leanbidhan: the project page. Hero crossfade, entrances, the findings deck, and the reader.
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

  /* ---------- findings: cards that fold into spines ---------- */
  const section = $(".findings"), deck = $("[data-deck]"), cards = $$(".finding", deck);
  const wide = matchMedia("(min-width: 1200px)");   // a full card and four spines need the room
  const SP = 120;
  let pinned = false;
  const span = () => section.offsetHeight - innerHeight;
  const place = () => {
    if (!pinned) return;
    const total = span(), r = section.getBoundingClientRect();
    const p = Math.min(Math.max(-r.top / total, 0), 1) * (cards.length - 1);
    const W = deck.clientWidth, CW = Math.min(620, W - (cards.length - 1) * SP);
    const a = Math.min(Math.floor(p), cards.length - 1), f = p - a;
    cards.forEach((c, i) => {
      let x, w = CW;
      if (i < a) { x = i * SP; w = SP; }
      else if (i === a) { x = i * SP; w = CW + (SP - CW) * f; }
      else if (i === a + 1) { const wa = CW + (SP - CW) * f; x = a * SP + wa + (1 - f) * (W - a * SP - CW); }
      else x = W;
      c.style.transform = `translateX(${x}px)`;
      c.style.width = `${w}px`;
      c.classList.toggle("is-folding", w < CW - 1);
      c.classList.toggle("is-spine", w < CW * 0.55);
    });
  };
  const goTo = i => {
    const top = section.getBoundingClientRect().top + scrollY + (i / (cards.length - 1)) * span();
    scrollTo({ top: top + 2, behavior: reduce ? "auto" : "smooth" });
  };
  const setPinned = () => {
    pinned = wide.matches && !reduce;
    document.documentElement.classList.toggle("pinned", pinned);
    cards.forEach(c => { if (!pinned) { c.style.transform = ""; c.style.width = ""; c.classList.remove("is-spine", "is-folding"); } });
    place();
  };
  wide.addEventListener("change", setPinned);
  addEventListener("scroll", () => requestAnimationFrame(place), { passive: true });
  addEventListener("resize", place);
  cards.forEach((c, i) => {
    c.addEventListener("click", e => { if (pinned && c.classList.contains("is-spine") && !e.target.closest("a")) goTo(i); });
    c.addEventListener("focusin", () => { if (pinned) goTo(i); });
  });
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href^="#finding-"]');
    if (!a || !pinned) return;
    const i = cards.findIndex(c => "#" + c.id === a.getAttribute("href"));
    if (i >= 0) { e.preventDefault(); goTo(i); }
  });
  setPinned();

  /* ---------- the reader ---------- */
  const reading = $("#reading"), art = $("#art"), part = $("#part"), find = $("#find"), results = $("#results");
  const state = { n: 286, view: "lc" };
  let data = null, byN = new Map();

  const fromHash = () => {
    const m = /^#reader:(\d+):(2072|now|lc)$/.exec(location.hash);
    if (m) { state.n = Math.min(308, +m[1]); state.view = m[2]; return true; }
    return false;
  };

  const shown = a => a[state.view].filter(p => p[0] !== "-").map(p => p[1]).join("").replace(/\s+/g, " ");

  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };

  function legend(a) {
    const p = el("p", "legend");
    if (state.view === "2072") p.textContent = "The text as promulgated on 3 Asoj 2072.";
    else if (state.view === "now") {
      if (a.edits.length) p.innerHTML = "As amended. <del>Struck</del> words were taken out by an amendment, <ins>underlined</ins> words put in. Lean checks that the result is the Ministry of Law's current text.";
      else p.textContent = "No amendment has changed this article. Lean checks that this is the Ministry of Law's current text, letter for letter.";
    } else {
      if (a.lcDiffers) p.innerHTML = "The Law Commission's text against the law. <del>Struck</del>: the law's words it leaves out. <ins>Underlined</ins>: words it prints that the law does not have. Spacing is not compared.";
      else p.textContent = "Here the Law Commission's text is the law's, letter for letter.";
    }
    return p;
  }

  function render() {
    const a = byN.get(state.n);
    if (!a) return;
    art.value = state.n;
    part.value = a.part;
    $$('input[name="view"]').forEach(r => { r.checked = r.value === state.view; });
    reading.replaceChildren();
    const h = el("h3");
    if (a.n === 0) h.append("The preamble: ", Object.assign(el("span", null, "प्रस्तावना"), { lang: "ne" }));
    else h.append(`Article ${a.n}: `, Object.assign(el("span", null, a.title), { lang: "ne" }));
    const pt = data.parts.find(p => p.n === a.part);
    const meta = el("p", "meta");
    const bits = [a.n === 0 ? "Before Part 1" : `Part ${a.part}: `];
    meta.append(bits[0]);
    if (a.n !== 0) meta.append(Object.assign(el("span", null, pt.title), { lang: "ne" }));
    if (a.edits.length) meta.append(`. Amended by the First Amendment, 2072, section${a.edits.length > 1 ? "s" : ""} ${[...new Set(a.edits.map(e => e.sec))].join(", ")}.`);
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
    reading.append(h, meta, legend(a), text);
  }

  function search() {
    const q = find.value.trim().replace(/\s+/g, " ");
    results.replaceChildren();
    if (q.length < 2 || !data) return;
    const hits = [];
    for (const a of data.articles) {
      const t = shown(a), i = t.indexOf(q);
      if (i >= 0) hits.push([a, t, i]);
    }
    const head = el("p", null, hits.length ? `Found in ${hits.length} article${hits.length > 1 ? "s" : ""}${hits.length > 40 ? "; the first 40:" : "."}` : "Not in this edition.");
    results.append(head);
    for (const [a, t, i] of hits.slice(0, 40)) {
      const b = el("button"); b.type = "button";
      b.append(el("b", null, a.n === 0 ? "Preamble" : `Article ${a.n}`), " ");
      const s = Object.assign(el("span"), { lang: "ne" });
      s.append("…" + t.slice(Math.max(0, i - 30), i), el("mark", null, q), t.slice(i + q.length, i + q.length + 30) + "…");
      b.append(s);
      b.addEventListener("click", () => { state.n = a.n; render(); remember(); if (!wide.matches) reading.scrollIntoView({ behavior: reduce ? "auto" : "smooth" }); });
      results.append(b);
    }
  }

  const remember = () => history.replaceState(null, "", `#reader:${state.n}:${state.view}`);
  const go = n => { state.n = Math.min(308, Math.max(0, n | 0)); render(); remember(); };

  $$("[data-step]").forEach(b => b.addEventListener("click", () => go(state.n + +b.dataset.step)));
  art.addEventListener("change", () => go(+art.value));
  part.addEventListener("change", () => { const a = data.articles.find(x => x.part === +part.value); if (a) go(a.n); });
  $$('input[name="view"]').forEach(r => r.addEventListener("change", () => { state.view = r.value; render(); remember(); search(); }));
  let timer;
  find.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(search, 150); });
  $$("[data-open]").forEach(a => a.addEventListener("click", () => {
    const [n, v] = a.dataset.open.split(":"); state.n = +n; state.view = v; if (data) { render(); search(); }
    setTimeout(remember, 0);
  }));

  const opened = fromHash();
  fetch("data/articles.json").then(r => r.json()).then(d => {
    data = d; d.articles.forEach(a => byN.set(a.n, a));
    for (const p of d.parts) {
      const o = el("option"); o.value = p.n;
      o.textContent = p.n === 0 ? "Preamble" : `Part ${p.n}: ${p.title}`;
      part.append(o);
    }
    render();
    if (opened) $("#reader").scrollIntoView();
  }).catch(() => {
    reading.replaceChildren(el("p", "reading-note", "The texts could not be loaded. They are in the repository's data folder."));
  });
})();
