"""Rebuild correct Unicode Nepali from the Law Commission PDF, using glyph ids and the embedded Kalimati font's own rules.
usage: decode.py constitution.pdf out.txt"""
import sys, io, re, os, json, pymupdf
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts", "kalimati-shapes.json")
from fontTools.ttLib import TTFont

REPH = ""
PRE_I = "ि"
SIGNS = set("ािीुूृॄॅॆेैॉॊोौँंः़")

def outline_key(f, name):
    """A glyph's shape, independent of its id: its flattened outline points."""
    import hashlib
    g = f["glyf"]; gl = g[name]
    try: coords, ends, flags = gl.getCoordinates(g)
    except Exception: return None
    if not len(coords): return None
    return hashlib.sha1(repr((list(coords), list(ends), [int(x) & 1 for x in flags])).encode()).hexdigest()[:16]

def shapes(buf):
    """glyph id -> outline key, for one embedded font."""
    f = TTFont(io.BytesIO(buf)); order = f.getGlyphOrder()
    return {i: outline_key(f, n) for i, n in enumerate(order)}

def glyph_map(buf):
    f = TTFont(io.BytesIO(buf)); order = f.getGlyphOrder(); gid = {n: i for i, n in enumerate(order)}
    m = {89: "्र", 91: REPH}            # rakar below, reph above: same pieces, different features
    # what is printed wins: Kalimati draws ASCII digits as Devanagari ones, so the Devanagari code point comes first
    for cp, n in sorted(f.getBestCmap().items(), key=lambda kv: (not 0x0900 <= kv[0] <= 0x097F, kv[0])):
        if gid[n] not in m and not (0xE000 <= cp <= 0xF8FF): m[gid[n]] = chr(cp)
    if "GSUB" not in f: return m                  # rules stripped: the cmap still gives the plain characters
    g = f["GSUB"].table; rules = []
    for lk in g.LookupList.Lookup:
        for st in lk.SubTable:
            t = st.LookupType
            if t == 7: st, t = st.ExtSubTable, st.ExtSubTable.LookupType
            if t == 1: rules += [([a], b) for a, b in st.mapping.items()]
            elif t == 4:
                for first, ligs in st.ligatures.items(): rules += [([first] + list(l.Component), l.LigGlyph) for l in ligs]
    changed = True
    while changed:
        changed = False
        for ins, out in rules:
            o = gid[out]
            if o in m: continue
            parts = [m.get(gid[n]) for n in ins]
            if None not in parts: m[o] = "".join(parts); changed = True
    # a half form joined with the rakar is the half form of the conjunct: द् + ्र = द्र्, not द््र
    return {g: v.replace("\u094D\u094D\u0930", "\u094D\u0930\u094D") for g, v in m.items()}

PHOOK = "\uE001"   # the hook from Preeti that turns a Kalimati प into फ
# Preeti draws ‘ as a closing quotation mark (the Second Amendment ends its quoted schedule with it)
PREETI = {"m": PHOOK, "«": "्र", "¥": "र्‍", "–": "–", ",": ",", "(": "(", " ": " ", "‘": "”"}

def reorder(toks):
    """toks: decoded glyph strings in visual order -> logical order."""
    # a space glyph right after a half-form glyph is layout, not a word break: a half form never ends a word
    toks = [t for k, t in enumerate(toks) if not (t == " " and k > 0 and len(toks[k - 1]) > 1 and toks[k - 1].endswith("\u094D"))]
    out = []; i = 0
    while i < len(toks):
        t = toks[i]
        if t == PRE_I:                                   # pre-base i-matra: belongs after the next consonant cluster
            j = i + 1; clus = []
            while j < len(toks) and toks[j].endswith("्") and REPH not in toks[j]:
                clus.append(toks[j]); j += 1
            if j < len(toks) and toks[j] not in (" ",) and REPH not in toks[j]:
                clus.append(toks[j]); j += 1
            while j < len(toks) and (toks[j].startswith("्") or toks[j] == "़"):
                clus.append(toks[j]); j += 1
            out += clus + [PRE_I]; i = j; continue
        if REPH in t:                                    # reph: belongs before the cluster it sits on
            before, after = t.split(REPH, 1)
            out += [before] if before else []
            k = len(out)
            while k > 0 and out[k - 1] and all(c in SIGNS for c in out[k - 1]): k -= 1   # skip vowel signs
            if k > 0: k -= 1                                                               # the base consonant
            while k > 0 and out[k - 1].endswith("्"): k -= 1                          # its half forms
            out.insert(k, "र्")
            if after: out.append(after)
            i += 1; continue
        if t == PHOOK:                                   # turn the nearest preceding प into फ
            k = len(out) - 1
            while k >= 0 and out[k] and all(c in SIGNS for c in out[k]): k -= 1
            if k >= 0 and out[k].endswith("प"): out[k] = out[k][:-1] + "फ"; i += 1; continue
            if k >= 0 and out[k].endswith("प्"): out[k] = out[k][:-2] + "फ्"; i += 1; continue
        out.append(t); i += 1
    return "".join(out)

def main(pdf, dst):
    doc = pymupdf.open(pdf); maps = {}
    pages = []
    for page in doc:
        lines = []; cur = []; last_y = None; seen = set()
        for span in page.get_texttrace():
            font = span["font"]
            if font == "Kalimati" and font not in maps:
                for xref, name, *_ in [(x[0], x[3]) for x in page.get_fonts()]:
                    if name.endswith("Kalimati") and doc.extract_font(xref)[2] == "Type0":
                        buf = doc.extract_font(xref)[3]; own = glyph_map(buf)
                        lib = json.load(open(LIB)) if os.path.exists(LIB) else {}
                        for gi, key in shapes(buf).items():
                            if gi not in own and key in lib: own[gi] = lib[key]
                        maps[font] = own; break
            for ch in span["chars"]:
                u, g, (x, y) = ch[0], ch[1], ch[2]
                key = (font, u, g, round(x, 1), round(y, 1))
                if g >= 0 and key in seen: continue      # the same glyph printed twice on itself (bold by overprint)
                seen.add(key)
                if last_y is not None and abs(y - last_y) > 4:
                    lines.append(cur); cur = []
                last_y = y
                if font == "Kalimati":
                    if g < 0: continue                   # second half of a multi-char ToUnicode entry: the glyph id carries it
                    cur.append(maps[font].get(g, "�"))
                elif font == "Preeti":
                    cur.append(PREETI.get(chr(u), "�"))
                elif font == "HIMALAYA TT FONT":
                    continue                             # page numbers
                else:
                    cur.append(chr(u))
        lines.append(cur)
        text = [re.sub(r" +", " ", reorder(l)).strip() for l in lines]
        text = [l for l in text if l and l not in ("www.lawcommission.gov.np", "www.lawcommission.gov.np".replace(".np", ""))]
        text = [l.replace("www.lawcommission.gov.np", "").strip() for l in text]
        pages.append("\n".join(l for l in text if l))
    open(dst, "w").write("\n\f\n".join(pages))
    allt = "".join(pages); print("pages", len(pages), "chars", len(allt), "unknown", allt.count("�"), "stray reph", allt.count(REPH))

if __name__ == "__main__": main(sys.argv[1], sys.argv[2])
