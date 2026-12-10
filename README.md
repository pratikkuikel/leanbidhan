# Sambidhancheck

The Constitution of Nepal and its amendments, replayed letter by letter and compared with the official
texts. *Sambidhan* (संविधान) is Nepali for constitution. The checks are written in Lean, a proof checker.
The project was first called Leanbidhan, and the Lean library keeps that name (`Leanbidhan/`).

**Website, with a reader for every article:** https://pratikkuikel.github.io/sambidhancheck/

The text promulgated on 3 Asoj 2072 is replayed through every amendment, edit by edit. Lean checks that each
edit finds the exact words it takes out, and that the result is today's text, letter for letter. Then the
texts can be questioned: a `cite` fails to compile if the words are not in the article on that day, and
a search that finds nothing is a proof that the words are nowhere in it.

## What is checked so far

- **The preamble and all 308 articles**, in 35 Parts, from the Word file of the text as promulgated.
- **The nine schedules** (अनुसूची) from the same file: the flag, the anthem, the emblem, the provinces and
  their districts, and the five lists of powers.
- **The First Amendment (2072)** as four edits, read from the Act: 42(1), 84(1)(क), 286(5) and 286(6).
  With them, the 2072 text becomes the Ministry of Law's current text in every article
  (`constitution_ok`, one theorem per Part).
- **The Second Amendment (2077)** as one edit, read from the Act: it replaces Schedule 3, the national emblem.
  With it, the 2072 schedules become the Ministry of Law's current ones (`schedules_ok`). The new Schedule 3
  has the old one's words: what changed is the emblem's picture, which Lean does not read.
- **The Law Commission's edition** (Unicode, Bhadra 2081) is compared with the law. Its letters differ in the
  preamble, 61 articles (`lc_differs`) and all nine schedules (`lcSchedules_differs`).

## What it found

The Ministry of Law's current text is the 2072 text with both amendments made, letter for letter
(`constitution_ok`, `schedules_ok`). The differences found are small: one clause worded differently, a slip
in an Act, a few words and spelling. In [`Leanbidhan/Findings.lean`](Leanbidhan/Findings.lean) and
[FINDINGS.md](FINDINGS.md):

- **Article 286(5) is worded differently in the Law Commission's edition.** It is not the First Amendment's
  wording: population first and at least one constituency per district, as in the Act, but without its
  reference to Article 84(1)(क) or to federal law. The rules read much the same.
- **The First Amendment quotes Article 84 with an extra word.** Section 3 replaces “भूगोल र जनसंख्याको आधारमा”;
  the 2072 text says "भूगोल र जनसंख्या आधारमा", without "को".
- **One word ending in Article 42(1):** the Law Commission has "राज्यको निकायमा" for the Act's "राज्यका निकायमा".
- **Two words in the schedules:** the Law Commission's anthem opens "सयौ" for the law's "सयौं", and its
  Schedule 6 has "प्रदेशको प्रहरी प्रशासन" for "प्रदेश प्रहरी प्रशासन".
- **Spelling:** the Law Commission writes ङ् where the law has the dot (संकटकाल → सङ्कटकाल, about 90 times), and
  11 times turned "लैंगिक" into "लैंङ्गिक".
- **The Second Amendment changed no words.** The Schedule 3 it puts in has the letters of 2072
  (`second_amendment_same_words`); what is new is the emblem's picture, with the map adopted in 2077.

## What Lean does here, and what it does not

Lean is used here as a checker of exact text, not as a logic of the law. Each article is its letters, and
every theorem about the Constitution is a computation on those letters:

- each amendment's edit finds the words it replaces, and the edits give the Ministry's current text
  (`constitution_ok`, `schedules_ok`);
- each `cite` and each finding's words are, or are not, in the article on that day.

About 20 of the theorems are general: they prove the checker correct for every input (`Text.contains_iff`,
`Op.run_splice`, `Text.squeeze_bytes`, `Article.ok_sound`). The rest are those computations.

Lean found none of the findings. `tools/compare.py` and `tools/amendments.py` found the differences, each
was read one by one and the main ones checked on page images, and `tools/gen_lean.py` wrote them into Lean from the same
data. Lean does not read the PDFs either: the decoder does, and Lean takes its text as given.

A careful script with assertions would mostly do the same. What Lean adds is that the comparison code is
proved correct, every claim is a statement anyone can re-check with `lake build`, and
`tools/audit.sh` shows no proof is unfinished and no axiom beyond Lean's standard three is used. Rules
written as logic (Article 100(4)'s limits on votes of no confidence, Article 274's two-thirds) would use
Lean for more, but they are not modelled here, and turning words into rules is a reading Lean cannot check.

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
- The Nepal Gazette (राजपत्र) is the final word, and it has not been consulted: its 2072 and 2077 issues are not
  online yet ([FINDINGS.md](FINDINGS.md#not-yet-checked-against-the-gazette) says which issues and where they
  should be). All the texts here are the Ministry of Law's and the Law Commission's.
- Pictures are not compared. Schedule 3 is the national emblem, a picture with a note under it: Lean
  checks the note's words, not the picture the Second Amendment replaced.
- Spacing is not compared, only letters, and a dash typed as - counts as –.
- The proofs are about words. They do not say what a court would hold.

This is not an official text and not legal advice.

## Credit

The Lean kernel is adapted from [Leanvidhan](https://github.com/Kuberwastaken/leanvidhan) by Kuber Mehta,
which does the same for the Constitution of India (Apache 2.0; see [NOTICE](NOTICE)).
