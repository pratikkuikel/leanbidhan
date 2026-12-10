-- Adapted from Leanvidhan (https://github.com/Kuberwastaken/leanvidhan), Leanvidhan/Kernel/Text.lean,
-- Copyright 2026 Kuber Mehta, Apache License 2.0. Changes: namespace Vidhan -> Bidhan, imports, comments.
/-!
# Text as a number

A provision is stored as one natural number: its bytes, read in base 256, first
byte least significant. Gödel numbered the sentences of arithmetic so that
arithmetic could talk about them. Here the reason is humbler. Lean's kernel
multiplies, divides and compares numbers of any size natively, so cutting a
clause out of an article, or checking that a quotation is word for word, is a
few arithmetic operations however long the article is.

Nothing about that arithmetic is taken on trust. `dec` reads a number back into
bytes, and the theorems below say what each operation does to those bytes:
`splice_dec` is the one the amendment history rests on.

Core Lean only. No Mathlib, no axioms beyond the standard ones.
-/

namespace Bidhan

/-- Bytes to number, first byte least significant. -/
def enc : List Nat → Nat
  | [] => 0
  | b :: bs => b + 256 * enc bs

/-- The first `n` bytes of a number. -/
def dec : Nat → Nat → List Nat
  | 0, _ => []
  | n + 1, c => c % 256 :: dec n (c / 256)

@[simp] theorem dec_length : ∀ n c, (dec n c).length = n
  | 0, _ => rfl
  | n + 1, c => by simp [dec, dec_length n]

theorem dec_lt : ∀ n c, ∀ b ∈ dec n c, b < 256
  | 0, _, b, h => by simp [dec] at h
  | n + 1, c, b, h => by
    simp only [dec, List.mem_cons] at h
    rcases h with h | h
    · subst h; exact Nat.mod_lt _ (by decide)
    · exact dec_lt n _ b h

/-- Reading back what was written. -/
theorem dec_enc : ∀ bs : List Nat, (∀ b ∈ bs, b < 256) → dec bs.length (enc bs) = bs
  | [], _ => rfl
  | b :: bs, h => by
    have hb : b < 256 := h b (by simp)
    have ih := dec_enc bs (fun x hx => h x (by simp [hx]))
    have h1 : (b + 256 * enc bs) % 256 = b := by omega
    have h2 : (b + 256 * enc bs) / 256 = enc bs := by omega
    simp only [List.length_cons, enc, dec, h1, h2, ih]

/-- Two texts of the same length with the same number are the same text. -/
theorem enc_injective {a b : List Nat} (ha : ∀ x ∈ a, x < 256) (hb : ∀ x ∈ b, x < 256)
    (hl : a.length = b.length) (h : enc a = enc b) : a = b := by
  rw [← dec_enc a ha, ← dec_enc b hb, hl, h]

theorem dec_append : ∀ m n c, dec (m + n) c = dec m c ++ dec n (c / 256 ^ m)
  | 0, n, c => by simp [dec]
  | m + 1, n, c => by
    have e : m + 1 + n = (m + n) + 1 := by omega
    rw [e]
    simp only [dec, List.cons_append]
    rw [dec_append m n (c / 256), Nat.div_div_eq_div_mul, Nat.pow_succ, Nat.mul_comm (256 ^ m) 256]

/-- Bytes above position `n` do not matter. -/
theorem dec_add_mul : ∀ n c d, dec n (c + 256 ^ n * d) = dec n c
  | 0, _, _ => rfl
  | n + 1, c, d => by
    have e : c + 256 ^ (n + 1) * d = c + 256 * (256 ^ n * d) := by
      rw [Nat.pow_succ, Nat.mul_comm (256 ^ n) 256, Nat.mul_assoc]
    have h1 : (c + 256 * (256 ^ n * d)) % 256 = c % 256 := by omega
    have h2 : (c + 256 * (256 ^ n * d)) / 256 = c / 256 + 256 ^ n * d := by omega
    rw [e]; simp only [dec]; rw [h1, h2, dec_add_mul n]

theorem dec_mod (n c : Nat) : dec n (c % 256 ^ n) = dec n c := by
  have h := dec_add_mul n (c % 256 ^ n) (c / 256 ^ n)
  rw [Nat.mod_add_div] at h
  exact h.symm

/-- A text: how many bytes, and the number they spell. -/
structure Text where
  len : Nat
  code : Nat
  deriving DecidableEq, Repr

namespace Text

def bytes (t : Text) : List Nat := dec t.len t.code

/-- Canonical: no bits beyond the stated length. Then equal bytes means equal number. -/
def Wf (t : Text) : Prop := t.code < 256 ^ t.len

instance (t : Text) : Decidable t.Wf := inferInstanceAs (Decidable (_ < _))

def empty : Text := ⟨0, 0⟩

def ofString (s : String) : Text :=
  let bs := s.toUTF8.toList.map UInt8.toNat
  ⟨bs.length, enc bs⟩

/-- For people: `#eval` prints the words. -/
def toString (t : Text) : String :=
  let b := ByteArray.mk ((dec t.len t.code).map UInt8.ofNat).toArray
  (String.fromUTF8? b).getD "(not utf-8)"

instance : ToString Text := ⟨toString⟩

/-- `n` bytes of `t` from position `i`. -/
def slice (t : Text) (i n : Nat) : Text := ⟨n, t.code / 256 ^ i % 256 ^ n⟩

/-- Put `new` where `n` bytes stood at position `i`. -/
def splice (t : Text) (i n : Nat) (new : Text) : Text :=
  ⟨i + (new.len + (t.len - (i + n))),
   t.code % 256 ^ i + 256 ^ i * (new.code + 256 ^ new.len * (t.code / 256 ^ (i + n)))⟩

theorem slice_bytes {t : Text} {i n : Nat} (h : i + n ≤ t.len) :
    (t.slice i n).bytes = (t.bytes.drop i).take n := by
  obtain ⟨k, hk⟩ : ∃ k, t.len = i + (n + k) := ⟨t.len - (i + n), by omega⟩
  simp only [slice, bytes, dec_mod]
  rw [hk, dec_append, dec_append n k]
  rw [List.drop_append_of_le_length (by simp), List.drop_eq_nil_of_le (by simp), List.nil_append,
    List.take_append_of_le_length (by simp), List.take_of_length_le (by simp)]

/-- **The arithmetic is text editing.** What stood before position `i` and after the cut is
untouched, and `new` stands between. -/
theorem splice_bytes {t new : Text} {i n : Nat} (h : i + n ≤ t.len) (hn : new.Wf) :
    (t.splice i n new).bytes = t.bytes.take i ++ new.bytes ++ t.bytes.drop (i + n) := by
  obtain ⟨k, hk⟩ : ∃ k, t.len = (i + n) + k := ⟨t.len - (i + n), by omega⟩
  have hp : 0 < 256 ^ i := Nat.pow_pos (by decide)
  have hq : 0 < 256 ^ new.len := Nat.pow_pos (by decide)
  have hr : t.len - (i + n) = k := by omega
  simp only [splice, bytes, hr]
  rw [dec_append i, dec_add_mul, dec_mod]
  have e1 : (t.code % 256 ^ i + 256 ^ i * (new.code + 256 ^ new.len * (t.code / 256 ^ (i + n)))) / 256 ^ i
      = new.code + 256 ^ new.len * (t.code / 256 ^ (i + n)) := by
    rw [Nat.add_mul_div_left _ _ hp, Nat.div_eq_of_lt (Nat.mod_lt _ hp), Nat.zero_add]
  rw [e1, dec_append new.len k, dec_add_mul]
  have e2 : (new.code + 256 ^ new.len * (t.code / 256 ^ (i + n))) / 256 ^ new.len = t.code / 256 ^ (i + n) := by
    rw [Nat.add_mul_div_left _ _ hq, Nat.div_eq_of_lt hn, Nat.zero_add]
  rw [e2, hk, dec_append (i + n) k]
  have a1 : List.take i (dec (i + n) t.code ++ dec k (t.code / 256 ^ (i + n))) = dec i t.code := by
    rw [List.take_append_of_le_length (by simp), dec_append i n]; simp
  have a2 : List.drop (i + n) (dec (i + n) t.code ++ dec k (t.code / 256 ^ (i + n))) = dec k (t.code / 256 ^ (i + n)) := by
    simp
  rw [a1, a2, List.append_assoc]

/-- `q` stands in `t` at position `i`, byte for byte. One division and one comparison. -/
def has (t : Text) (i : Nat) (q : Text) : Bool := Nat.ble (i + q.len) t.len && Nat.beq (t.code / 256 ^ i % 256 ^ q.len) q.code

theorem has_sound {t q : Text} {i : Nat} (h : t.has i q = true) : (t.bytes.drop i).take q.len = q.bytes := by
  simp only [has, Bool.and_eq_true] at h
  have h1 := Nat.le_of_ble_eq_true h.1
  have h2 := Nat.eq_of_beq_eq_true h.2
  rw [← slice_bytes h1]
  simp only [slice, bytes, h2]

end Text
/-! ## Letters only

PDFs do not record where one word ends and the next begins; each source spaces
the same words its own way ("२.सार्वभौमसत्ता" and "२. सार्वभौमसत्ता"). So texts
from different sources are compared with every space taken out. `squeeze` does
that inside the kernel, one byte at a time, and `squeeze_bytes` proves it takes
out the spaces and nothing else. -/

/-- Walk `k` bytes of `c`, keeping all but spaces. `acc` holds the `n` bytes kept so far; `p = 256 ^ n`. -/
def squeezeGo : Nat → Nat → Nat → Nat → Nat → Text
  | 0, _, n, _, acc => ⟨n, acc⟩
  | k + 1, c, n, p, acc =>
    bif Nat.beq (c % 256) 32 then squeezeGo k (c / 256) n p acc
    else squeezeGo k (c / 256) (n + 1) (p * 256) (acc + p * (c % 256))

/-- The text with every space (byte 32) taken out. -/
def Text.squeeze (t : Text) : Text := squeezeGo t.len t.code 0 1 0

/-- Adding one byte on top. -/
theorem dec_snoc {n acc b : Nat} (ha : acc < 256 ^ n) (hb : b < 256) :
    dec (n + 1) (acc + 256 ^ n * b) = dec n acc ++ [b] := by
  have hp : 0 < 256 ^ n := Nat.pow_pos (by decide)
  rw [dec_append n 1, dec_add_mul]
  have e : (acc + 256 ^ n * b) / 256 ^ n = b := by
    rw [Nat.add_mul_div_left _ _ hp, Nat.div_eq_of_lt ha, Nat.zero_add]
  rw [e]; simp [dec, Nat.mod_eq_of_lt hb]

theorem squeezeGo_bytes : ∀ (k c n acc : Nat), acc < 256 ^ n →
    (squeezeGo k c n (256 ^ n) acc).bytes = dec n acc ++ (dec k c).filter (fun b => b != 32)
  | 0, c, n, acc, _ => by simp [squeezeGo, Text.bytes, dec]
  | k + 1, c, n, acc, ha => by
    have hb : c % 256 < 256 := Nat.mod_lt _ (by decide)
    cases h : Nat.beq (c % 256) 32 with
    | true =>
      have h32 : c % 256 = 32 := Nat.eq_of_beq_eq_true h
      simp only [squeezeGo, h, Bool.cond_true]
      rw [squeezeGo_bytes k (c / 256) n acc ha]
      simp [dec, h32]
    | false =>
      have h32 : c % 256 ≠ 32 := Nat.ne_of_beq_eq_false h
      simp only [squeezeGo, h, Bool.cond_false]
      have hp : 256 ^ n * 256 = 256 ^ (n + 1) := (Nat.pow_succ 256 n).symm
      have ha' : acc + 256 ^ n * (c % 256) < 256 ^ (n + 1) := by
        rw [Nat.pow_succ]
        calc acc + 256 ^ n * (c % 256) < 256 ^ n * (c % 256 + 1) := by rw [Nat.mul_add, Nat.mul_one]; omega
          _ ≤ 256 ^ n * 256 := Nat.mul_le_mul_left _ hb
      rw [hp, squeezeGo_bytes k (c / 256) (n + 1) _ ha', dec_snoc ha hb]
      simp [dec, h32]

/-- **`squeeze` takes out the spaces and nothing else.** -/
theorem Text.squeeze_bytes (t : Text) : t.squeeze.bytes = t.bytes.filter (fun b => b != 32) := by
  have := squeezeGo_bytes t.len t.code 0 0 (by decide)
  simpa [Text.squeeze, Text.bytes, dec] using this

end Bidhan
