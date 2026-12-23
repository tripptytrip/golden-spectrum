import Mathlib.Algebra.Field.ZMod
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.ZMod.Basic
import Mathlib.Algebra.BigOperators.GroupWithZero.Finset
import Mathlib.Tactic.Ring

/-! GS67. The algebraic test at index three. The sign lattice is X, the
cyclic response group is C, and b identifies the three member labels with
the subgroup killed by 3. The geometric hypotheses are supplied separately. -/
namespace Golden.Visible
open Finset

abbrev T := ZMod 3
variable {X C I : Type*} [AddCommGroup X] [AddCommGroup C] [Fintype I]

theorem sum_answers (f : X →+ C) (b : T →+ C)
    (m : I → X) (y : I → T) (hit : ∀ i, f (m i) = b (y i))
    (d : I → ℤ) :
    f (∑ i, d i • m i) = b (∑ i, (d i : T) * y i) := by
  simp only [map_sum, map_zsmul, hit, ← zsmul_eq_mul]

theorem factor_sum (d w : I → ℤ) (y : I → T) (a : T)
    (reduce : ∀ i, (d i : T) = a * (w i : T)) :
    ∑ i, (d i : T) * y i = a * ∑ i, (w i : T) * y i := by
  rw [mul_sum]
  exact sum_congr rfl fun i _ => by rw [reduce, mul_assoc]

theorem test (f : X →+ C) (b : T →+ C) (inj : Function.Injective b)
    (cyc : ∀ c : C, (∃ t, c = b t) ↔ (3 : ℤ) • c = 0)
    (m : I → X) (y : I → T) (hit : ∀ i, f (m i) = b (y i))
    (s : X) (d w : I → ℤ) (a : T)
    (triple : (3 : ℤ) • s = ∑ i, d i • m i)
    (reduce : ∀ i, (d i : T) = a * (w i : T)) :
    (∃ t, f s = b t) ↔ a = 0 ∨ ∑ i, (w i : T) * y i = 0 := by
  rw [cyc, ← map_zsmul, triple, sum_answers f b m y hit,
      factor_sum d w y a reduce, ← mul_eq_zero]
  exact ⟨fun h => inj (h.trans (map_zero b).symm), fun h => by rw [h, map_zero]⟩

theorem member (f : X →+ C) (b : T →+ C) (inj : Function.Injective b)
    (m : I → X) (y : I → T) (hit : ∀ i, f (m i) = b (y i))
    (s : X) (d : I → ℤ) (row : s = ∑ i, d i • m i) (u : T) :
    f s = b u ↔ ∑ i, (d i : T) * y i = u := by
  rw [row, sum_answers f b m y hit]
  exact inj.eq_iff

theorem agree (a x i j : T) (h : i ≠ j) :
    x + i*a = x + j*a ↔ a = 0 := by
  rw [add_right_inj, ← sub_eq_zero, ← sub_mul, mul_eq_zero]
  simp [sub_ne_zero.mpr h]

theorem hamming (h : ℤ) (lo : 0 ≤ h) (hi : h ≤ 8) :
    3 ∣ 8-2*h ↔ h=1 ∨ h=4 ∨ h=7 := by omega

theorem controller (p n m c : T) :
    p + c = (n + m + c) - (p+n) - (p+m) := by
  have h : (3:T) = 0 := by decide
  calc
    _ = p + c - 3 * p := by rw [h, zero_mul, sub_zero]
    _ = _ := by ring

theorem width (e : ℕ) (pos : 1 ≤ e) (lost : ℕ) (h : lost ≤ 1) :
    let width := 11 - lost + 2*e + 1
    13 ≤ width ∧ (width - 11) / 2 = e ∧ width % 2 = lost := by
  dsimp
  omega

end Golden.Visible

#print axioms Golden.Visible.sum_answers
#print axioms Golden.Visible.factor_sum
#print axioms Golden.Visible.test
#print axioms Golden.Visible.member
#print axioms Golden.Visible.agree
#print axioms Golden.Visible.hamming
#print axioms Golden.Visible.controller
#print axioms Golden.Visible.width
