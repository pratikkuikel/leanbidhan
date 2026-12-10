-- Adapted from Leanvidhan (https://github.com/Kuberwastaken/leanvidhan), Leanvidhan/Kernel/Search.lean,
-- Copyright 2026 Kuber Mehta, Apache License 2.0. Changes: namespace, comments; only the search and speaks_iff kept.
import Leanbidhan.Kernel.Cite
/-!
# Asking the text questions

`contains` searches a text. The kernel runs the search, so both answers are
proofs: the words are there, or they are nowhere in it.
-/

namespace Bidhan

namespace Text

def scan (t q : Text) : Nat → Bool
  | 0 => t.has 0 q
  | i + 1 => t.has (i + 1) q || scan t q i

/-- `q` stands somewhere in `t`. -/
def contains (t q : Text) : Bool := scan t q (t.len - q.len)

theorem scan_iff (t q : Text) : ∀ n, scan t q n = true ↔ ∃ i, i ≤ n ∧ t.has i q = true
  | 0 => by
    constructor
    · intro h; exact ⟨0, Nat.le_refl _, h⟩
    · rintro ⟨i, hi, h⟩
      have : i = 0 := by omega
      subst this; exact h
  | n + 1 => by
    simp only [scan, Bool.or_eq_true, scan_iff t q n]
    constructor
    · rintro (h | ⟨i, hi, h⟩)
      · exact ⟨n + 1, Nat.le_refl _, h⟩
      · exact ⟨i, by omega, h⟩
    · rintro ⟨i, hi, h⟩
      by_cases e : i = n + 1
      · subst e; exact Or.inl h
      · exact Or.inr ⟨i, by omega, h⟩

theorem contains_iff {t q : Text} : t.contains q = true ↔ ∃ i, t.has i q = true := by
  unfold contains
  rw [scan_iff]
  constructor
  · rintro ⟨i, _, h⟩; exact ⟨i, h⟩
  · rintro ⟨i, h⟩
    refine ⟨i, ?_, h⟩
    simp only [has, Bool.and_eq_true] at h
    have := Nat.le_of_ble_eq_true h.1
    omega

end Text

/-- A text, if there is one, has these words in it. -/
def hears : Option Text → Text → Bool
  | some t, q => t.contains q
  | none, _ => false

/-- The article, on that day, has these words in it. `false` if there is no such article. -/
def Article.speaks (a : Article) (d : Day) (q : Text) : Bool := hears (a.on d) q

theorem Article.speaks_iff {a : Article} {d : Day} {q : Text} : a.speaks d q = true ↔ Says a d q := by
  unfold speaks Says
  cases h : a.on d with
  | none => simp [hears]
  | some t =>
    simp only [hears, Text.contains_iff]
    constructor
    · rintro ⟨i, hi⟩; exact ⟨t, i, rfl, hi⟩
    · rintro ⟨u, i, hu, hi⟩
      cases hu; exact ⟨i, hi⟩

end Bidhan
