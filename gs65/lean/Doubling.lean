import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! GS65. Work with integer weights listed in strictly increasing order.
The sum of the first n entries is `total f n`. Only those entries are constrained. -/
namespace Golden.Doubling

def total (f : ℕ → ℤ) : ℕ → ℤ
  | 0 => 0
  | n+1 => total f n + f n

def rises (f : ℕ → ℤ) (n : ℕ) : Prop :=
  ∀ i : ℕ, i+1 < n → f i < f (i+1)

theorem term {f : ℕ → ℤ} {n i : ℕ} (inc : rises f n) (hi : i < n) :
    f 0 + (i : ℤ) ≤ f i := by
  induction i with
  | zero => simp
  | succ j ih =>
    have h := inc j hi
    have t := ih (by omega)
    omega

theorem lower (f : ℕ → ℤ) (n : ℕ) (inc : rises f n) :
    2 * (n:ℤ) * f 0 + (n:ℤ) * (n-1:ℤ) ≤ 2 * total f n := by
  induction n with
  | zero => simp [total]
  | succ j ih =>
    have h := ih (fun i hi => inc i (by omega))
    have t := term inc (i:=j) (by omega)
    rw [total, Nat.cast_succ]
    linarith

theorem equality (f : ℕ → ℤ) (n : ℕ) (inc : rises f n) (pos : 1 ≤ f 0)
    (upper : 2*total f n ≤ (n:ℤ)*(n+1:ℤ)) :
    ∀ i : ℕ, i < n → f i = (i:ℤ)+1 := by
  induction n with
  | zero => intro i hi; omega
  | succ j ih =>
    have inc' : rises f j := fun i hi => inc i (by omega)
    have a := lower f j inc'
    have b := term inc (i:=j) (by omega)
    have c := mul_le_mul_of_nonneg_left pos (show 0 ≤ (j:ℤ) by omega)
    rw [total, Nat.cast_succ] at upper
    intro i hi
    by_cases e : i = j
    · subst i
      linarith
    · exact ih inc' (by linarith) i (by omega)

theorem stepGap {f : ℕ → ℤ} {n i : ℕ} (inc : rises f n) (hi : i < n)
    (skip : 4 ≤ f 2) (lo : 2 ≤ i) : (i:ℤ)+2 ≤ f i := by
  induction i with
  | zero => omega
  | succ j ih =>
    by_cases h : j = 1
    · subst j
      norm_num
      exact skip
    · have a := inc j hi
      have b := ih (by omega) (by omega)
      omega

theorem skipThree (f : ℕ → ℤ) (n : ℕ) (inc : rises f n) (pos : 1 ≤ f 0)
    (skip : 4 ≤ f 2) :
    (n:ℤ)*((n:ℤ)+1)+2*((n:ℤ)-2) ≤ 2*total f n := by
  induction n with
  | zero => simp [total]
  | succ j ih =>
    have inc' : rises f j := fun i hi => inc i (by omega)
    by_cases h : 2 ≤ j
    · have a := ih inc'
      have b := stepGap inc (i:=j) (by omega) skip h
      rw [total, Nat.cast_succ]
      linarith
    · have a := lower f (j+1) inc
      have b := mul_le_mul_of_nonneg_left pos (show 0 ≤ ((j+1:ℕ):ℤ) by omega)
      push_cast at *
      linarith

/-- With 2k distinct positive integer weights, f lists all of them and g lists
the k fixed weights. The other k have prescribed doubled sum 2k^2 + k - 6.
`link` follows since the other half omits 3. `split` is the inequality from
a column positive on just the smallest fixed row among the fixed rows. -/
theorem force (k : ℕ) (hk : 4 ≤ k) (f g : ℕ → ℤ) (pos : 1 ≤ f 0)
    (inc : rises f (2*k)) (subinc : rises g k)
    (link : f 2 = 3 → g 0 ≤ 3)
    (account : 2*total f (2*k) = 2*total g k + 2*(k:ℤ)^2 + (k:ℤ) - 6)
    (split : 2*total g k ≤ 2*(k:ℤ)^2 + (k:ℤ) - 6 + 4*g 0) :
    ∀ i : ℕ, i < 2*k → f i = (i:ℤ)+1 := by
  have m : g 0 ≤ 3 := by
    by_contra h
    have t := term inc (i:=2) (by omega)
    have omitted : 4 ≤ f 2 := by
      have bad : f 2 ≠ 3 := fun a => h (link a)
      omega
    have a := skipThree f (2*k) inc pos omitted
    have b := lower g k subinc
    push_cast at a
    have c : (k:ℤ)+2 ≤ g 0 := by linarith
    have d : (4:ℤ) ≤ k := by omega
    have e := mul_le_mul_of_nonneg_left c (show 0 ≤ (k:ℤ)-2 by omega)
    nlinarith
  apply equality f (2*k) inc pos
  push_cast
  linarith

