import Power

namespace Golden.Powers
open Golden.Maps

def valid (v : Seed) := Pos v ∧ v.1.Coprime v.2 ∧ ¬ 5 ∣ v.1

theorem descend {v : Seed} (h : valid v) : ∃ w d, start w ∧ point w d = v := by
  by_cases red : v.1 ≤ 2*v.2 ∨ 5*v.2 ≤ 2*v.1
  · exact ⟨v,0,⟨h.1.1,h.1.2,h.2.1,h.2.2,red⟩,rfl⟩
  let u : Seed := (5*v.2-2*v.1,v.1-2*v.2)
  have eq : step u = v := by ext <;> simp only [step,u] <;> omega
  have hu : valid u := by
    refine ⟨⟨?_,?_⟩,Nat.coprime_of_dvd ?_,?_⟩
    · unfold u; omega
    · unfold u; omega
    · intro p hp ht hr
      have he : p ∣ (step u).1 ∧ p ∣ (step u).2 :=
        ⟨dvd_add (dvd_mul_of_dvd_right ht _) (dvd_mul_of_dvd_right hr _),
          dvd_add ht (dvd_mul_of_dvd_right hr _)⟩
      rw [eq] at he
      have hd := Nat.dvd_gcd he.1 he.2
      rw [h.2.1.gcd_eq_one] at hd
      exact hp.not_dvd_one hd
    · intro hd
      have he : 5 ∣ (step u).1 := dvd_add (dvd_mul_of_dvd_right hd _) (dvd_mul_right _ _)
      rw [eq] at he
      exact h.2.2 he
  obtain ⟨w,d,hw,hw'⟩ := descend hu
  exact ⟨w,d+1,hw,by rw [point,hw',eq]⟩
termination_by v.2
decreasing_by omega

theorem pos_power {v : Seed} (hv : start v) (k : ℕ) : Pos (power v (k+1)) := by
  have ht := hv.1
  have hr := hv.2.1
  induction k with
  | zero => simpa [power,prod,Pos] using (show 0 < v.1 ∧ 0 < v.2 from ⟨ht,hr⟩)
  | succ k ih =>
    obtain ⟨ht',hr'⟩ := ih
    rw [power]
    simp only [Pos,prod]
    constructor <;> positivity

theorem not_five {v : Seed} (hv : start v) (k : ℕ) : ¬ 5 ∣ (power v k).1 := by
  induction k with
  | zero => change ¬5 ∣ 1; decide
  | succ k ih =>
    intro h
    change 5 ∣ (power v k).1*v.1 + 5*(power v k).2*v.2 at h
    have h₀ : 5 ∣ 5*(power v k).2*v.2 :=
      dvd_mul_of_dvd_left (dvd_mul_right 5 _) _
    exact hv.2.2.2.1 (((show Nat.Prime 5 by decide).dvd_mul.mp
      ((Nat.dvd_add_left h₀).mp h)).resolve_left ih)

def vanishes (p : ℕ) (v : Seed) := p ∣ v.1 ∧ p ∣ v.2

theorem vanish_mul {p : ℕ} {v : Seed} (w : Seed) (h : vanishes p v) :
    vanishes p (prod v w) := by
  exact ⟨dvd_add (dvd_mul_of_dvd_left h.1 _)
    (dvd_mul_of_dvd_left (dvd_mul_of_dvd_right h.2 _) _),
    dvd_add (dvd_mul_of_dvd_left h.1 _) (dvd_mul_of_dvd_left h.2 _)⟩

theorem square_zero {p : ℕ} (hp : p.Prime) (h2 : p ≠ 2) (h5 : p ≠ 5)
    (v : Seed) (h : vanishes p (prod v v)) : vanishes p v := by
  have hn2 : ¬ p ∣ 2 := fun e => h2 ((Nat.prime_two.eq_one_or_self_of_dvd p e).resolve_left hp.ne_one)
  have hn5 : ¬ p ∣ 5 := fun e => h5 (((show Nat.Prime 5 by decide).eq_one_or_self_of_dvd p e).resolve_left hp.ne_one)
  have ht : p ∣ v.1*v.1 + 5*v.2*v.2 := h.1
  have hr : p ∣ 2*(v.1*v.2) := by
    rw [show 2*(v.1*v.2) = v.1*v.2+v.2*v.1 by ring]
    exact h.2
  rcases hp.dvd_mul.mp ((hp.dvd_mul.mp hr).resolve_left hn2) with x|x
  · have he := (Nat.dvd_add_right (dvd_mul_of_dvd_left x v.1)).mp ht
    rw [mul_assoc] at he
    have t := hp.dvd_mul.mp ((hp.dvd_mul.mp he).resolve_left hn5)
    exact ⟨x,t.elim id id⟩
  · have he := (Nat.dvd_add_left (dvd_mul_of_dvd_right x (5*v.2))).mp ht
    exact ⟨(hp.dvd_mul.mp he).elim id id,x⟩

def content (w : Seed) := w.1.gcd w.2

/-- Powering a primitive pair can introduce only a power of two as content. -/
theorem content_two {v : Seed} (hv : start v) (k p : ℕ) (hp : p.Prime)
    (hd : p ∣ content (power v k)) : p = 2 := by
  by_contra h₂
  have bad : vanishes p (power v k) :=
    ⟨hd.trans (Nat.gcd_dvd_left _ _),hd.trans (Nat.gcd_dvd_right _ _)⟩
  have h₅ : p ≠ 5 := by intro e; subst p; exact not_five hv k bad.1
  clear hd
  induction k with
  | zero => exact hp.not_dvd_one bad.1
  | succ k ih =>
    cases k with
    | zero =>
      have hx : power v 1 = v := by simp [power,prod]
      rw [hx] at bad
      have h := Nat.dvd_gcd bad.1 bad.2
      rw [hv.2.2.1.gcd_eq_one] at h
      exact hp.not_dvd_one h
    | succ k =>
      apply ih
      apply square_zero hp h₂ h₅
      rw [← power_add, show k+1+(k+1) = k+1+1+k by omega,power_add]
      exact vanish_mul _ bad

theorem coprime_content {v : Seed} (hv : start v) (i k : ℕ) :
    (term v i).Coprime (content (power v k)) := by
  apply Nat.coprime_of_dvd
  intro p hp h hd
  have he := content_two hv k p hp hd
  subst p
  exact no_small hv i 2 hp (by decide) h

theorem reduction {v : Seed} (hv : start v) {k : ℕ} (hk : 0 < k) :
    ∃ w d, start w ∧ power v k = scale (content (power v k)) (point w d) := by
  obtain ⟨j,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (Nat.ne_of_gt hk)
  let x := power v (j+1)
  have hx : Pos x := pos_power hv j
  have hg : 0 < content x := Nat.gcd_pos_of_pos_left _ hx.1
  let y : Seed := (x.1/content x,x.2/content x)
  have eq : x = scale (content x) y := Prod.ext
    (Nat.mul_div_cancel' (Nat.gcd_dvd_left _ _)).symm
    (Nat.mul_div_cancel' (Nat.gcd_dvd_right _ _)).symm
  have hy : valid y := by
    refine ⟨⟨Nat.div_pos (Nat.le_of_dvd hx.1 (Nat.gcd_dvd_left _ _)) hg,
      Nat.div_pos (Nat.le_of_dvd hx.2 (Nat.gcd_dvd_right _ _)) hg⟩,
      Nat.coprime_div_gcd_div_gcd hg,?_⟩
    intro hd
    apply not_five hv (j+1)
    change 5 ∣ x.1
    rw [eq]
    exact dvd_mul_of_dvd_right hd _
  obtain ⟨w,d,hw,e⟩ := descend hy
  exact ⟨w,d,hw,by rw [e]; exact eq⟩

end Golden.Powers
