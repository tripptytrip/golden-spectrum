import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.ZMod.Basic
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Abel

/-! GS13. Subset sums, extension, and the effect of one layer. -/
namespace Golden.Jump
open Finset
variable {I G : Type} [DecidableEq I] [AddCommGroup G]
def flip (j s : Finset I) := (s \ j) ∪ (j \ s)
def signed (j : Finset I) (x : I → G) (i : I) := if i ∈ j then -x i else x i

theorem twice (j s : Finset I) : flip j (flip j s) = s := by
  ext i
  by_cases a : i ∈ j <;> by_cases b : i ∈ s <;> simp [flip,a,b]

theorem zero_flip (j s : Finset I) : flip j s = ∅ ↔ s = j := by
  constructor
  · intro h
    rw [← twice j s,h]
    simp [flip]
  · rintro rfl
    simp [flip]

theorem translate (j s : Finset I) (x : I → G) :
    ∑ i ∈ s, signed j x i = (∑ i ∈ flip j s, x i) - ∑ i ∈ j, x i := by
  have h : Disjoint (s \ j) (j \ s) := by
    exact disjoint_left.mpr fun i hi hj => (mem_sdiff.mp hi).2 (mem_sdiff.mp hj).1
  have h1 : ∑ i ∈ s \ j, signed j x i = ∑ i ∈ s \ j, x i :=
    sum_congr rfl fun i hi => ite_eq_right (mem_sdiff.mp hi).2
  have h2 : ∑ i ∈ s ∩ j, signed j x i = -(∑ i ∈ s ∩ j, x i) := by
    rw [← sum_neg_distrib]
    exact sum_congr rfl fun i hi => ite_eq_left (mem_inter.mp hi).2
  have h3 := sum_sdiff (f:=signed j x) (inter_subset_left (s₁:=s) (s₂:=j))
  rw [show s \ (s ∩ j) = s \ j by ext i; by_cases a : i ∈ s <;> simp [a],h1,h2] at h3
  have h4 := sum_sdiff (f:=x) (inter_subset_right (s₁:=s) (s₂:=j))
  rw [show j \ (s ∩ j) = j \ s by ext i; by_cases a : i ∈ j <;> simp [a]] at h4
  rw [← h3,flip,sum_union h,← h4]
  abel

theorem singleton_test (j : Finset I) (x : I → G) :
    (∀ s : Finset I, ∑ i ∈ s, signed j x i = 0 → s = ∅) ↔
    (∀ t : Finset I, ∑ i ∈ t, x i = ∑ i ∈ j, x i → t = j) := by
  constructor
  · intro h t ht
    apply (zero_flip j t).mp
    apply h
    rw [translate,twice,ht,sub_self]
  · intro h s hs
    rw [translate,sub_eq_zero] at hs
    rw [← twice j s,h _ hs,(zero_flip j j).mpr rfl]

theorem extension_test (j : Finset I) (x : I → G) (c : G) :
    (∀ s : Finset I, (∑ i ∈ s, signed j x i) + ((∑ i ∈ j, x i) - c) ≠ 0) ↔
    (∀ t : Finset I, ∑ i ∈ t, x i ≠ c) := by
  have eq (s : Finset I) :
      (∑ i ∈ s, signed j x i) + ((∑ i ∈ j, x i) - c) =
        (∑ i ∈ flip j s, x i) - c := by rw [translate]; abel
  simp only [eq,ne_eq,sub_eq_zero]
  exact ⟨fun h t => by simpa only [twice] using h (flip j t), fun h s => h (flip j s)⟩


noncomputable def R (a d : ℝ) := 1 + 27*a/(a+d)

theorem balance {a d : ℝ} (h : 0 < a+d) :
    R a d = 19 + 9*(a-2*d)/(a+d) := by
  unfold R
  field_simp
  ring

theorem delete_three {a d w : ℝ} (h : 0 < a+d) (k : 0 < a+(d-w)) :
    R a (d-w)-R a d = 27*a*w/((a+d)*(a+(d-w))) := by
  unfold R
  field_simp
  ring

theorem delete_other {a d w : ℝ} (h : 0 < a+d) (k : 0 < a-w+d) :
    R (a-w) d-R a d = -(27*d*w)/((a+d)*(a-w+d)) := by
  unfold R
  field_simp
  ring

theorem ordering {x₆ x₇ x₈ x₉ x₁₀ : ℝ}
    (a : x₆ < 18.626) (b : 19.144 < x₇) (c : 19.099 < x₈ ∧ x₈ < 19.112)
    (d : 19.035 < x₉ ∧ x₉ < 19.046) (e : 19.014 < x₁₀ ∧ x₁₀ < 19.022) :
    x₆ < 19 ∧ 19 < x₁₀ ∧ x₁₀ < x₉ ∧ x₉ < x₈ ∧ x₈ < x₇ := by
  obtain ⟨c₁,c₂⟩ := c
  obtain ⟨d₁,d₂⟩ := d
  obtain ⟨e₁,e₂⟩ := e
  refine ⟨?_,?_,?_,?_,?_⟩ <;> linarith

theorem unique_deletion (gap : ℕ → ℝ) (m : ℕ)
    (neg : gap m < 0) (inside : ∀ k ≤ 10000, k ≠ m → 0 < gap k)
    (tail : ∀ k, 10000 < k → 0 < gap k) (k : ℕ) : gap k < 0 ↔ k = m := by
  constructor
  · intro h
    by_contra hne
    rcases le_or_gt k 10000 with hl|hl
    · exact (inside k hl hne).not_gt h
    · exact (tail k hl).not_gt h
  · intro h
    subst k
    exact neg

theorem local_cancel {l c : ℝ} (h : 1 < l) (hc : 0 < l^2-l-c) :
    (1-c/(l*(l-1))) * (1 + (c*(l^2-1)/(l^2-l-c)-1)/l) = 1 + (c-1)/l := by
  have hp : 0 < l := by linarith
  have h1 : 0 < l-1 := by linarith
  rw [show 1-c/(l*(l-1)) = (l^2-l-c)/(l*(l-1)) by field_simp]
  generalize hd : l^2-l-c = d at hc ⊢
  field_simp
  rw [← hd]
  ring

theorem moment_constant : 4 * ((Nat.choose 12 6 : ℝ)/2^12) < 1 := by
  norm_num [show Nat.choose 12 6 = 924 by decide]

theorem limit_constants {c w : ℝ} (h : c*w=6/5) :
    c*(7*w)/2592 = 7/2160 ∧ c*(7*w)/2592+c*(14*w/3)/96 = 133/2160 := by
  constructor <;> linarith

end Golden.Jump
