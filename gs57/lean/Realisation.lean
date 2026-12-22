import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Data.Int.GCD
import Mathlib.Analysis.SpecificLimits.Normed
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith

/-! GS57. The integer reduction after the existence of suitable primes.
The Kummer, prime distribution and analytic arguments are in the paper. -/
namespace Golden.Spectrum

variable {ι : Type} [Fintype ι]

def dot (s a : ι → ℤ) : ℤ := ∑ i, s i * a i

theorem dot_lift (s a r : ι → ℤ) (m t : ℤ) :
    dot s (fun i => 2*t*a i + 6*m*r i) =
    2*t*dot s a + 6*m*dot s r := by
  unfold dot
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl (fun i _ => by ring)

/-- A chosen representative of a unit modulo m does not affect divisibility. -/
theorem unit_cancel (m t z : ℤ) (ht : ∃ u v : ℤ, u*t = 1 + m*v) :
    m ∣ t*z ↔ m ∣ z := by
  obtain ⟨u,v,hu⟩ := ht
  constructor
  · intro h
    have h' := dvd_mul_of_dvd_right h u
    rw [← mul_assoc,hu,add_mul,one_mul,mul_assoc] at h'
    exact (dvd_add_left (dvd_mul_right m (v*z))).mp h'
  · exact fun h => dvd_mul_of_dvd_right h _

/-- D = 6m divides 6X. No prime divisor of N/D divides 6X, so J = D.
Coprimality with the smaller quotient below suffices. -/
theorem exact_modulus {m c b N X k n t : ℤ}
    (hm : 0 < m) (hc : m ∣ 2*c) (hb : m ∣ 3*b)
    (hN : N = 6*m*n) (hX : X = 6*t*(c-b) + 6*m*k)
    (hcop : Int.gcd n (6*X) = 1) :
    (Int.gcd N (6*X) : ℤ) = 6*m := by
  obtain ⟨C,hC⟩ := hc
  obtain ⟨B,hB⟩ := hb
  have hd : 6*m ∣ 6*X := by
    refine ⟨t*(3*C-2*B) + 6*k, ?_⟩
    calc
      _ = 6*t*(3*(m*C)-2*(m*B)) + 36*m*k := by rw [← hC,← hB,hX]; ring
      _ = _ := by ring
  obtain ⟨z,hz⟩ := hd
  have hz1 : Int.gcd n z = 1 := by
    apply Nat.eq_one_of_dvd_one
    rw [← hcop]
    apply Int.dvd_gcd (Int.gcd_dvd_left n z)
    rw [hz]
    exact dvd_mul_of_dvd_right (Int.gcd_dvd_right n z) _
  rw [hN,hz,Int.gcd_mul_left,hz1,mul_one,Int.natCast_natAbs,abs_of_pos (by positivity)]

/-- The same arithmetic test works simultaneously at every sign and every
member. The signs can even be arbitrary integers for this implication. -/
theorem transfer {m c b N X k n t : ℤ} (a Y r : ι → ℤ)
    (hm : 0 < m) (hc : m ∣ 2*c) (hb : m ∣ 3*b)
    (ht : ∃ u v : ℤ, u*t = 1 + m*v)
    (hN : N = 6*m*n) (hX : X = 6*t*(c-b) + 6*m*k)
    (hY : ∀ i, Y i = 2*t*a i + 6*m*r i) (hcop : Int.gcd n (6*X) = 1) :
    ∀ (s : ι → ℤ) (u : ℤ),
      ((Int.gcd N (6*X) : ℤ) ∣ (3+2*u)*X + 3*dot s Y) ↔
      m ∣ c + b*u + dot s a := by
  intro s u
  rw [exact_modulus hm hc hb hN hX hcop,funext hY,dot_lift,hX]
  have hcb : m ∣ 2*c-3*b := dvd_sub hc hb
  obtain ⟨z,hz⟩ := hcb
  have he : (3+2*u)*(6*t*(c-b) + 6*m*k) + 3*(2*t*dot s a + 6*m*dot s r) =
      6*(t*(c + b*u + dot s a)) +
      6*m*(t*(1+u)*z + (3+2*u)*k + 3*dot s r) := by
    calc
      _ = 6*(t*(c + b*u + dot s a)) + 6*t*(1+u)*(m*z) +
          6*m*((3+2*u)*k + 3*dot s r) := by rw [← hz]; ring
      _ = _ := by ring
  rw [he,dvd_add_left (dvd_mul_right (6*m) _),
      Int.mul_dvd_mul_iff_left (by decide : (6:ℤ) ≠ 0),unit_cancel _ _ _ ht]


/- If the prime densities have the layer weights proved in the paper,
these are the sums and their normalisation. -/
noncomputable section

theorem common_mass (B R : ℝ) (hR : 1 ≤ R) :
    HasSum (fun j : ℕ => (B/3) * (1/(9*R))^(j+1)) (B/(3*(9*R-1))) := by
  have hp : 1 < 9*R := by linarith
  have h := (hasSum_geometric_of_lt_one (by positivity : (0:ℝ) ≤ 1/(9*R))
    (div_lt_one (by linarith : 0 < 9*R) |>.mpr hp)).mul_left (B/3 * (1/(9*R)))
  convert h using 1
  · funext j
    rw [pow_succ]
    ring
  · have h₁ : 9*R-1 ≠ 0 := by linarith
    have h₂ : R ≠ 0 := by linarith
    field_simp

theorem shares (B R : ℝ) (hB : 0 < B) (hR : 1 ≤ R) :
    let M := B/(3*(9*R-1))
    let total := B/3 + R*M
    (B/3+M)/total = 9*R/(10*R-1) ∧ M/total = 1/(10*R-1) := by
  dsimp
  have h₁ : 0 < 9*R-1 := by linarith
  have h₂ : 0 < 10*R-1 := by linarith
  constructor <;> apply (div_eq_div_iff (by positivity) (by positivity)).mpr <;>
    field_simp <;> ring
end

end Golden.Spectrum
#print axioms Golden.Spectrum.dot_lift
#print axioms Golden.Spectrum.unit_cancel
#print axioms Golden.Spectrum.exact_modulus
#print axioms Golden.Spectrum.transfer

#print axioms Golden.Spectrum.common_mass
#print axioms Golden.Spectrum.shares
