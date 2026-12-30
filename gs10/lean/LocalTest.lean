import Compose
import Signature

/-! A local sufficient condition for isolating a prescribed collection of starts.
All statements concern a specified prime and a specified root of 5. -/
namespace Golden.Separation
open Golden.Powers
variable {p : ℕ} [Fact p.Prime] {s : ZMod p} {n D : ℕ}

structure Data (s : ZMod p) (n D : ℕ) : Prop where
  root : s^2 = 5
  four : (4 : ZMod p) ≠ 0
  size : 2*n*D = p-1
  step : ((2+s)^2)^n = 1

theorem annihilate (a : Data s n D) {v : Seed} (ht : ev s v ≠ 0)
    (hb : ev (-s) v ≠ 0) : ((ratio s v)^n)^D = 1 := by
  unfold ratio
  rw [← pow_mul,← pow_mul,← mul_assoc,a.size]
  exact ZMod.pow_card_sub_one_eq_one (div_ne_zero ht hb)

theorem evaluate {v w : Seed} (hs : s^2 = 5) (hb : ev (-s) v ≠ 0) {k c b : ℕ}
    (e : power v k = scale c (point w b)) :
    ev (-s) w ≠ 0 ∧ (ratio s v)^k = ((2+s)^4)^b * ratio s w := by
  have neg : (-s)^2 = 5 := by rw [neg_sq,hs]
  have sc (u : ZMod p) (x : Seed) : ev u (scale c x) = (c : ZMod p)*ev u x := by
    simp only [ev,scale]
    push_cast
    ring
  have h : ev (-s) (power v k) ≠ 0 := by rw [ev_power neg]; exact pow_ne_zero _ hb
  rw [e,sc,ev_point neg] at h
  have hc : (c : ZMod p) ≠ 0 := fun hz => h (by rw [hz,zero_mul])
  refine ⟨fun hz => h (by rw [hz,mul_zero,mul_zero]),?_⟩
  rw [← ratio_point hs]
  have eq : ratio s (power v k) = (ratio s v)^k := by
    rw [ratio,ev_power hs,ev_power neg,← div_pow,pow_right_comm,ratio]
  rw [← eq,e,ratio,sc,sc,mul_div_mul_left _ _ hc,ratio]

theorem test {v : Seed} (hs : s^2 = 5) (h4 : (4 : ZMod p) ≠ 0)
    (hb : ev (-s) v ≠ 0) (j : ℕ) :
    p ∣ term v j ↔ (2+s)^2 * (((2+s)^4)^j * ratio s v) = 1 := by
  have hn : ev (-s) (point v j) ≠ 0 := by
    rw [ev_point (by rw [neg_sq,hs] : (-s)^2 = 5)]
    exact mul_ne_zero (pow_ne_zero _ (by simpa [sub_eq_add_neg] using (units hs).2)) hb
  rw [term,zero_test hs h4 hn,ratio_point hs]

theorem isolate_only (a : Data s n D) {v w : Seed} (ht : ev s v ≠ 0)
    (hb : ev (-s) v ≠ 0) {k c b : ℕ} (hc : k.Coprime D)
    (e : power v k = scale c (point w b)) (hit : occurs p w) :
    (ratio s v)^n = 1 := by
  obtain ⟨hw,he⟩ := evaluate a.root hb e
  obtain ⟨j,hj⟩ := hit
  have hz := congrArg (fun t : ZMod p => t^n) ((test a.root a.four hw j).mp hj)
  have h4 : ((2+s)^4)^n = 1 := by
    rw [show 4 = 2*2 by rfl, pow_mul,pow_right_comm,a.step,one_pow]
  simp only [mul_pow,a.step,pow_right_comm ((2+s)^4) j,h4,one_pow,one_mul] at hz
  have h : ((ratio s v)^n)^k = 1 := by
    rw [pow_right_comm,he,mul_pow,pow_right_comm _ b,h4,one_pow,hz,one_mul]
  have hd := Nat.dvd_gcd (orderOf_dvd_of_pow_eq_one h)
    (orderOf_dvd_of_pow_eq_one (annihilate a ht hb))
  rw [hc.gcd_eq_one] at hd
  simpa using (orderOf_dvd_iff_pow_eq_one.mp hd)

theorem isolate_all (a : Data s n D) {v w : Seed}
    (hb : ev (-s) v ≠ 0) {h c b : ℕ} (hk : n ∣ 2*h+1)
    (e : power v (2*h+1) = scale c (point w b)) (good : (ratio s v)^n = 1) (i : ℕ) :
    p ∣ term w ((2*h+1)*i+h+b) := by
  obtain ⟨hw,he⟩ := evaluate a.root hb e
  have powk (x : ZMod p) (hx : x^n = 1) : x^(2*h+1) = 1 := by
    obtain ⟨z,ez⟩ := hk
    rw [ez,pow_mul,hx,one_pow]
  have rt : (2+s)^2 * ((2+s)^4)^((2*h+1)*i+h) = 1 := by
    rw [← pow_mul,← pow_add,show 2+4*((2*h+1)*i+h) = 2*(2*h+1)*(2*i+1) by ring,
      pow_mul,pow_mul,powk _ a.step,one_pow]
  rw [test a.root a.four hw,pow_add,mul_assoc,← he,powk _ good,mul_one,rt]

end Golden.Separation
