import Leanbidhan.Const
import Leanbidhan.Kernel.Search
import Leanbidhan.Editions.LawCommission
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
and in 62 of the 308 articles: `Bidhan.lc_differs` in `Editions/LawCommission.lean`, checked one Part at a
time. Most of it is respelling (संकटकाल → सङ्कटकाल, अपांगता → अपाङ्गता); see FINDINGS.md for the list. -/

theorem lc_differs_count : lcDiffers.length = 63 := by rw [lc_differs]; rfl

/-- The preamble: the law says "लैंगिक"; the Law Commission prints "लैंङ्गिक". -/
theorem preamble_law : preamble.speaks commencement (law!"लैंगिक") = true := by decide +kernel
theorem preamble_lc : lc0.contains (law!"लैंङ्गिक") = true := by decide +kernel

end Findings
end Bidhan
