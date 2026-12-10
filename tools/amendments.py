"""The amendments as exact edits, read from the Acts themselves.

    .venv/bin/python tools/amendments.py

Each edit is written the way its section of the Act is written: what to put where. The words put in
are the Act's own quotations (“…”), taken from the decoded Act, not typed here. The words taken out
are found in the text as it stood that day, and must be found exactly once in the place the Act names.
Writes data/amendments.json with, for every edit, the byte position, the old words and the new words;
tools/gen_lean.py turns these into Lean, where the kernel checks each one again.

The Second Amendment (2077) replaces Schedule 3, the national emblem, with the schedule printed in the Act.
Its words are the words of 2072 (the dash typed as -, which `normalize` reads as –): what it changes is
the picture of the emblem, which is not text.
"""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from constitution import clean, letters

FIRST = {"act": "नेपालको संविधान (पहिलो संशोधन), २०७२", "n": 1, "day": 20721116,
         "source": "sources/moljpa/2-first-amendment-2072.pdf"}
SECOND = {"act": "नेपालको संविधान (दोस्रो संशोधन), २०७७", "n": 2, "day": 20770304,
          "source": "sources/moljpa/4-second-amendment-2077.pdf"}


def quotes(path):
    return re.findall(r"“([^”]*)”", clean(open(path).read()))


def markers(text, mark, lo, hi):
    """Where `mark`, such as "(१)" or "(क)", opens a subsection or clause: right after the article's
    heading, a sentence (।), a list (ः–) or an item (, ;). After a word such as उपधारा or खण्ड it is a
    reference, not a marker."""
    out = []
    for m in re.finditer(re.escape(mark), text[lo:hi]):
        before = text[max(0, lo + m.start() - 3):lo + m.start()].rstrip()
        if not before or before[-1] in "ः।–,;:":
            out.append(lo + m.start())
    return out


def span(text, start_mark, end_mark, lo=0, hi=None):
    """[i, j): the subsection or clause `start_mark`, up to (not including) the space before `end_mark`,
    inside [lo, hi). Each must open exactly once there."""
    hi = len(text) if hi is None else hi
    s, e = markers(text, start_mark, lo, hi), markers(text, end_mark, lo, hi)
    if len(s) != 1 or len(e) != 1 or e[0] < s[0]:
        raise ValueError(f"{start_mark}: {len(s)} openings, {end_mark}: {len(e)} openings, where the Act points")
    return s[0], e[0] - 1


def unique(text, words, lo=0, hi=None):
    hi = len(text) if hi is None else hi
    hits = [m.start() for m in re.finditer(re.escape(words), text[lo:hi])]
    if len(hits) != 1:
        raise ValueError(f"«{words}» found {len(hits)} times where the Act points")
    return lo + hits[0]


# Where an Act quotes words that are not in the text it amends, the words actually there, letter by letter.
# Each entry is a finding: Lean proves the Act's own words were not in the article that day.
MISQUOTED = {
    # Act s.3 quotes “भूगोल र जनसंख्याको आधारमा”; article 84(1)(क) of 2072 reads "भूगोल र जनसंख्या आधारमा"
    "भूगोल र जनसंख्याको आधारमा": "भूगोल र जनसंख्या आधारमा",
}


