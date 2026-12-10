-- Adapted from Leanvidhan (https://github.com/Kuberwastaken/leanvidhan), Leanvidhan/Kernel/History.lean,
-- Copyright 2026 Kuber Mehta, Apache License 2.0. Changes: Nepali dates and sources; `ok` compares letters
-- (`Text.squeeze`) because the sources space words differently; blame and folding left out.
import Leanbidhan.Kernel.Text
/-!
# Articles, amendments and the passage of time

An article is the text promulgated on 3 Asoj 2072, a list of dated edits, and the
text in force today. `Article.ok` runs the edits and asks whether they lead from
the first to the last. Each edit must find the exact words it claims to remove,
in the place it claims to find them.

Days are Bikram Sambat dates written yyyymmdd, so 16 Falgun 2072 is `20721116`
and comparing days is comparing numbers.
-/

namespace Bidhan

abbrev Day := Nat

/-- 3 Asoj 2072 (20 September 2015): the Constitution is promulgated and in force (article 308). -/
def commencement : Day := 20720603
/-- 16 Falgun 2072: the First Amendment is certified. -/
def firstAmendment : Day := 20721116
/-- 4 Asar 2077: the Second Amendment is certified. -/
def secondAmendment : Day := 20770304

/-- What made a change. -/
inductive Source where
  /-- नेपालको संविधान (… संशोधन): the N-th Amendment -/
  | amendment (n : Nat)
  deriving Repr, DecidableEq

inductive Op where
  | create (new : Text)
  | splice (pos : Nat) (old new : Text)
  | omit
  deriving Repr, DecidableEq

structure Edit where
  source : Source
  /-- the section of the amending Act that makes this edit -/
  sec : String
  day : Day
  op : Op
  deriving Repr

/-- Apply one edit. The outer `none` means the edit does not fit the text it was given. -/
def Op.run : Op → Option Text → Option (Option Text)
  | .create new, none => bif Nat.blt new.code (256 ^ new.len) then some (some new) else none
  | .splice i old new, some t =>
    bif t.has i old && Nat.blt new.code (256 ^ new.len) then some (some (t.splice i old.len new)) else none
  | .omit, some _ => some none
  | _, _ => none

/-- An accepted splice really does replace `old` by `new` and touches nothing else. -/
theorem Op.run_splice {i : Nat} {old new t u : Text} (h : (Op.splice i old new).run (some t) = some (some u)) :
    (t.bytes.drop i).take old.len = old.bytes ∧
    u.bytes = t.bytes.take i ++ new.bytes ++ t.bytes.drop (i + old.len) := by
  cases hb : (t.has i old && Nat.blt new.code (256 ^ new.len)) with
  | false => simp [Op.run, hb] at h
  | true =>
    simp only [Op.run, hb, Bool.cond_true, Option.some.injEq] at h
    rw [Bool.and_eq_true] at hb
    subst h
    refine ⟨Text.has_sound hb.1, Text.splice_bytes ?_ (Nat.le_of_ble_eq_true hb.2)⟩
    have h1 := hb.1
    simp only [Text.has, Bool.and_eq_true] at h1
    exact Nat.le_of_ble_eq_true h1.1

structure Article where
  /-- "42", "84", … ; the preamble is "0" -/
  id : String
  title : String
  /-- भाग: "1" … "35" -/
  part : String
  adopted : Option Text
  edits : List Edit
  today : Option Text

/-- Run edits in order, each no earlier than the last. -/
def replay : List Edit → Day → Option Text → Option (Option Text)
  | [], _, t => some t
  | e :: es, d, t => bif Nat.ble d e.day then (match e.op.run t with | some u => replay es e.day u | none => none) else none

/-- The same letters, spaces aside. -/
def sameLetters : Option Text → Option Text → Bool
  | none, none => true
  | some a, some b => let a := a.squeeze; let b := b.squeeze; Nat.beq a.len b.len && Nat.beq a.code b.code
  | _, _ => false

theorem sameLetters_eq {a b : Option Text} (h : sameLetters a b = true) : a.map Text.squeeze = b.map Text.squeeze := by
  cases a <;> cases b <;> simp_all [sameLetters]
  rename_i a b
  obtain ⟨h1, h2⟩ := h
  cases ha : a.squeeze; cases hb : b.squeeze
  simp_all

/-- Positions where an edition's letters are not the law's, spaces aside: `i` is the first article's number. -/
def differAt : Nat → List Article → List Text → List Nat
  | i, a :: as, t :: ts => bif sameLetters (some t) a.today then differAt (i + 1) as ts else i :: differAt (i + 1) as ts
  | _, _, _ => []

namespace Article

/-- Text of 2072 + every edit = today's text, letter for letter. -/
def ok (a : Article) : Bool :=
  match replay a.edits 0 a.adopted with
  | some t => sameLetters t a.today
  | none => false

/-- What `ok` means: every edit fits, and what they make has today's bytes, spaces aside. -/
theorem ok_sound {a : Article} (h : a.ok = true) :
    ∃ t, replay a.edits 0 a.adopted = some t ∧
      (t.map Text.squeeze).map Text.bytes = (a.today.map Text.squeeze).map Text.bytes := by
  unfold ok at h
  split at h
  · rename_i t ht; exact ⟨t, ht, by rw [sameLetters_eq h]⟩
  · cases h

/-- The edits in force by the end of a day. -/
def upTo (a : Article) (d : Day) : List Edit := a.edits.filter (fun e => Nat.ble e.day d)

/-- The article as it stood at the end of day `d`, as the amendments made it. -/
def on (a : Article) (d : Day) : Option Text := (replay (a.upTo d) 0 a.adopted).getD none

end Article
end Bidhan
