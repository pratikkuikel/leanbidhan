import Leanbidhan.Const
import Leanbidhan.Kernel.Search
import Leanbidhan.Editions.LawCommission
import Leanbidhan.Editions.LawCommission.Schedules
/-!
# What the texts show

Every statement here is checked by Lean's kernel against the texts in `Const/` and `Editions/`.
A `cite` fails to compile if its words are not in the article on that day; a theorem that says words
are absent (`speaks … = false`) is a search of the whole article that found nothing.

What Lean cannot check is whether those texts are what the official PDFs and Word files say: that is
done by `tools/extract.py` and the comparisons it prints, and by looking at the printed page.
-/
namespace Bidhan
namespace Findings

/-- The example in `Kernel/Cite.lean`: at least a third of each party's members in the House of Representatives are women. -/
cite one_third_women : a84 at 20721116 says "कम्तीमा एक तिहाइ सदस्य महिला"

/-! ## The First Amendment (16 Falgun 2072) -/

/-- What the amended article 42(1) gives, in the Act's own words. -/
cite inclusion : a42 at firstAmendment says "राज्यका निकायमा सहभागिताको हक हुनेछ"

/-- Article 84(1)(क) after the First Amendment. -/
cite new_basis : a84 at firstAmendment says "जनसंख्या र भौगोलिक अनुकुलता तथा विशिष्टताका आधारमा"

/-- **The First Amendment misquotes article 84.** Section 3 replaces the words
“भूगोल र जनसंख्याको आधारमा”. On the day before, article 84 did not contain them anywhere… -/
theorem first_amendment_misquotes_84 :
    a84.speaks 20721115 (law!"भूगोल र जनसंख्याको आधारमा") = false := by decide +kernel

/-- …it said "भूगोल र जनसंख्या आधारमा", without "को". The history takes these words out instead. -/
cite what_84_said : a84 at 20721115 says "भूगोल र जनसंख्या आधारमा"

/-! ## Article 286(5): the Law Commission prints words no one enacted

The Law Commission's edition of Bhadra 2081 marks article 286(5) "पहिलो संशोधनद्वारा संशोधित"
(amended by the First Amendment) and prints a clause (क) beginning "मुख्य रुपमा जनसंख्यालाई आधार मानी". -/

theorem lc_prints_286 : lc286.contains (law!"मुख्य रुपमा जनसंख्यालाई आधार मानी") = true := by decide +kernel

/-- Those words were not in article 286 as promulgated… -/
theorem not_in_2072 : a286.speaks commencement (law!"मुख्य रुपमा जनसंख्यालाई आधार मानी") = false := by
  decide +kernel

/-- …nor after the First Amendment. -/
theorem not_after_first : a286.speaks firstAmendment (law!"मुख्य रुपमा जनसंख्यालाई आधार मानी") = false := by
  decide +kernel

/-- What the First Amendment did put in article 286(5)… -/
cite enacted_286 : a286 at firstAmendment says "धारा ८४ को उपधारा (१) को खण्ड (क) को अधीनमा रही"

/-- …is not in the Law Commission's article 286 at all. -/
theorem lc_lacks_enacted_286 :
    lc286.contains (law!"धारा ८४ को उपधारा (१) को खण्ड (क) को अधीनमा रही") = false := by decide +kernel

/-! ## Article 42(1): the Law Commission's wording is not the Act's -/

theorem lc_42_reads : lc42.contains (law!"राज्यको निकायमा") = true := by decide +kernel
theorem act_42_reads : a42.speaks firstAmendment (law!"राज्यको निकायमा") = false := by decide +kernel

/-! ## How far the Law Commission's edition is from the law

Comparing letters only (spaces aside), the Law Commission's text differs from the law in the preamble
and in 61 of the 308 articles: `Bidhan.lc_differs` in `Editions/LawCommission.lean`, checked one Part at a
time. Most of it is respelling (संकटकाल → सङ्कटकाल, अपांगता → अपाङ्गता); see FINDINGS.md for the list. -/

theorem lc_differs_count : lcDiffers.length = 62 := by rw [lc_differs]; rfl

/-- The preamble: the law says "लैंगिक"; the Law Commission prints "लैंङ्गिक". -/
theorem preamble_law : preamble.speaks commencement (law!"लैंगिक") = true := by decide +kernel
theorem preamble_lc : lc0.contains (law!"लैंङ्गिक") = true := by decide +kernel

/-! ## The Second Amendment (4 Asar 2077)

Section 2 of the Act replaces Schedule 3, the national emblem, with "the Schedule 3 attached", which
the Act prints after its sections. -/

/-- Schedule 3 is changed once, by the Second Amendment. -/
theorem s3_changed_once : s3.edits.map (·.day) = [secondAmendment] := rfl

/-- **The Second Amendment changed the picture, not the words.** The Schedule 3 it puts in has the letters
of the Schedule 3 of 2072, spaces aside, and the Act's hyphen read as the Constitution's dash. What the
Act replaced is the emblem drawn there, with its map of Nepal: a picture, which Lean does not see. -/
theorem second_amendment_same_words : sameLetters (s3.on 20770303) (s3.on secondAmendment) = true := by
  decide +kernel

/-! ## The schedules in the Law Commission's edition

All nine differ from the law (`lcSchedules_differs`): mostly respelling and a full stop after each item
number, but also these two. -/

/-- The national anthem, Schedule 2, begins "सयौं थुँगा फूलका" in the law… -/
cite anthem : s2 at commencement says "सयौं थुँगा फूलका हामी एउटै माला"

/-- …and "सयौ थुँगा फूलका", without the dot, in the Law Commission's edition, which has no "सयौं" at all. -/
theorem anthem_lc : lcS2.contains (law!"सयौ थुँगा फूलका") = true := by decide +kernel
theorem anthem_lc_lacks : lcS2.contains (law!"सयौं") = false := by decide +kernel

/-- Schedule 6, the provinces' powers, item 1 in the law: "प्रदेश प्रहरी प्रशासन"… -/
cite province_police : s6 at commencement says "१ प्रदेश प्रहरी प्रशासन र शान्ति सुरक्षा"

/-- …and in the Law Commission's edition "प्रदेशको प्रहरी प्रशासन", words the law does not have. -/
theorem province_police_lc : lcS6.contains (law!"प्रदेशको प्रहरी प्रशासन") = true := by decide +kernel
theorem province_police_law : s6.speaks commencement (law!"प्रदेशको प्रहरी प्रशासन") = false := by decide +kernel

end Findings
end Bidhan
