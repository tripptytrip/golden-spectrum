import Overlaps

namespace Golden.Overlaps

/-- With u=q^d, the middle fraction is the ratio between the actual local
correction and 1/(q^2-q-1). -/
theorem correction {q u : ℝ} (hq : 11 ≤ q) (hu : 1 ≤ u) :
    1-1001/(1000*u) ≤ q*(u-1)*(q^2-q-1)/(q*u*(q^2-q-1)+1) ∧
    q*(u-1)*(q^2-q-1)/(q*u*(q^2-q-1)+1) ≤ 1 := by
  let A := q*(q^2-q-1)
  have hA : 1000 ≤ A := by
    have h1 : 109 ≤ q^2-q-1 := by nlinarith
    have h2 : (11:ℝ)*109 ≤ q*(q^2-q-1) := by gcongr
    unfold A
    linarith
  have hu0 : 0 < u := by linarith
  have hD : 0 < A*u+1 := add_pos (mul_pos (by linarith) hu0) one_pos
  rw [show q*u*(q^2-q-1)+1 = A*u+1 by unfold A; ring,
    show q*(u-1)*(q^2-q-1) = A*(u-1) by unfold A; ring]
  constructor
  · rw [le_div_iff₀ hD,sub_mul,one_mul,div_mul_eq_mul_div,sub_le_comm,
      le_div_iff₀ (show 0 < (1000:ℝ)*u by positivity)]
    nlinarith [mul_nonneg (sub_nonneg.mpr hA) hu0.le]
  · rw [div_le_iff₀ hD,one_mul]
    linarith

/-- A lower enclosure for any one rank coefficient. -/
theorem signed_term (a : ℝ) {z lo hi : ℝ} (hl : lo ≤ z) (hh : z ≤ hi) :
    min (a*lo) (a*hi) ≤ a*z := by
  rcases le_total 0 a with h|h
  · exact (min_le_left _ _).trans (mul_le_mul_of_nonneg_left hl h)
  · exact (min_le_right _ _).trans (mul_le_mul_of_nonpos_left hh h)

/-- Bound a whole subset contribution before bounding its common multiplier. -/
theorem common_factor {I : Type} (ds : Finset I) (a z lo hi : I → ℝ)
    (hlo : ∀ i ∈ ds, lo i ≤ z i) (hhi : ∀ i ∈ ds, z i ≤ hi i)
    {H L U : ℝ} (hL : L ≤ H) (hU : H ≤ U) (hp : 0 ≤ H) :
    let v := ∑ i ∈ ds, min (a i * lo i) (a i * hi i)
    min (v*L) (v*U) ≤ (∑ i ∈ ds, a i * z i)*H := by
  intro v
  exact (signed_term v hL hU).trans (mul_le_mul_of_nonneg_right
    (Finset.sum_le_sum fun i hi => signed_term (a i) (hlo i hi) (hhi i hi)) hp)

/-- The signed margins used in margins.csv. -/
theorem strict_interval {B C a b : ℝ} (hC : 0 < C)
    (ha : 0 < 3*B+(1-a)*C) (hb : 3*B+(1-b)*C < 0) :
    a < 1+3*B/C ∧ 1+3*B/C < b := by
  rw [← sub_lt_iff_lt_add',lt_div_iff₀ hC,← lt_sub_iff_add_lt',div_lt_iff₀ hC]
  constructor <;> linarith

/-- The same order holds when all exponents are multiplied by 3^t. -/
theorem same_order {t : ℕ} (ht : 0 < t) {x y : ℝ} (h : x < y) :
    1+((9:ℝ)^t-1)/8*(x-1) < 1+((9:ℝ)^t-1)/8*(y-1) := by
  have h9 : (1:ℝ) < 9^t := one_lt_pow₀ (by norm_num) ht.ne'
  exact add_lt_add_right (mul_lt_mul_of_pos_left (sub_lt_sub_right h 1)
    (div_pos (sub_pos.mpr h9) (by norm_num))) 1

theorem compare_six {a b c d e f : ℝ}
    (ha : a=27)
    (hb : 1741/100 < b ∧ b < 1746/100)
    (hc : 1737/100 < c ∧ c < 1738/100)
    (hd : 2207/100 < d ∧ d < 2208/100)
    (he : 1893/100 < e ∧ e < 1895/100)
    (hf : 1857/100 < f ∧ f < 1866/100) :
    a > d ∧ d > e ∧ e > f ∧ f > b ∧ b > c := by
  refine ⟨?_,?_,?_,?_,?_⟩ <;> linarith

end Golden.Overlaps

namespace Golden.Overlaps

/-- In the all-survivor case at the first ternary digit the only successful
triples for the all-positive target are the two constant nonzero triples. -/
theorem two_triples :
    ∀ a b c : ZMod 3,
      (a+b+c = 0 ∧ a ≠ 0 ∧ b ≠ 0 ∧ a+b ≠ 0) ↔
      ((a=1 ∧ b=1 ∧ c=1) ∨ (a=2 ∧ b=2 ∧ c=2)) := by
  decide

theorem removed_mass {V X : ℝ} (hV : 897/1000 < V)
    (hX : 5/16 * V * ((1-2*(155/3124))/(1-155/3124)) ≤ X) :
    2375/10000000 < 2*X/(27*81) := by
  linarith

/-- The three-factor comparison after removing the first all-survivor layer. -/
theorem without_layer {B C D : ℝ} (hB : 495/100000 < B)
    (hC : C < 91/100000) (hD : 2375/10000000 < D) (hd : D < C) :
    23 < 1+3*B/(C-D) := by
  rw [← sub_lt_iff_lt_add',lt_div_iff₀ (sub_pos.mpr hd)]
  linarith

end Golden.Overlaps
