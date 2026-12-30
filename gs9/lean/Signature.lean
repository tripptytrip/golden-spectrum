import Hierarchy
import Mathlib.RingTheory.RootsOfUnity.PrimitiveRoots
import Mathlib.Tactic.FieldSimp

/-! Exact criterion for a given known prime to recur in a powered family. -/
namespace Golden.Powers
variable {p : ℕ} [Fact p.Prime]

def ev (s : ZMod p) (v : Seed) : ZMod p := v.1 + s*v.2

def ratio (s : ZMod p) (v : Seed) := (ev s v / ev (-s) v)^2

theorem units {s : ZMod p} (hs : s^2 = 5) : (2+s) ≠ 0 ∧ (2-s) ≠ 0 := by
  have h : (2+s)*(2-s) = -1 := by linear_combination -hs
  exact ⟨fun e => by simp [e] at h,fun e => by simp [e] at h⟩

theorem ev_step {s : ZMod p} (hs : s^2 = 5) (v : Seed) :
    ev s (step v) = (2+s)*ev s v := by
  simp only [step,ev]
  push_cast
  linear_combination -(v.2 : ZMod p)*hs

theorem ev_power {s : ZMod p} (hs : s^2 = 5) (v : Seed) (k : ℕ) :
    ev s (power v k) = (ev s v)^k := by
  induction k with
  | zero => simp [power,ev]
  | succ k ih =>
    rw [power,pow_succ,← ih]
    simp only [ev,prod]
    push_cast
    linear_combination -((power v k).2 : ZMod p)*v.2*hs

