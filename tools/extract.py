"""Rebuild data/ from sources/: decode every PDF, read the Word file, split each text into articles.

    .venv/bin/python tools/extract.py

Writes extract/*.txt (decoded text, page by page) and data/<witness>.json.
"""
import os, sys, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from constitution import split, docx_text, letters
import decode

WITNESSES = {
    # name: (file, what)
    "original":      ("sources/moljpa/1-original-2072.docx", "As promulgated, 3 Asoj 2072. Ministry of Law, Word file."),
    "original_pdf":  ("sources/moljpa/1-original-2072.pdf", "As promulgated. Ministry of Law, PDF: a second copy."),
    "after_first":   ("sources/moljpa/3-consolidated-after-first.pdf", "With the First Amendment (2073). Ministry of Law."),
    "today":         ("sources/moljpa/5-consolidated-after-second.pdf", "With both amendments. Ministry of Law. The text the history must reach."),
    "lawcommission": ("sources/lawcommission/constitution-ne-2081.pdf", "With both amendments. Law Commission, Unicode edition of Bhadra 2081."),
}
ACTS = {
    "first_amendment": "sources/moljpa/2-first-amendment-2072.pdf",
    "second_amendment": "sources/moljpa/4-second-amendment-2077.pdf",
}


def sha(path):
    return hashlib.sha256(open(os.path.join(ROOT, path), "rb").read()).hexdigest()


def text_of(path):
    full = os.path.join(ROOT, path)
    if path.endswith(".docx"):
        return docx_text(full)
    out = os.path.join(ROOT, "extract", os.path.basename(path) + ".txt")
    decode.main(full, out)
    return open(out).read()


def main():
    os.makedirs(os.path.join(ROOT, "extract"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    texts = {}
    for name, (path, what) in WITNESSES.items():
        t = text_of(path)
        d = split(t)
        d.update({"source": path, "sha256": sha(path), "what": what})
        json.dump(d, open(os.path.join(ROOT, "data", f"{name}.json"), "w"), ensure_ascii=False, indent=1)
        texts[name] = d
        print(f"{name}: {len(d['articles'])} articles")
    for name, path in ACTS.items():
        t = text_of(path)
        open(os.path.join(ROOT, "extract", f"{name}.txt"), "w").write(t)
    # the two copies of the original must agree, letter for letter
    a, b = texts["original"]["articles"], texts["original_pdf"]["articles"]
    bad = [n for n in a if letters(a[n]["text"]) != letters(b[n]["text"])]
    print("original: Word file and PDF differ in articles", bad or "none")
    a, b = texts["original"]["schedules"], texts["original_pdf"]["schedules"]
    print("original: Word file and PDF differ in schedules", [k for k in a if letters(a[k]["text"]) != letters(b[k]["text"])] or "none")


if __name__ == "__main__":
    main()
