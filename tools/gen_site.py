"""Write docs/data/articles.json, the data behind the reader on the project's web page, and stamp the page's
addresses for its script, styles and data with their hashes (`--stamp` does only that).

    .venv/bin/python tools/gen_site.py

For each article, three readings, each a list of [mark, text] pieces:
  "2072": the text as promulgated (Ministry of Law's Word file), all "=".
  "now":  the 2072 text with the amendments' edits made, the same edits Lean replays:
          "-" words an amendment took out, "+" words it put in.
  "lc":   the Law Commission's edition (Bhadra 2081) against the law: "-" the law's words it does not print,
          "+" words it prints that the law does not have. Where two runs differ only in spacing they count as
          the same, as they do in Lean, and the Law Commission's spacing is shown.
A "\n" starts a subsection or clause, so the reader can set each on its own line.
"""
import os, re, sys, json, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from constitution import letters

N = "०१२३४५६७८९"
dev = lambda n: "".join(N[int(c)] for c in str(n))
MARK = re.compile(r"\((?:[०-९]+|[क-ह])\)")


def load(name):
    d = json.load(open(os.path.join(ROOT, "data", f"{name}.json")))
    arts = {int(k): v for k, v in d["articles"].items()}
    arts[0] = {"title": "प्रस्तावना", "part": 0, "part_title": "प्रस्तावना", "text": d["preamble"]}
    return arts


def breaks(shown: str):
    """Where a subsection or clause opens in the text as shown (see markers() in amendments.py)."""
    out = []
    for m in MARK.finditer(shown):
        before = shown[:m.start()].rstrip()
        if before and before[-1] in "ः।–,;:" and m.start() > 0:
            out.append(m.start())
    return out


def lay_out(pieces):
    """Put "\n" before each opening; positions count only the pieces a reader sees as the text ("=" and "+")."""
    shown = "".join(t for k, t in pieces if k != "-")
    cut = set(breaks(shown))
    out, at = [], 0
    for k, t in pieces:
        if k == "-":
            out.append([k, t]); continue
        s = ""
        for i, ch in enumerate(t):
            if at + i in cut:
                s = s.rstrip(" ") + "\n"
            s += ch
        at += len(t); out.append([k, s])
    return [p for p in out if p[1]]


def merge(pieces):
    out = []
    for k, t in pieces:
        if out and out[-1][0] == k:
            out[-1][1] += t
        else:
            out.append([k, t])
    return out


def amended(text, edits):
    """The 2072 text with each edit made, in order. Lean's positions are UTF-8 bytes."""
    pieces = [["=", text]]
    for e in edits:
        flat = "".join(t for k, t in pieces if k != "-")
        b = flat.encode(); i = len(b[:e["pos"]].decode())
        assert flat[i:i + len(e["old"])] == e["old"], (e["article"], e["sec"])
        # find piece holding position i of the shown text and split it
        out, at, done = [], 0, False
        for k, t in pieces:
            if k == "-" or done or not (at <= i < at + len(t) or (at == i and k == "=")):
                out.append([k, t])
                if k != "-": at += len(t)
                continue
            j = i - at
            rest = t[j:]
            assert rest.startswith(e["old"]), "an edit crosses an earlier edit"
            out += [[k, t[:j]], ["-", e["old"]], ["+", e["new"]], [k, rest[len(e["old"]):]]]
            at += len(t); done = True
        assert done
        pieces = [p for p in out if p[1]]
    return merge(pieces)


def against(law, ed):
    """The edition's words against the law's, word by word; runs equal but for spacing count as equal."""
    a, b = law.split(" "), ed.split(" ")
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        x, y = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if op == "equal" or letters(x) == letters(y):
            out.append(["=", y + " "])
        else:
            if x: out.append(["-", x + " "])
            if y: out.append(["+", y + " "])
    if out: out[-1][1] = out[-1][1].rstrip(" ")
    return merge(out)


def main():
    original, today, lc = load("original"), load("today"), load("lawcommission")
    acts = json.load(open(os.path.join(ROOT, "data", "amendments.json")))
    edits = {}
    for act in acts:
        for e in act["edits"]:
            edits.setdefault(e["article"], []).append(dict(e, act=act["n"], day=act["day"]))
    parts, arts = {}, []
    for n in sorted(original):
        a = original[n]
        parts.setdefault(a["part"], a["part_title"])
        now = amended(a["text"], edits.get(n, []))
        law = "".join(t for k, t in now if k != "-")
        assert letters(law) == letters(today[n]["text"]), n     # what Lean proves, checked again here
        ed = against(law, lc[n]["text"])
        arts.append({
            "n": n, "title": a["title"], "part": a["part"],
            "edits": [{"act": e["act"], "sec": e["sec"]} for e in edits.get(n, [])],
            "lcDiffers": any(k != "=" for k, _ in ed),
            "2072": lay_out([["=", a["text"]]]), "now": lay_out(now), "lc": lay_out(ed),
        })
    out = {"parts": [{"n": p, "title": t} for p, t in sorted(parts.items())], "articles": arts,
           "acts": [{"n": a["n"], "act": a["act"], "day": a["day"]} for a in acts]}
    dst = os.path.join(ROOT, "docs", "data"); os.makedirs(dst, exist_ok=True)
    json.dump(out, open(os.path.join(dst, "articles.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"{len(arts)} articles, {sum(a['lcDiffers'] for a in arts)} differ in the Law Commission's edition, "
          f"{os.path.getsize(os.path.join(dst, 'articles.json')) // 1024} KB")



def stamp():
    """Put each file's hash in the address the page loads it from (site.js?v=…), so a browser never runs
    a new page with the script, styles or data it cached from an older one. Run after any change in docs/."""
    import hashlib, re
    docs = os.path.join(ROOT, "docs")
    h = lambda name: hashlib.sha256(open(os.path.join(docs, name), "rb").read()).hexdigest()[:10]
    def put(name, ref, v):
        path = os.path.join(docs, name); t = open(path).read()
        t2, k = re.subn(re.escape(ref) + r"(\?v=\w+)?(?=\")", f"{ref}?v={v}", t)
        assert k == 1, (name, ref, k)
        open(path, "w").write(t2)
    put("site.js", "data/articles.json", h("data/articles.json"))   # the data first: it changes the script
    put("index.html", "site.js", h("site.js"))
    put("index.html", "site.css", h("site.css"))
    print("stamped: site.js", h("site.js"), "site.css", h("site.css"), "articles.json", h("data/articles.json"))


if __name__ == "__main__":
    import sys
    if "--stamp" not in sys.argv:   # --stamp: the page changed but the data did not
        main()
    stamp()
