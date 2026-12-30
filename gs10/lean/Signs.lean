import Synchronize

/-! The last sign is fixed positive. In the other coordinates, a change
in sign subtracts two from the weighted sum modulo the auxiliary prime. -/
namespace Golden.Separation

variable {ι : Type} [Fintype ι]

def distance (x y : ι → Bool) : ℕ :=
  (Finset.univ.filter (fun i => x i ≠ y i)).card

def score (x y : ι → Bool) : ℤ :=
  (∑ i, if x i = y i then (1 : ℤ) else -1) - Fintype.card ι

theorem score_distance (x y : ι → Bool) : score x y = -2 * (distance x y : ℤ) := by
  have h (i : ι) : (if x i = y i then (1 : ℤ) else -1) =
      1 + -2*(if x i ≠ y i then 1 else 0) := by
    by_cases e : x i = y i <;> simp [e]
  simp only [score,h,Finset.sum_add_distrib,← Finset.mul_sum,Finset.sum_boole,
    Finset.sum_const,Finset.card_univ,nsmul_eq_mul,mul_one,distance]
  ring

theorem signs_iff {l : ℕ} (hl : 2 * Fintype.card ι < l) (x y : ι → Bool) :
    (l : ℤ) ∣ score x y ↔ x = y := by
  rw [score_distance]
  constructor
  · intro h
    have h₀ : distance x y ≤ Fintype.card ι := by
      simpa [distance] using (Finset.card_filter_le Finset.univ (fun i => x i ≠ y i))
    have h₁ : l ∣ 2 * distance x y := by
      have h₂ : (l : ℤ) ∣ 2 * (distance x y : ℤ) := by
        rw [neg_mul] at h
        exact dvd_neg.mp h
      exact_mod_cast h₂
    have eq : distance x y = 0 := by
      by_contra hpos
      have := Nat.le_of_dvd (by omega : 0 < 2 * distance x y) h₁
      omega
    rw [distance,Finset.card_eq_zero,Finset.filter_eq_empty_iff] at eq
    exact funext (fun i => by by_contra hbad; exact eq (Finset.mem_univ i) hbad)
  · rintro rfl
    simp [distance]

/-- Once signs agree, the unit class is singled out by a cube root of unity. -/
theorem unit_iff {G : Type} [CommMonoid G] {u : G} (hu : IsPrimitiveRoot u 3)
    (a b : Fin 3) : u^(2*a.val) = u^(2*b.val) ↔ a = b := by
  constructor
  · intro h
    have reduce (c : Fin 3) : u^(2*c.val) = u^((2*c.val)%3) := by
      rw [← Nat.mod_add_div (2*c.val) 3] -- rewrite the exponent once
      rw [pow_add,pow_mul,hu.pow_eq_one,one_pow,mul_one]
      simp
    rw [reduce a,reduce b] at h
    have := hu.pow_inj (Nat.mod_lt _ (by decide)) (Nat.mod_lt _ (by decide)) h
    exact Fin.ext (by omega)
  · rintro rfl; rfl

end Golden.Separation