def edits_first(articles):
    """Section by section, as the First Amendment reads."""
    q = quotes(os.path.join(ROOT, "extract", "first_amendment.txt"))
    assert q[0] == FIRST["act"], q[0]
    text = {n: articles[n]["text"] for n in (42, 84, 286)}
    out = []

    def put(article, sec, i, j, new, what, act_old=None):
        t = text[article]
        old = t[i:j]
        text[article] = t[:i] + new + t[j:]
        e = {"article": article, "sec": sec, "what": what, "pos": len(t[:i].encode()), "old": old, "new": new}
        if act_old is not None and act_old != old:
            e["act_old"] = act_old          # what the Act says it takes out
        out.append(e)

    # २. धारा ४२ को उपधारा (१) को सट्टा देहायको उपधारा (१) राखिएको छ
    i, j = span(text[42], "(१)", "(२)")
    put(42, "२", i, j, q[2], "उपधारा (१) को सट्टा")
    # ३. धारा ८४ को उपधारा (१) को खण्ड (क) मा रहेका “…” भन्ने शब्दहरुको सट्टा “…” राखिएका छन्
    lo, hi = span(text[84], "(१)", "(२)")
    lo, hi = span(text[84], "(क)", "(ख)", lo, hi)
    found = MISQUOTED.get(q[3], q[3])
    i = unique(text[84], found, lo, hi)
    put(84, "३", i, i + len(found), q[4], "खण्ड (क) मा शब्दहरुको सट्टा", act_old=q[3])
    # ४ (१). धारा २८६ को उपधारा (५) को सट्टा देहायको उपधारा (५)
    i, j = span(text[286], "(५)", "(६)")
    put(286, "४(१)", i, j, q[5], "उपधारा (५) को सट्टा")
    # ४ (२). उपधारा (६) मा रहेका “निर्वाचन क्षेत्र निर्धारण गर्दा” भन्ने शब्दहरु पछि “…” थपिएका छन्
    lo, hi = span(text[286], "(६)", "(७)")
    i = unique(text[286], q[6], lo, hi) + len(q[6])
    put(286, "४(२)", i, i, " " + q[7], "उपधारा (६) मा शब्दहरु पछि थप")
    return out, text


def edits_second(schedules):
    """२. धारा ९ को उपधारा (२) सँग सम्बन्धित अनुसूची–३ को सट्टा यसैसाथ संलग्न भए बमोजिमको अनुसूची–३ राखिएको छ"""
    q = quotes(os.path.join(ROOT, "extract", "second_amendment.txt"))
    assert q[0] == SECOND["act"], q[0]
    new = q[1]                                   # the schedule the Act prints after its sections
    assert new.startswith("अनुसूची–३ (धारा ९ को उपधारा (२) सँग सम्बन्धित)"), new[:60]
    old = schedules[3]["text"]
    e = {"schedule": 3, "sec": "२", "what": "अनुसूची–३ को सट्टा", "pos": 0, "old": old, "new": new}
    return [e], {3: new}


def main():
    d = json.load(open(os.path.join(ROOT, "data", "original.json")))
    original = {int(k): v for k, v in d["articles"].items()}
    sched = {int(k): v for k, v in d["schedules"].items()}
    edits, after = edits_first(original)
    edits2, after_s = edits_second(sched)
    data = [dict(FIRST, edits=edits), dict(SECOND, edits=edits2)]
    json.dump(data, open(os.path.join(ROOT, "data", "amendments.json"), "w"), ensure_ascii=False, indent=1)
    print(len(edits), "edits from the First Amendment,", len(edits2), "from the Second")
    print("  the Second Amendment's Schedule 3 has the letters of 2072's:", letters(edits2[0]["new"]) == letters(edits2[0]["old"]))
    # what Lean will check, checked here first: the history reaches both texts of the Ministry, letter for letter
    for w in ("after_first", "today", "lawcommission"):
        d = {int(k): v for k, v in json.load(open(os.path.join(ROOT, "data", f"{w}.json")))["articles"].items()}
        bad = [n for n in d if letters(after.get(n, original[n]["text"])) != letters(d[n]["text"])]
        print(f"  2072 + edits vs {w}: {308 - len(bad)} of 308 articles agree; differ: {bad[:20]}{' …' if len(bad) > 20 else ''}")
        s = {int(k): v for k, v in json.load(open(os.path.join(ROOT, "data", f"{w}.json")))["schedules"].items()}
        bad = [k for k in s if letters(after_s.get(k, sched[k]["text"])) != letters(s[k]["text"])]
        print(f"  {' ' * len('2072 + edits vs ' + w)}  {9 - len(bad)} of 9 schedules agree; differ: {bad}")


if __name__ == "__main__":
    main()