theorem ev_point {s : ZMod p} (hs : s^2 = 5) (v : Seed) (j : ℕ) :
    ev s (point v j) = (2+s)^j * ev s v := by
  induction j with
  | zero => simp [point]
  | succ j ih => rw [point,ev_step hs,ih,pow_succ',mul_assoc]

theorem ratio_point {s : ZMod p} (hs : s^2 = 5) (v : Seed) (j : ℕ) :
    ratio s (point v j) = ((2+s)^4)^j * ratio s v := by
  have hs' : (-s)^2 = 5 := by rw [neg_sq,hs]
  have h : (2+s)/(2+ -s) = -((2+s)^2) := by
    apply (div_eq_iff (show 2+ -s ≠ 0 from (by simpa [sub_eq_add_neg] using (units hs).2))).mpr
    linear_combination -(2+s)*hs
  unfold ratio
  rw [ev_point hs,ev_point hs',mul_div_mul_comm,← div_pow,h,mul_pow,
    pow_right_comm,neg_sq,← pow_mul (2+s) 2 2]

theorem zero_test {s : ZMod p} (hs : s^2 = 5) (h4 : (4 : ZMod p) ≠ 0)
    {v : Seed} (hn : ev (-s) v ≠ 0) :
    p ∣ U v ↔ (2+s)^2 * ratio s v = 1 := by
  have he : (2+s)^2*(ev s v)^2 - (ev (-s) v)^2 =
      (4*(2+s))*(U v : ZMod p) := by
    simp only [ev,U]
    push_cast
    linear_combination ((v.1 : ZMod p)^2 + (2*s+8)*v.1*v.2 +
      (s^2+4*s+8)*v.2^2) * hs
  rw [ratio,div_pow,← mul_div_assoc,div_eq_iff (pow_ne_zero _ hn),one_mul,
    ← sub_eq_zero,he,mul_eq_zero,← CharP.cast_eq_zero_iff (ZMod p) p]
  simp [mul_ne_zero h4 (units hs).1]

def occurs (p : ℕ) (v : Seed) := ∃ j, p ∣ term v j

theorem occurs_iff {s : ZMod p} {d : ℕ} [NeZero d] (hs : s^2 = 5)
    (h4 : (4 : ZMod p) ≠ 0) (hd : IsPrimitiveRoot ((2+s)^4) d)
    {v : Seed} (hn : ev (-s) v ≠ 0) :
    occurs p v ↔ ((2+s)^2)^d * (ratio s v)^d = 1 := by
  have iff_j (j : ℕ) : p ∣ term v j ↔
      ((2+s)^4)^j * ((2+s)^2 * ratio s v) = 1 := by
    have hvj : ev (-s) (point v j) ≠ 0 := by
      rw [ev_point (by rw [neg_sq,hs] : (-s)^2 = 5)]
      exact mul_ne_zero (pow_ne_zero _ (by simpa [sub_eq_add_neg] using (units hs).2)) hn
    rw [term,zero_test hs h4 hvj,ratio_point hs,mul_left_comm]
  rw [← mul_pow]
  constructor
  · rintro ⟨j,hj⟩
    have he := congrArg (fun a : ZMod p => a^d) ((iff_j j).mp hj)
    rwa [mul_pow,pow_right_comm _ j,hd.pow_eq_one,one_pow,one_mul,one_pow] at he
  · intro h
    have inv : (((2+s)^2 * ratio s v)⁻¹)^d = 1 := by rw [inv_pow,h,inv_one]
    obtain ⟨j,_,hj⟩ := hd.eq_pow_of_pow_eq_one inv
    refine ⟨j,(iff_j j).mpr ?_⟩
    rw [hj,inv_mul_cancel₀]
    intro he
    rw [he,zero_pow (NeZero.ne d)] at h
    exact zero_ne_one h

theorem powered_iff {s : ZMod p} {d : ℕ} [NeZero d] (hs : s^2 = 5)
    (h4 : (4 : ZMod p) ≠ 0) (hd : IsPrimitiveRoot ((2+s)^4) d)
    {v w : Seed} (hn : ev (-s) v ≠ 0) {k c a : ℕ}
    (he : power v k = scale c (point w a)) :
    occurs p w ↔ ((2+s)^2)^d * ((ratio s v)^d)^k = 1 := by
  have hs' : (-s)^2 = 5 := by rw [neg_sq,hs]
  have sc (b : ZMod p) (x : Seed) : ev b (scale c x) = (c : ZMod p)*ev b x := by
    simp only [ev,scale]
    push_cast
    ring
  have h : ev (-s) (power v k) ≠ 0 := by rw [ev_power hs']; exact pow_ne_zero _ hn
  rw [he,sc,ev_point hs'] at h
  have hc : (c : ZMod p) ≠ 0 := fun e => h (by rw [e,zero_mul])
  have hw : ev (-s) w ≠ 0 := fun e => h (by rw [e,mul_zero,mul_zero])
  have eq : (ratio s v)^k = ((2+s)^4)^a * ratio s w := by
    rw [← ratio_point hs]
    have e : ratio s (power v k) = (ratio s v)^k := by
      rw [ratio,ev_power hs,ev_power hs',← div_pow,pow_right_comm,ratio]
    rw [← e,he,ratio,sc,sc,mul_div_mul_left _ _ hc,ratio]
  rw [occurs_iff hs h4 hd hw,pow_right_comm (ratio s v),eq,mul_pow,
    pow_right_comm _ a,hd.pow_eq_one,one_pow,one_mul]

/-- If the prime occurs at a base, it recurs on its powered branch at
exactly the odd exponents, or at all exponents. -/
theorem inherited_iff {s : ZMod p} {d : ℕ} [NeZero d] (hs : s^2 = 5)
    (h4 : (4 : ZMod p) ≠ 0) (hd : IsPrimitiveRoot ((2+s)^4) d)
    {v w : Seed} (hn : ev (-s) v ≠ 0) (hit : occurs p v) {k c a : ℕ}
    (he : power v k = scale c (point w a)) :
    occurs p w ↔ Odd k ∨ ((2+s)^2)^d = 1 := by
  let x := ((2+s)^2)^d
  have hx : x*x = 1 := by
    unfold x
    rw [← sq,pow_right_comm,← pow_mul (2+s) 2 2]
    exact hd.pow_eq_one
  have hh : x*(ratio s v)^d = 1 := (occurs_iff hs h4 hd hn).mp hit
  have hne : x ≠ 0 := by intro hz; rw [hz,zero_mul] at hx; exact zero_ne_one hx
  have eq : (ratio s v)^d = x := mul_left_cancel₀ hne (hh.trans hx.symm)
  rw [powered_iff hs h4 hd hn he,eq]
  change x*x^k = 1 ↔ Odd k ∨ x = 1
  rcases Nat.even_or_odd k with ⟨b,rfl⟩|⟨b,rfl⟩
  · rw [← two_mul,pow_mul,sq,hx,one_pow,mul_one]
    have ho : ¬Odd (2*b) := by rw [Nat.odd_iff]; omega
    simp [ho]
  · rw [pow_succ,pow_mul,sq,hx,one_pow,one_mul,hx]
    exact iff_of_true rfl (Or.inl ⟨b,rfl⟩)

end Golden.Powers
