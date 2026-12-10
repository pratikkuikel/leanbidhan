"""Split constitution texts into articles and compare them word by word.
usage: compare.py A.txt B.txt [label-a label-b]"""
import sys, re, difflib
N = "०१२३४५६७८९"
num = lambda s: int("".join(str(N.index(c)) for c in s))

def clean(t):
    t = t.replace("\f", "\n")
    lines = [l.strip() for l in t.split("\n")]
    lines = [l for l in lines if l and not re.fullmatch(r"\(?[0-9०-९]+\)?", l)                     # page numbers
             and not re.fullmatch(r"(पहिलो|दोस्रो) संशोधनद्वारा (संशोधित|थप|झिकिएको)\s*।?", l)]      # amendment footnotes
    out = ""
    for l in lines:
        out += l if out.endswith("–") else ((" " if out else "") + l)                           # a word broken at a dash
    return re.sub(r"\s+", " ", out)

def articles(t):
    t = clean(t); start = t.find("प्रस्तावना")
    body = t[start:]
    heads = []; want = 1
    for m in re.finditer(rf"(?:^| )([{N}]+)(\.)? ?", body):
        if num(m.group(1)) != want: continue
        after, before = body[m.end():m.end() + 70], body[max(0, m.start() - 12):m.start()]
        if not m.group(2):                                    # no full stop: only a heading if a title ending in ः follows
            if "ः" not in after or re.search(r"(धारा|उपधारा|अनुसूची|नं\.?|प्रदेश)\s*$", before): continue
        if want == 1 and not after.startswith("संविधान"): continue
        if True:
            heads.append((want, m.start())); want += 1
            if want > 308: break
    arts = {0: body[:heads[0][1]].strip()}
    for i, (n, pos) in enumerate(heads):
        end = heads[i + 1][1] if i + 1 < len(heads) else len(body)
        arts[n] = body[pos:end].strip()
    arts["rest"] = ""
    if len(heads) == 308:                                    # schedules after article 308
        tail = arts[308]; k = tail.find("अनुसूची")
        if k > 0: arts[308], arts["rest"] = tail[:k].strip(), tail[k:].strip()
    return arts

def wdiff(a, b, ctx=3):
    a, b = (re.sub(r"[\u200c\u200d]", "", x) for x in (a, b))
    aw, bw = a.split(" "), b.split(" "); out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, aw, bw, autojunk=False).get_opcodes():
        if op != "equal":
            out.append(f"{op}: «{' '.join(aw[i1:i2])}» → «{' '.join(bw[j1:j2])}»  …{' '.join(aw[max(0,i1-ctx):i1])} ^")
    return out

if __name__ == "__main__":
    A, B = articles(open(sys.argv[1]).read()), articles(open(sys.argv[2]).read())
    la, lb = (sys.argv[3:5] + ["A", "B"])[:2] if len(sys.argv) > 3 else ("A", "B")
    print(f"{la}: {len(A)-2} articles, {lb}: {len(B)-2} articles")
    key = lambda x: re.sub(r"[\s\u200c\u200d\u25cc]", "", x)      # same text: ignore spacing, invisible joiners, dotted circles
    diff = [k for k in A if k in B and key(A[k]) != key(B[k])]
    print(f"differ: {len(diff)} of {len(A)}  ->", diff[:60])
    for k in diff[: int(sys.argv[5]) if len(sys.argv) > 5 else 8]:
        d = wdiff(A[k], B[k]); print(f"--- {k}: {len(d)} change(s)"); [print("   ", x[:220]) for x in d[:4]]
