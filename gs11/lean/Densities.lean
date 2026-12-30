import Stages
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Tactic.FieldSimp

/-! The numerical consequences of the prime distribution argument in the paper.
The analytic input identifying densities with these sums is outside this file. -/
namespace Golden.Density

noncomputable section

def layer (h : ℕ) : ℝ := (1/3) * (1/9:ℝ)^h

theorem layer_prob (h : ℕ) :
    1/(2*(3:ℝ)^h) * (2/3^(h+1)) = layer h := by
  unfold layer
  rw [div_pow,one_pow,pow_succ,show (9:ℝ) = 3^2 by norm_num, pow_right_comm]
  field_simp

theorem layer_total : HasSum layer (3/8) := by
  have hh := (hasSum_geometric_of_lt_one (by norm_num : (0:ℝ) ≤ 1/9)
    (by norm_num)).mul_left (1/3)
  norm_num at hh
  exact hh

theorem early_mass (t : ℕ) :
    ∑ h ∈ Finset.range t, layer h = (3/8:ℝ) * (1-(1/9:ℝ)^t) := by
  induction t with
  | zero => simp
  | succ t ih =>
    rw [Finset.sum_range_succ,ih,layer,pow_succ]
    ring

/-- A further common factor 3^t shifts the surviving layers by t. -/
theorem delay {w : ℕ → ℝ} {C : ℝ} (t : ℕ)
    (hw : HasSum (fun j => layer j * w j / 3) C) :
    HasSum (fun j => layer (t+j) * w j / 3) ((1/9:ℝ)^t*C) := by
  convert hw.mul_left ((1/9:ℝ)^t) using 1
  funext j
  unfold layer
  rw [pow_add]
  ring

/-- For one sign there is a single vanishing requirement at each layer. -/
theorem one_sign (B : ℝ) :
    HasSum (fun j => layer j * (B*(1/3:ℝ)^j) / 3) (3/26*B) := by
  have hw := (hasSum_geometric_of_lt_one (by norm_num : (0:ℝ) ≤ 1/27)
    (by norm_num)).mul_left (B/9)
  convert hw using 1
  · funext j
    unfold layer
    rw [show (1/27:ℝ) = (1/9)*(1/3) by norm_num,mul_pow]
    ring
  · ring

theorem two_signs (P Q : ℝ) :
    HasSum (fun j => layer j * (P*(1/3:ℝ)^j - Q*(1/9:ℝ)^j) / 3)
      (3/26*P - 9/80*Q) := by
  have hw := (hasSum_geometric_of_lt_one (by norm_num : (0:ℝ) ≤ 1/81)
    (by norm_num)).mul_left (Q/9)
  convert (one_sign P).sub hw using 1
  · funext j
    unfold layer
    rw [show (1/81:ℝ) = (1/9)*(1/9) by norm_num,mul_pow]
    ring
  · ring

def unitMass (t : ℕ) (C : ℝ) := (1/9:ℝ)^t*C
def zeroMass (t : ℕ) (B C : ℝ) := unitMass t C + 3/8 * (1-(1/9:ℝ)^t) * B
def bound (t : ℕ) := (13*(9:ℝ)^t - 9)/4

theorem prime_ratio (t : ℕ) (B : ℝ) :
    zeroMass t B (3/26*B) = bound t * unitMass t (3/26*B) := by
  unfold unitMass zeroMass bound
  unfold unitMass
  rw [div_pow,one_pow]
  field_simp
  ring

theorem gap (t : ℕ) (B C : ℝ) :
    bound t * unitMass t C - zeroMass t B C =
      13/4 * (1-(1/9:ℝ)^t) * (C-3/26*B) := by
  unfold zeroMass bound unitMass
  rw [div_pow,one_pow]
  field_simp
  ring

theorem strict_bias {t : ℕ} (ht : 0 < t) {B C : ℝ} (hb : 0 < B) (hc : 3/26*B < C) :
    unitMass t C < zeroMass t B C ∧ zeroMass t B C < bound t * unitMass t C := by
  have h : 0 < 1-(1/9:ℝ)^t :=
    sub_pos.mpr (pow_lt_one₀ (by norm_num) (by norm_num) ht.ne')
  constructor
  · unfold zeroMass
    exact lt_add_of_pos_right _ (by positivity)
  · apply sub_pos.mp
    rw [gap]
    exact mul_pos (mul_pos (by norm_num) h) (sub_pos.mpr hc)

theorem first_ratios : bound 0 = 1 ∧ bound 1 = 27 ∧ bound 2 = 261 := by
  norm_num [bound]

end
end Golden.Density
