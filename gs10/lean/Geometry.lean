import Golden.Local
import Golden.Return

/-! Positive representations, descent, and the two lines modulo a known prime. -/
namespace Golden.Maps

def Pos (v : Seed) := 0 < v.1 ∧ 0 < v.2

theorem positive {v : Seed} (h : start v) (i : ℕ) : Pos (point v i) := by
  induction i with
  | zero => exact ⟨h.1,h.2.1⟩
  | succ i ih =>
    unfold Pos at *
    simp only [point,step]
    constructor <;> omega

theorem step_not_start {v : Seed} (h : Pos v) : ¬ start (step v) := by
  simp only [Pos,start,step] at *
  omega

theorem descent {v w : Seed} (hv : start v) (hw : start w) (i j : ℕ)
    (he : point v i = point w j) : v = w ∧ i = j := by
  induction i generalizing j with
  | zero =>
    cases j with
    | zero => exact ⟨he,rfl⟩
    | succ j =>
      change v = step (point w j) at he
      exact (step_not_start (positive hw j) (he ▸ hv)).elim
  | succ i ih =>
    cases j with
    | zero =>
      change step (point v i) = w at he
      exact (step_not_start (positive hv i) (he.symm ▸ hw)).elim
    | succ j =>
      simp only [point,step,Prod.mk.injEq] at he
      have ee : point v i = point w j := by ext <;> omega
      exact ⟨(ih j ee).1,congrArg Nat.succ (ih j ee).2⟩

theorem five_free {v : Seed} (h : start v) (i : ℕ) : ¬ 5 ∣ (point v i).1 := by
  induction i with
  | zero => exact h.2.2.2.1
  | succ i ih => simp only [point,step]; omega

theorem nonzero_mod {p : ℕ} [Fact p.Prime] {v : Seed} (h : start v) (i : ℕ) :
    ¬ ((point v i).1 : ZMod p) = 0 ∨ ¬ ((point v i).2 : ZMod p) = 0 := by
  have h₀ : ¬ ((v.1 : ZMod p) = 0 ∧ (v.2 : ZMod p) = 0) := by
    rw [CharP.cast_eq_zero_iff,CharP.cast_eq_zero_iff]
    rintro ⟨ha,hb⟩
    have hd := Nat.dvd_gcd ha hb
    rw [h.2.2.1.gcd_eq_one] at hd
    exact (Fact.out : p.Prime).not_dvd_one hd
  exact not_and_or.mp (mod_step_nonzero h₀ i)

def Same (p : ℕ) (v w : Seed) := v.1*w.2 ≡ v.2*w.1 [MOD p]
def Other (p : ℕ) (v w : Seed) := v.1*w.1 ≡ 5*v.2*w.2 [MOD p]

theorem same_iff (p : ℕ) (v w : Seed) :
    Same p v w ↔ (v.1 : ZMod p) * w.2 = (v.2 : ZMod p) * w.1 := by
  rw [Same, ← ZMod.natCast_eq_natCast_iff]
  push_cast
  rfl

theorem other_iff (p : ℕ) (v w : Seed) :
    Other p v w ↔ (v.1 : ZMod p) * w.1 = 5*(v.2 : ZMod p) * w.2 := by
  rw [Other, ← ZMod.natCast_eq_natCast_iff]
  push_cast
  rfl

theorem form (p : ℕ) (v : Seed) : p ∣ U v ↔
    (v.1 : ZMod p)^2 + 5*v.1*v.2 + 5*v.2^2 = 0 := by
  rw [← CharP.cast_eq_zero_iff (ZMod p) p, U]
  push_cast
  rfl

theorem lines {p : ℕ} [Fact p.Prime] {v w : Seed}
    (hv : p ∣ U v) (hw : p ∣ U w) : Same p v w ∨ Other p v w := by
  rw [same_iff,other_iff,← sub_eq_zero,← sub_eq_zero (a := (v.1 : ZMod p)*w.1),
    ← mul_eq_zero]
  rw [form] at hv hw
  linear_combination (w.1 : ZMod p)*w.2*hv - (v.1 : ZMod p)*v.2*hw

theorem lines_iff {p : ℕ} [Fact p.Prime] {v : Seed} (h : start v) (i : ℕ)
    (hv : p ∣ term v i) (w : Seed) :
    p ∣ U w ↔ Same p (point v i) w ∨ Other p (point v i) w := by
  refine ⟨fun hw => lines hv hw, fun hf => ?_⟩
  have hxy := nonzero_mod (p := p) h i
  have hv₀ := (form p (point v i)).mp hv
  rw [form]
  rw [same_iff,other_iff] at hf
  have hfive := five_free h i
  generalize (point v i).1 = t, (point v i).2 = r at hxy hv₀ hf hfive
  have hr : (r : ZMod p) ≠ 0 := by
    intro he
    exact hxy.elim (fun ht => ht (by simpa [he] using hv₀)) (fun hh => hh he)
  have ht : (t : ZMod p) ≠ 0 := by
    intro he
    have he5 : (5 : ZMod p) * (r : ZMod p)^2 = 0 := by simpa [he] using hv₀
    have hp5 := (mul_eq_zero.mp he5).resolve_right (pow_ne_zero _ hr)
    have hd : p ∣ 5 := (CharP.cast_eq_zero_iff (ZMod p) p 5).mp (by simpa using hp5)
    have hp := ((show Nat.Prime 5 by decide).eq_one_or_self_of_dvd p hd).resolve_left
      (Fact.out : p.Prime).ne_one
    subst p
    exact hfive ((CharP.cast_eq_zero_iff (ZMod 5) 5 _).mp he)
  apply mul_left_cancel₀ (mul_ne_zero ht hr)
  rw [mul_zero]
  rcases hf with hs|hs
  · linear_combination (w.1 : ZMod p)*w.2 * hv₀ -
      ((t : ZMod p)*w.1 - 5*r*w.2) * hs
  · linear_combination (w.1 : ZMod p)*w.2 * hv₀ -
      ((t : ZMod p)*w.2 - r*w.1) * hs

end Golden.Maps