theorem outerPair (n : ℤ) : (n+1)+(n+4) = (n+2)+(n+3) := by ring

theorem flip (e : ℕ) : (3:ℤ)^e+2*3^e = 3^(e+1) := by
  rw [pow_succ]
  ring

set_option maxHeartbeats 3000000 in
theorem sixteen (x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 x11 x12 x13 x14 x15 x16 : ℤ) :
  (
    x1+x2+x3+x4+x8+x9+x12+x13+x16 = x5+x6+x7+x10+x11+x14+x15 ∧
    x2+x3+x5+x8+x9+x12+x13+x16 = x1+x4+x6+x7+x10+x11+x14+x15 ∧
    x1+x3+x6+x8+x9+x12+x13+x16 = x2+x4+x5+x7+x10+x11+x14+x15 ∧
    x3+x7+x8+x9+x12+x13+x16 = x1+x2+x4+x5+x6+x10+x11+x14+x15 ∧
    x3+x4+x5+x6+x9+x12+x13+x16 = x1+x2+x7+x8+x10+x11+x14+x15 ∧
    x1+x2+x3+x5+x7+x9+x12+x13+x16 = x4+x6+x8+x10+x11+x14+x15 ∧
    x2+x3+x6+x7+x9+x12+x13+x16 = x1+x4+x5+x8+x10+x11+x14+x15 ∧
    x1+x2+x3+x4+x8+x10+x11+x14+x15 = x5+x6+x7+x9+x12+x13+x16 ∧
    x3+x4+x5+x12+x13+x15+x16 = x1+x2+x6+x7+x8+x9+x10+x11+x14 ∧
    x3+x4+x6+x12+x13+x14+x16 = x1+x2+x5+x7+x8+x9+x10+x11+x15 ∧
    x2+x3+x4+x7+x11+x12+x13+x16 = x1+x5+x6+x8+x9+x10+x14+x15 ∧
    x1+x2+x3+x5+x6+x10+x12+x13+x16 = x4+x7+x8+x9+x11+x14+x15 ∧
    x1+x3+x5+x7+x8+x13+x15+x16 = x2+x4+x6+x9+x10+x11+x12+x14 ∧
    x1+x3+x6+x7+x8+x12+x15+x16 = x2+x4+x5+x9+x10+x11+x13+x14 ∧
    x2+x3+x4+x5+x6+x7+x12+x13+x16 = x1+x8+x9+x10+x11+x14+x15) ↔
  (
    x2 = 2*x1 ∧
    x3 = 3*x1 ∧
    x4 = 4*x1 ∧
    x5 = 5*x1 ∧
    x6 = 6*x1 ∧
    x7 = 7*x1 ∧
    x8 = 8*x1 ∧
    x9 = 9*x1 ∧
    x10 = 10*x1 ∧
    x11 = 11*x1 ∧
    x12 = 12*x1 ∧
    x13 = 13*x1 ∧
    x14 = 14*x1 ∧
    x15 = 15*x1 ∧
    x16 = 16*x1) := by
  constructor
  · rintro ⟨h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12, h13, h14, h15⟩
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> linarith
  · rintro ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩
    refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> ring

end Golden.Doubling

#print axioms Golden.Doubling.term
#print axioms Golden.Doubling.lower
#print axioms Golden.Doubling.equality
#print axioms Golden.Doubling.stepGap
#print axioms Golden.Doubling.skipThree
#print axioms Golden.Doubling.force
#print axioms Golden.Doubling.outerPair
#print axioms Golden.Doubling.flip
#print axioms Golden.Doubling.sixteen
