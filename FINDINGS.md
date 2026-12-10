# Findings so far (10 December 2026)

Each item was found by comparing decoded texts (`tools/extract.py`, `tools/amendments.py`, `tools/compare.py`). Items marked **seen on page** were also checked against a rendered image of the PDF. Items marked **in Lean** are also theorems in `Leanbidhan/Findings.lean`, checked by Lean's kernel against the texts in `Leanbidhan/Const` and `Leanbidhan/Editions`.

**In short:** the Ministry of Law's current text is the 2072 text with both amendments made, letter for letter. The differences are small. Only one, the Law Commission's Article 286(5), is a clause worded differently, and its rules read much the same as the Act's. The First Amendment Act quotes Article 84 with one extra word. The rest are single words, spelling, typing and dates.

## Sources

All in `sources/`, with address and sha256 in `sources/MANIFEST.json`.

| Document | Copies |
|---|---|
| Constitution as promulgated, 2072/06/03 | Ministry of Law Word file (clean Unicode) and PDF |
| First Amendment, 2072 | Ministry of Law PDF |
| Second Amendment, 2077 | Ministry of Law Word file and PDF (Kalimati, with one Preeti character: the closing quotation mark) |
| Text after the First Amendment, 2073 | Ministry of Law PDF |
| Today's text | Ministry of Law PDF; Law Commission PDF (Unicode edition, Bhadra 2081) |

The two copies of the original agree on all 308 articles, apart from the dotted circles in finding 5, and on all nine schedules. (The Word file sets the schedules' item numbers in a table cell of their own; read cell by cell, a lone number looked like a page number and was dropped, so each table row is now read as one line, as the PDF prints it.)

**The Ministry of Law's texts are consistent.** The 2072 text with the First Amendment's four edits gives the Ministry's 2073 consolidated text and its current text, letter for letter, in all 308 articles and the preamble; with the Second Amendment's one edit, in all nine schedules too. In Lean: `constitution_ok` and `schedules_ok`.

Letters are compared with spaces taken out, and with a hyphen (-) read as the dash (–) the Ministry's texts use everywhere: the Second Amendment Act and the Law Commission sometimes type the dash as a hyphen.

## 1. The Law Commission's Article 286(5) is not the First Amendment's wording. Seen on page; in Lean.

The Law Commission's current text (PDF pages 153–154) prints:

> (५) निर्वाचन क्षेत्र निर्धारण आयोगले यस धारा बमोजिम निर्वाचन क्षेत्र निर्धारण गर्दा जनसंख्या र भूगोललाई प्रतिनिधित्वको आधार मानी देहाय बमोजिम गर्नेछः– (क) मुख्य रुपमा जनसंख्यालाई आधार मानी … (ख) … यो संविधान प्रारम्भ हुँदाका बखत कायम रहेका जिल्लामा कम्तीमा एक निर्वाचन क्षेत्र रहने गरी ।

Its footnote says "पहिलो संशोधनद्वारा संशोधित" (amended by the First Amendment). But section 4(1) of the First Amendment Act puts in:

> (५) निर्वाचन क्षेत्र निर्धारण आयोगबाट यस धारा बमोजिम निर्वाचन क्षेत्र निर्धारण गर्दा धारा ८४ को उपधारा (१) को खण्ड (क) को अधीनमा रही प्रतिनिधित्वको लागि जनसंख्यालाई मुख्य र भूगोललाई दोस्रो आधार मानी संघीय कानून बमोजिम प्रदेशमा निर्वाचन क्षेत्र निर्धारण गरिनेछ र प्रदेशभित्र रहेका प्रत्येक जिल्लामा कम्तीमा एक निर्वाचन क्षेत्र रहनेछन् ।

The two say much the same: population first, and at least one constituency per district. The Law Commission's has no reference to Article 84(1)(क) or to federal law, and counts the districts as they stood when the Constitution began.

In Lean: `Findings.not_in_2072`, `Findings.not_after_first` and `Findings.lc_lacks_enacted_286`.

The 2072 original was different again. The Ministry of Law's consolidated texts (2073, and today's) both match the Act. The Law Commission's wording may come from the amendment bill as first tabled. That is a guess: it still needs checking against the Gazette and Parliament's record of the bill.

## 2. The Law Commission's Article 42(1) is not the Act's wording. In Lean.

