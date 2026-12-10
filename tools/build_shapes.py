"""Build fonts/kalimati-shapes.json: glyph outline -> Unicode, from every embedded Kalimati that still has its GSUB rules.
usage: build_shapes.py a.pdf b.pdf ..."""
import sys, os, io, json, pymupdf
from fontTools.ttLib import TTFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode import glyph_map, shapes, LIB
lib, clash = {}, 0
for pdf in sys.argv[1:]:
    doc = pymupdf.open(pdf); seen = set()
    for page in doc:
        for xref, ext, typ, name, *_ in page.get_fonts():
            if xref in seen or not name.endswith("Kalimati") or typ != "Type0": continue
            seen.add(xref); buf = doc.extract_font(xref)[3]; m = glyph_map(buf)
            if "GSUB" not in TTFont(io.BytesIO(buf)): print(pdf, xref, "no GSUB"); continue
            n = 0
            for gi, key in shapes(buf).items():
                if gi in m and key:
                    if key in lib and lib[key] != m[gi]: clash += 1; print("  clash", key, repr(lib[key]), repr(m[gi]))
                    else: lib[key] = m[gi]; n += 1
            print(pdf, xref, "glyphs from rules:", n)
json.dump(lib, open(LIB, "w"), ensure_ascii=False, indent=0)
print("library:", len(lib), "shapes,", clash, "clashes")
