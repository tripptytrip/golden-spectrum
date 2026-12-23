import Mathlib.Tactic.Ring
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Data.Finset.Card

/-! GS68. Local algebra and the count theorem. The record at a group is
encoded by 0 for a miss, 1 for the common name, 2 for the new name.
Here the height is the number of successive zero digits. -/
namespace Golden.Agreement

def reply (h : ℕ) : ℕ → ℕ
  | 0 => 1
  | j+1 => if h < j then 0 else if h = j then 2 else 1

def meet (h i j : ℕ) : Prop := reply h i = reply h j ∧ reply h i ≠ 0
instance (h i j : ℕ) : Decidable (meet h i j) := by unfold meet; infer_instance

theorem reach (h j : ℕ) : reply h (j+1) ≠ 0 ↔ j ≤ h := by
  simp only [reply]
  split_ifs <;> simp_all

theorem common (h i j : ℕ) (order : i < j+1) : meet h i (j+1) ↔ j+1 ≤ h := by
  cases i <;> simp only [meet, reply] <;> split_ifs <;> simp_all <;> omega

theorem first_change (h j : ℕ) : reply h (j+1) = 2 ↔ h = j := by
  simp only [reply]
  split_ifs <;> simp_all
  omega

theorem total {G : Type} (groups : Finset G) (height : G → ℕ)
    (i j : ℕ) (order : i < j+1) :
    (groups.filter (fun g => meet (height g) i (j+1))).card =
    (groups.filter (fun g => j+1 ≤ height g)).card := by
  congr 1
  ext g
  simp [common _ _ _ order]

theorem largest (c : ℕ → ℕ) (dec : ∀ i j, i ≤ j → c j ≤ c i)
    (i j : ℕ) (diff : i ≠ j) : c (max i j) ≤ c (max i 1) := by
  apply dec
  omega

theorem attain (i : ℕ) :
    ∃ j : ℕ, i ≠ j ∧ max i j = max i 1 := by
  by_cases h : i = 0
  · exact ⟨1, by omega, by omega⟩
  · exact ⟨0, by omega, by omega⟩

theorem four (a b c d : ℤ)
    (ha : a = 1 ∨ a = -1) (hb : b = 1 ∨ b = -1)
    (hc : c = 1 ∨ c = -1) (hd : d = 1 ∨ d = -1)
    (r : 3 ∣ a+b+c+d) : a+b+c+d = 0 := by
  omega

theorem carry (q a z t : ℤ) (hq : q ≠ 0) (ha : a = q * t) :
    (3*q) ∣ a + q*z ↔ 3 ∣ t+z := by
  rw [ha, ← mul_add, mul_comm 3 q]
  constructor
  · rintro ⟨b,h⟩
    exact ⟨b, mul_left_cancel₀ hq (h.trans (mul_assoc q 3 b))⟩
  · rintro ⟨b,h⟩
    exact ⟨b, by rw [h,mul_assoc]⟩

theorem next (q a z : ℤ) (hq : q ≠ 0) (ha : a = q*z) :
    (3*q) ∣ a ↔ 3 ∣ z := by
  simpa using carry q a 0 z hq ha

theorem triple (u v : ℤ) (hu : ¬ 3 ∣ u) (h : 3 ∣ v-u) :
    ¬ 3 ∣ v := by omega

end Golden.Agreement

#print axioms Golden.Agreement.reach
#print axioms Golden.Agreement.common
#print axioms Golden.Agreement.first_change
#print axioms Golden.Agreement.total
#print axioms Golden.Agreement.largest
#print axioms Golden.Agreement.attain
#print axioms Golden.Agreement.four
#print axioms Golden.Agreement.carry
#print axioms Golden.Agreement.next
#print axioms Golden.Agreement.triple