The Act says "जनजाती, मधेशी, थारु … रुपले … **राज्यका** निकायमा". The Law Commission prints "जनजाति, मधेसी, थारू … रूपले … **राज्यको** निकायमा". Its Article 84(1)(क) also drops "का" from "विशिष्टताका आधारमा". In Lean: `Findings.lc_42_reads` and `Findings.act_42_reads`.

## 3. The Law Commission's spelling. In Lean, as a list of articles.

There are 91 changes in 49 articles, none of them made by any amendment. ं before क/ख/ग/घ becomes ङ्: संकटकाल → सङ्कटकाल, अपांगता → अपाङ्गता, लिंग → लिङ्ग, मूल्यांकन → मूल्याङ्कन. It is the same word in a different spelling, but it is not the enacted text.

One conversion went wrong: **लैंगिक → "लैंङ्गिक"**, 11 times: in the preamble and Articles 12 (twice), 18 (three times), 19, 38, 50, 252 and 253. The correct form would be लैङ्गिक. Article 42(1) has "लैंङ्गिक" too, but there it is the First Amendment's own spelling: the Act prints it (seen on page), and the Law Commission copies it.

Counting findings 1 to 4 together, the Law Commission's letters differ from the law in the preamble and 61 articles: 8, 9, 12, 14, 17, 18, 19, 26, 28, 30, 31, 38, 39, 42, 43, 50, 51, 54, 56, 62, 67, 70, 76, 84, 85, 86, 104, 113, 123, 130, 140, 141, 149, 164, 176, 177, 211, 238, 240, 241, 242, 243, 245, 246, 248, 250, 251, 252, 253, 255, 256, 258, 259, 267, 268, 273, 275, 283, 286, 293, 297. In Lean: `lc_differs`, checked one Part at a time. Article 296 used to be on this list, but its only difference is "व्यवस्थापिका-संसद" typed with a hyphen, which is now read as the dash.

## 4. Other differences between the two current texts, still to read one by one

For example: "मन्त्रिपरिषद्गठन" → "मन्त्रिपरिषद गठन", "तर" → "र", "आयोगबाट" → "आयोगले", "अर्को" → "अर्का", "(८)" → "८)". There are 53 such changes in 28 articles (`tools/compare.py`).

## 5. Malformed characters in the official files

- **Dotted circles (◌) in the original's PDF:** printed in 12 articles (30, 51, 62, 67, 76, 90, 104, 113, 141, 157, 164, 246), caused by typing slips such as "हुुनेछ" and "रहेकोे".
- **Typos in the Law Commission's text:**
  - "दुव्र्यवहार" for दुर्व्यवहार, and "व्यासाद्र्धले" for व्यासार्द्धले (5 times, Schedule 1). Seen on page.
  - "लार्ई" and "पुर्यार्इ": ा + र् + इ typed to look like "ाई".
  - "कार्र्यमा", with the reph doubled.
- The heading of Article 135 has no full stop after the number.

## 6. The First Amendment quotes Article 84 with an extra word. In Lean.

Section 3 of the First Amendment Act replaces, in Article 84(1)(क), the words “भूगोल र जनसंख्याको आधारमा”. The 2072 text says "भूगोल र जनसंख्या आधारमा", without "को". The words the Act quotes are not in the article at all. What was meant is clear: the Ministry's later texts show the replacement made anyway, so the history takes out the words that were actually there (`MISQUOTED` in `tools/amendments.py`).

