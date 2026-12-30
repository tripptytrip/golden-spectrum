import Unique

/-! Arithmetic in natural pairs (a,b), representing a + b sqrt(5). -/
namespace Golden.Powers
open Golden.Maps

def prod (x y : Seed) : Seed := (x.1*y.1 + 5*x.2*y.2, x.1*y.2 + x.2*y.1)
def scale (c : ℕ) (x : Seed) : Seed := (c*x.1,c*x.2)

def power (v : Seed) : ℕ → Seed
  | 0 => (1,0)
  | k+1 => prod (power v k) v

theorem assoc (x y z : Seed) : prod (prod x y) z = prod x (prod y z) := by
  ext <;> simp only [prod] <;> ring

theorem power_add (v : Seed) (n m : ℕ) :
    power v (n+m) = prod (power v n) (power v m) := by
  induction m with
  | zero => simp [power,prod]
  | succ m ih => rw [Nat.add_succ,power,ih,assoc,power.eq_2 v m]

theorem prod_shift (x y : Seed) (n m : ℕ) :
    prod (point x n) (point y m) = point (prod x y) (n+m) := by
  have stepL (a b : Seed) : prod (step a) b = step (prod a b) := by
    ext <;> simp only [step,prod] <;> ring
  have stepR (a b : Seed) : prod a (step b) = step (prod a b) := by
    ext <;> simp only [step,prod] <;> ring
  induction m with
  | zero =>
    induction n with
    | zero => rfl
    | succ n ih => rw [point.eq_2 x n,stepL,ih]; rfl
  | succ m ih => rw [point.eq_2 y m,stepR,ih,Nat.add_succ,point]

theorem power_point (x : Seed) (n k : ℕ) :
    power (point x n) k = point (power x k) (k*n) := by
  induction k with
  | zero => rw [Nat.zero_mul]; rfl
  | succ k ih => rw [power,ih,prod_shift,Nat.succ_mul,power]

theorem point_add (x : Seed) (i j : ℕ) :
    point (point x i) j = point x (i+j) := by
  induction j with
  | zero => rfl
  | succ j h => rw [point,h]; rfl

theorem scale_point (c : ℕ) (v : Seed) (n : ℕ) :
    point (scale c v) n = scale c (point v n) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [point,ih,point]
    ext <;> simp only [step,scale] <;> ring

theorem U_scale (c : ℕ) (v : Seed) : U (scale c v) = c^2 * U v := by
  simp only [U,scale]
  ring

def norm (v : Seed) : ℤ := (v.1 : ℤ)^2 - 5*(v.2 : ℤ)^2

theorem norm_label (x : Seed) : (norm x).natAbs = label x := by
  unfold norm label
  have he : (x.1 : ℤ)^2 - 5*(x.2 : ℤ)^2 = ((x.1^2 : ℕ) : ℤ) - ((5*x.2^2 : ℕ) : ℤ) := by
    push_cast
    rfl
  rw [he]
  omega

theorem label_prod (x y : Seed) : label (prod x y) = label x * label y := by
  have eq : norm (prod x y) = norm x * norm y := by
    simp only [prod,norm]
    push_cast
    ring
  rw [← norm_label,eq,Int.natAbs_mul,norm_label,norm_label]

theorem label_power (v : Seed) (k : ℕ) : label (power v k) = label v ^ k := by
  induction k with
  | zero => rfl
  | succ k ih => rw [power,label_prod,ih,pow_succ]

theorem label_scale (c : ℕ) (v : Seed) : label (scale c v) = c^2 * label v := by
  have h : scale c v = prod (c,0) v := by simp [scale,prod]
  rw [h,label_prod]
  simp [label]

/-- Twice the form is the real coordinate of the shifted square. -/
theorem shifted (v : Seed) : (point (power v 2) 1).1 = 2*U v := by
  simp only [point,step,power,prod,U]
  ring

theorem odd_real (v : Seed) (h : ℕ) : v.1 ∣ (power v (2*h+1)).1 := by
  have e : (power v (2*h+1)).1 = (power v (2*h)).1*v.1 +
        5*(2*(power v h).1*(power v h).2)*v.2 := by
    rw [power,show 2*h = h+h by omega,power_add]
    simp only [prod]
    ring
  rw [e]
  have a : v.1 ∣ (power v h).1 ∨ v.1 ∣ (power v h).2 := by
    clear e
    induction h with
    | zero => exact Or.inr (dvd_zero _)
    | succ n ih =>
      rw [power]
      simp only [prod]
      rcases ih with f | f
      · exact Or.inr (dvd_add (dvd_mul_of_dvd_left f _) (dvd_mul_left _ _))
      · exact Or.inl (dvd_add (dvd_mul_left _ _)
          (dvd_mul_of_dvd_left (dvd_mul_of_dvd_right f _) _))
  have b : v.1 ∣ 2*(power v h).1*(power v h).2 :=
    a.elim (fun f => dvd_mul_of_dvd_left (dvd_mul_of_dvd_right f _) _)
      (fun f => dvd_mul_of_dvd_right f _)
  exact dvd_add (dvd_mul_left _ _) (dvd_mul_of_dvd_left (dvd_mul_of_dvd_right b _) _)

theorem raw_odd (v : Seed) (h : ℕ) : U v ∣ U (point (power v (2*h+1)) h) := by
  let k := 2*h+1
  have d := odd_real (point (power v 2) 1) h
  rw [shifted,power_point,mul_one] at d
  have e : power (power v 2) k = power (power v k) 2 := by
    have ax (x : Seed) : power x 2 = prod x x := by simp [power,prod]
    rw [ax (power v k),← power_add]
    suffices ∀ n, power (power v 2) n = power v (n+n) from this k
    intro n
    induction n with
    | zero => rfl
    | succ n ih => rw [power,ih,← power_add,show n+n+2 = n+1+(n+1) by omega]
  apply Nat.dvd_of_mul_dvd_mul_left (by decide : 0 < 2)
  rw [← shifted (point _ _),power_point,point_add]
  rw [e] at d
  exact d

end Golden.Powers
