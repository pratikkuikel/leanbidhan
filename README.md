# Leanbidhan (लीनबिधान)

The Constitution of Nepal and its amendments, as code that Lean, a proof checker, can check.
*Lean* + *बिधान* (constitution).

**Website, with a reader for every article:** https://pratikkuikel.github.io/leanbidhan/

The text promulgated on 3 Asoj 2072 is replayed through every amendment, edit by edit. Lean checks that each
edit finds the exact words it takes out, and that the result is today's text, letter for letter. Then the
texts can be questioned: a `cite` fails to compile if the words are not in the article on that day, and
a search that finds nothing is a proof that the words are nowhere in it.

## What is checked so far

- **The preamble and all 308 articles**, in 35 Parts, from the Word file of the text as promulgated.
- **The First Amendment (2072)** as four edits, read from the Act: 42(1), 84(1)(क), 286(5) and 286(6).
  With them, the 2072 text becomes the Ministry of Law's current text in every article
  (`constitution_ok`, one theorem per Part).
- **The Second Amendment (2077)** replaces Schedule 3, the national emblem. The schedules are not replayed
  yet, so it is recorded but has no edits.
- **The Law Commission's edition** (Unicode, Bhadra 2081) is compared with the law. Its letters differ in the
  preamble and 62 articles (`lc_differs`).

## What it found

In [`Leanbidhan/Findings.lean`](Leanbidhan/Findings.lean), checked by the kernel, and in [FINDINGS.md](FINDINGS.md):

- **The Law Commission prints an Article 286(5) that no one enacted.** Its clause beginning
  "मुख्य रुपमा जनसंख्यालाई आधार मानी" was neither in the 2072 text nor put there by the First Amendment, and
  the words the First Amendment did put there are not in the Law Commission's article at all.
- **The First Amendment misquotes Article 84.** Section 3 replaces “भूगोल र जनसंख्याको आधारमा”. The 2072 text
  says "भूगोल र जनसंख्या आधारमा", without "को".
- **The Law Commission's Article 42(1) is not the Act's wording**: "राज्यको निकायमा" for the Act's "राज्यका निकायमा".
- **The Law Commission respelled the Constitution** (संकटकाल → सङ्कटकाल and about 90 more), and turned
  "लैंगिक" into "लैंङ्गिक" 11 times.

## How it works

**Getting the text out.** Nepali government PDFs label many letters wrongly in their text layer: ह, त and व
all come out as "ि". [`tools/decode.py`](tools/decode.py) ignores those labels. It reads which glyph is drawn,
then names each glyph from the embedded Kalimati font's own rules (or, where those were stripped, by
matching the glyph's outline). Then it puts ि and the reph back in reading order. Every PDF used here
decodes with no unknown characters.

**Text is a number.** As in Leanvidhan, a provision is its UTF-8 bytes read in base 256. Lean's kernel
does arithmetic on numbers of any size, so cutting words out or checking a quotation is a division and a
comparison. `Text.splice_bytes` proves that this arithmetic is text editing.

**Letters, spaces aside.** PDFs do not record where words end, so the sources space the same words
differently ("२.सार्वभौमसत्ता" and "२. सार्वभौमसत्ता"). `Article.ok` compares texts with every space taken
out, and `Text.squeeze_bytes` proves that this takes out spaces and nothing else.

**Normalisation.** [`tools/constitution.py`](tools/constitution.py) treats every source the same way. It takes
out invisible joiners, dotted circles, footnote markers, the amendment footnotes, and page numbers. Its
docstring lists each one.

## Sources

All from the Government of Nepal. Addresses and sha256 are in [`sources/MANIFEST.json`](sources/MANIFEST.json).

| | Source |
|---|---|
| Text as promulgated, 2072 | Ministry of Law, Justice and Parliamentary Affairs: Word file and PDF |
| First Amendment, 2072 | Ministry of Law: PDF |
| Second Amendment, 2077 | Ministry of Law: Word file and PDF |
| After the First Amendment, 2073 | Ministry of Law: PDF |
| Today | Ministry of Law: PDF; Nepal Law Commission: Unicode PDF of Bhadra 2081 |
| English | Nepal Law Commission: translation, for reading only; not checked |

The two copies of the 2072 text (Word file and PDF) agree letter for letter in all 308 articles.

## Build

You need [elan](https://github.com/leanprover/elan) and Python 3.

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/extract.py      # sources/ -> data/: decode, split, compare
.venv/bin/python tools/amendments.py   # data/amendments.json: the edits, read from the Acts
.venv/bin/python tools/gen_lean.py     # data/ -> Leanbidhan/Const, Leanbidhan/Editions
.venv/bin/python tools/gen_site.py     # data/ -> docs/data/articles.json for the reader; stamps the page (--stamp: only that)
lake build
bash tools/audit.sh                    # no sorry, no native_decide, only Lean's standard axioms
```

The source PDFs and Word files are not in git. Download them from the addresses in `sources/MANIFEST.json`.

## Limits

- Lean checks the texts against each other. It does not check that they are what the PDFs say: the
  decoder and the comparisons it prints do that, and the main findings were checked against images of
  the printed page.
- The Nepal Gazette (राजपत्र) is the final word, and it has not been consulted yet. All the texts here are the
  Ministry of Law's and the Law Commission's.
- The schedules are not replayed.
- Spacing is not compared, only letters.
- The proofs are about words. They do not say what a court would hold.

This is not an official text and not legal advice.

## Credit

The Lean kernel is adapted from [Leanvidhan](https://github.com/Kuberwastaken/leanvidhan) by Kuber Mehta,
which does the same for the Constitution of India (Apache 2.0; see [NOTICE](NOTICE)).