In Lean: `Findings.first_amendment_misquotes_84` (the Act's words are nowhere in Article 84 the day before) and `Findings.what_84_said`.

## 7. The official sources disagree on dates

The Second Amendment's own text says "राजपत्रमा प्रकाशित मिति २०७७।०३।१८". The Law Commission's table gives "प्रमाणीकरण र प्रकाशन मिति २०७७।०३।०४".

## 8. The Second Amendment changed the emblem's picture, not its words. In Lean.

Section 2 of the Second Amendment Act replaces Schedule 3, the national emblem, with "the Schedule 3 attached", which the Act prints after its sections. Its words are the words of the 2072 Schedule 3: heading, the article it belongs to (धारा ९ को उपधारा (२)), title and note. Only the Act types the heading as "अनुसूची-३", with a hyphen. What the Act replaces is the emblem drawn in the schedule, with the map of Nepal adopted in 2077, which takes in Limpiyadhura, Lipulekh and Kalapani. Lean reads text, not pictures, so the change itself is outside what it checks.

The Act also closes its quotation with a Preeti character (‘), which that font draws as ”. `tools/decode.py` reads it as ”.

In Lean: the edit is a splice replacing the whole of Schedule 3, checked by `schedules_ok`; `Findings.second_amendment_same_words` proves the schedule's letters are the same the day before and on the day of the Amendment.

The emblems on the project's page are the pictures in the Ministry's PDFs: the 2072 text (page 206) and the Act (page 2). The Ministry's current text has the same picture as the Act, pixel for pixel.

## 9. The Law Commission's schedules all differ from the law. Seen on page; in Lean, in part.

Comparing letters, all nine of the Law Commission's schedules differ from the law (`lcSchedules_differs`). Two changes are in the words:

- **The anthem's first word.** Schedule 2 opens "सयौं थुँगा फूलका" in the law. The Law Commission prints "सयौ थुँगा फूलका" (PDF page 172), and "सयौं" is nowhere in its Schedule 2. In Lean: `Findings.anthem`, `Findings.anthem_lc` and `Findings.anthem_lc_lacks`.
- **Schedule 6, item 1, the provinces' first power**, is "प्रदेश प्रहरी प्रशासन र शान्ति सुरक्षा" in the law. The Law Commission prints "प्रदेशको प्रहरी प्रशासन र शान्ति सुरक्षा" (PDF page 179). In Lean: `Findings.province_police`, `Findings.province_police_lc` and `Findings.province_police_law`.

The rest is spelling and layout:

- respelling as in finding 3: रंगको → रङ्गको (Schedules 1 and 3), ओखलढुंगा → ओखलढुङ्गा (Schedule 4), तथ्यांक → तथ्याङ्क (Schedules 5, 6, 8 and 9), अपांगता → अपाङ्गता (Schedule 8);
- in the lists of powers (Schedules 5 to 9), a full stop after every item number, and "विषयहरू" spelled "विषयहरु" in four of them;
- typos: "व्यासाद्र्धले" for व्यासार्द्धले (finding 5), "टे«डमार्क" for ट्रेडमार्क (Schedule 5) and "रजिष्टे्रशन" for रजिष्ट्रेशन (Schedule 8);
- Schedule 6, item 20: the comma after "यातायात" is dropped;
- Schedule 4 sets Provinces 5, 6 and 7 side by side where the law sets two in a row, so the heading "प्रदेश नं. ७" comes earlier in reading order. Same words, different order.

## Not yet checked against the Gazette

Every text here is the Ministry of Law's or the Law Commission's. The Nepal Gazette (राजपत्र) prints the law as enacted, and two of its issues would settle findings 1, 2, 6 and 7:

| Gazette issue | Settles |
|---|---|
| Extraordinary issue (अतिरिक्ताङ्क) of Falgun 2072, around 2072/11/16, with the First Amendment | 1 (Article 286(5)), 2 (Article 42(1)), 6 (the Article 84 quote) |
| Extraordinary issue of Asar 2077, with the Second Amendment | 7 (2077/03/04 or 2077/03/18) |

Neither is online, as of 10 December 2026:

- The Department of Printing's Gazette index, https://dop.gov.np/pages/nepal-gazette-collection-main-table-of-contents-book/, lists every year from 2008 to 2083. Its own note says Gazettes from 2008 to 2082 are still being moved to the new site. For 2080 to 2083 the issues are on dop.gov.np. The pages for 2072 and 2077 there (`/category/Ari-2072/`, `/category/Ari-2077/` and the numbered issues) exist but are empty, and a search for संविधान संशोधन finds nothing. A scan of the site's numbered pages found none from 2072 or 2077, though the scan was not complete.
- For 2079 and earlier the index links to the old site, `http://rajpatra.dop.gov.np/welcome/list_by_type/{0 or 1}/YYYY` (0 for extraordinary issues, 1 for numbered ones). The name resolves, but every connection timed out, from browsers and from curl. It may be down, or reachable only from inside Nepal.

## Still to do

- Get the two Gazette issues above, from the Department of Printing or once dop.gov.np has them, to settle findings 1, 2, 6 and 7.
- Read the differences in finding 4 one by one.
