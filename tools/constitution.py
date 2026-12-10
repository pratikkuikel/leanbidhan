"""Read a text of the Constitution of Nepal into its preamble, 308 articles and 9 schedules.

Every source goes through the same `normalize`, so differences left between two sources are
differences in their words, not in how a PDF or a Word file stores them. What `normalize` takes out:

- zero-width joiners and non-joiners, which PDFs cannot record (पुर्‍याउने and पुर्याउने look alike in print);
- dotted circles (◌), which a font draws when a vowel sign has nothing to attach to: the text under them is kept;
- symbols from private-use code points (Wingdings footnote markers);
- the difference between a hyphen (-) and the dash (–): the Ministry's texts type every dash as –, the Second
  Amendment Act and the Law Commission sometimes as -, so - is read as –;
- the amendment footnotes ("पहिलो संशोधनद्वारा संशोधित ।"), which are notes on the text, not the text;
- page numbers and the Law Commission's web address in headers.

Spacing is kept as each source has it; Lean compares letters with spaces taken out (Text.squeeze).
"""
import re, sys, json, unicodedata, zipfile

N = "०१२३४५६७८९"
num = lambda s: int("".join(str(N.index(c)) for c in s))

FOOTNOTE = re.compile(r"(पहिलो|दोस्रो)\s*संशोधनद्वारा\s*(संशोधित|थप|झिकिएको)\s*।?")


def normalize(t: str) -> str:
    t = unicodedata.normalize("NFC", t)
    t = re.sub(r"[‌‍◌﻿-]", "", t)
    t = t.replace(" ", " ").replace("\t", " ").replace(" ", " ")
    return t.replace("-", "–")


def clean(t: str) -> str:
    """One line of text: pages joined, notes and page furniture out, runs of spaces made one."""
    t = normalize(t).replace("\f", "\n")
    lines = []
    for l in t.split("\n"):
        l = l.strip()
        if not l or re.fullmatch(r"\(?[0-9०-९]+\)?", l) or l == "www.lawcommission.gov.np":
            continue
        lines.append(l)
    out = ""
    for l in lines:
        out += l if out.endswith("–") else ((" " if out else "") + l)   # a word broken at a dash
    out = FOOTNOTE.sub(" ", out)
    return re.sub(r"\s+", " ", out).strip()


def docx_text(path: str) -> str:
    x = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    # A table row is one line, as a PDF prints it. Otherwise a cell holding only an item number (the
    # schedules' क्र.सं.) is a line of its own, and `clean` takes it for a page number.
    para = lambda p: "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", re.sub(r"<w:tab/>|<w:br/>", "<w:t> </w:t>", p)))
    x = re.sub(r"<w:tr[ >].*?</w:tr>",
               lambda m: "<w:p><w:r><w:t>" + " ".join(t for t in map(para, re.findall(r"<w:p[ >].*?</w:p>", m.group(0), re.S)) if t.strip()) + "</w:t></w:r></w:p>",
               x, flags=re.S)
    paras = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", x, re.S):
        p = re.sub(r"<w:tab/>|<w:br/>", "<w:t> </w:t>", p)
        paras.append("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)))
    return "\n".join(paras)


# a part heading closes the chunk before its first article: "भाग–३१ संविधान संशोधन", a short title, no full stop
PART = re.compile(rf"\s*भाग\s*[–-]\s*([{N}]+)\s+([^।]{{1,80}})$")


# the nine schedules (अनुसूची), each named right after the articles it belongs to: "(धारा ८ … सँग सम्बन्धित)"
SCHEDULES = ["नेपालको राष्ट्रिय झण्डा", "नेपालको राष्ट्रिय गान", "नेपालको निशान छाप",
             "प्रदेश र सम्बन्धित प्रदेशमा रहने जिल्लाहरू", "संघको अधिकारको सूची", "प्रदेशको अधिकारको सूची",
             "संघ र प्रदेशको साझा अधिकारको सूची", "स्थानीय तहको अधिकारको सूची", "संघ, प्रदेश र स्थानीय तहको अधिकारको साझा सूची"]


def schedules(t: str) -> dict:
    """{k: {'title', 'text'}} for the schedules 1 to 9, each from its heading "अनुसूची–k" to the next."""
    heads = [m for m in re.finditer(rf"अनुसूची–([{N}]+) \(", t)]
    if [num(m.group(1)) for m in heads] != list(range(1, 10)) or heads[0].start() != 0:
        raise ValueError(f"schedule headings: {[m.group(0) for m in heads]}")
    out = {}
    for k, m in enumerate(heads, 1):
        text = t[m.start():(heads[k].start() if k < 9 else len(t))].strip()
        after = text[text.index("सम्बन्धित)") + len("सम्बन्धित)"):].lstrip()
        if not after.startswith(SCHEDULES[k - 1]):
            raise ValueError(f"schedule {k} is not titled {SCHEDULES[k - 1]}: {after[:40]}")
        out[k] = {"title": SCHEDULES[k - 1], "text": text}
    return out


def split(t: str) -> dict:
    """{'preamble': str, 'articles': {n: {'title', 'part', 'part_title', 'text'}}, 'schedules': {k: {'title', 'text'}}}"""
    body = clean(t)
    body = body[body.find("प्रस्तावना"):]
    heads, want = [], 1
    for m in re.finditer(rf"(?:^| )([{N}]+)(\.)? ?", body):
        if num(m.group(1)) != want:
            continue
        after, before = body[m.end():m.end() + 70], body[max(0, m.start() - 12):m.start()]
        if not m.group(2):   # no full stop: a heading only if a title ending in ः follows
            if "ः" not in after or re.search(r"(धारा|उपधारा|अनुसूची|नं\.?|प्रदेश)\s*$", before):
                continue
        if want == 1 and not after.startswith("संविधान"):
            continue
        heads.append((want, m.start()))
        want += 1
        if want > 308:
            break
    if len(heads) != 308:
        raise ValueError(f"found {len(heads)} article headings, expected 308")
    chunks = [body[:heads[0][1]]] + [body[p:(heads[i + 1][1] if i + 1 < len(heads) else len(body))] for i, (_, p) in enumerate(heads)]
    sched = ""
    k = chunks[-1].find("अनुसूची")
    if k > 0:
        chunks[-1], sched = chunks[-1][:k], chunks[-1][k:]
    arts, part, ptitle = {}, None, None
    for i, c in enumerate(chunks):
        c = c.strip()
        nxt = PART.search(c)   # a part heading at the end of a chunk belongs to the next article
        if nxt:
            c = c[:nxt.start()].strip()
        if i == 0:
            arts["preamble"] = c
        else:
            m = re.match(rf"[{N}]+\.? ?([^ः]{{1,120}})ः", c)
            arts[i] = {"title": m.group(1).strip() if m else "", "part": part, "part_title": ptitle, "text": c}
        if nxt:
            part, ptitle = num(nxt.group(1)), nxt.group(2).strip()
    pre = arts.pop("preamble")
    return {"preamble": pre, "articles": arts, "schedules": schedules(sched.strip())}


def letters(s: str) -> str:
    return s.replace(" ", "")


if __name__ == "__main__":
    d = split(open(sys.argv[1]).read())
    a = d["articles"]
    print(len(a), "articles;", len({v["part"] for v in a.values()}), "parts")
    for n in (1, 17, 42, 84, 274, 286, 308):
        print(n, a[n]["part"], a[n]["part_title"], "|", a[n]["title"])
