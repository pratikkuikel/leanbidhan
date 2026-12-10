import Leanbidhan
/-! Prints what the main theorems rest on. tools/audit.sh fails if anything but Lean's standard axioms appears. -/
open Bidhan
#print axioms Text.splice_bytes
#print axioms Text.squeeze_bytes
#print axioms Op.run_splice
#print axioms Article.ok_sound
#print axioms Article.speaks_iff
#print axioms part03_ok
#print axioms part08_ok
#print axioms part32_ok
#print axioms constitution_ok
#print axioms schedules_ok
#print axioms Findings.first_amendment_misquotes_84
#print axioms Findings.what_84_said
#print axioms Findings.not_in_2072
#print axioms Findings.not_after_first
#print axioms Findings.lc_lacks_enacted_286
#print axioms lc_differs
#print axioms Findings.lc_differs_count
#print axioms lcSchedules_differs
#print axioms Findings.second_amendment_same_words
#print axioms Findings.anthem_lc_lacks
#print axioms Findings.province_police_law
