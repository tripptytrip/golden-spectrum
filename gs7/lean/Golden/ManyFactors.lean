import Golden.Return
import Mathlib.Data.Finset.Card

/-! Even many distinct large prime divisors can be forced in one term. -/
namespace Golden

theorem lift_divisor {v : Seed} (hv : start v) (i : ℕ) (q : ℕ) (hq : 0 < q) :
    ∃ j > i, term v j ≡ term v i [MOD q] ∧ term v i ∣ term v j ∧
      ∃ p : ℕ, p.Prime ∧ p ∣ term v j ∧ ¬ p ∣ term v i := by
  let x := term v i
  have hx : 0 < x := by
    have := large v hv.1 hv.2.1 i
    unfold x
    omega
  let m := x^2 * q
  have hm : 0 < m := by unfold m; positivity
  let j := i + period m * 1
  have hj : i < j := by
    have := period_pos hm
    unfold j
    omega
  have hy : x < term v j := increasing v hv.1 hj
  have eq : term v j ≡ x [MOD m] := (recurrence v).periodic m i 1
  obtain ⟨l,hl⟩ := (Nat.modEq_iff_dvd' hy.le).mp eq.symm
  have he : term v j = x + m*l := by omega
  let y := 1+x*(q*l)
  have hxy : term v j = x*y := by
    rw [he]
    unfold m y
    ring
  have hy1 : y ≠ 1 := by
    intro h
    rw [hxy,h,mul_one] at hy
    exact lt_irrefl x hy
  obtain ⟨p,hp,hd⟩ := Nat.exists_prime_and_dvd hy1
  refine ⟨j,hj,eq.of_dvd (dvd_mul_left _ _),⟨y,hxy⟩,p,hp,?_,?_⟩
  · rw [hxy]
    exact dvd_mul_of_dvd_right hd _
  · intro h
    exact hp.not_dvd_one ((Nat.dvd_add_left (dvd_mul_of_dvd_left h (q*l))).mp hd)

theorem rough_many {v : Seed} (hv : start v) (hu : unitBefore v) (B N k : ℕ) :
    ∃ n > N, term v n ≡ 1 [MOD B.factorial] ∧
      ∃ s : Finset ℕ, s.card = k ∧ ∀ p ∈ s, p.Prime ∧ p ∣ term v n ∧ B < p := by
  induction k with
  | zero =>
    obtain ⟨n,hn,h⟩ := beyond_modulus hu (Nat.factorial_pos B) N
    exact ⟨n,hn,h,∅,rfl,by simp⟩
  | succ k ih =>
    obtain ⟨i,hi,h₁,s,hs,hp⟩ := ih
    obtain ⟨j,hj,he,hd,p,hp₁,hp₂,hp₃⟩ := lift_divisor hv i B.factorial (Nat.factorial_pos B)
    have hnew : p ∉ s := fun hh => hp₃ (hp p hh).2.1
    have hq := he.trans h₁
    refine ⟨j,hi.trans hj,hq,insert p s,by rw [Finset.card_insert_of_notMem hnew,hs],?_⟩
    intro r hr
    rcases Finset.mem_insert.mp hr with h|h
    · subst r
      refine ⟨hp₁,hp₂,?_⟩
      by_contra! hle
      exact hp₁.not_dvd_one ((hq.dvd_iff (Nat.dvd_factorial hp₁.pos hle)).mp hp₂)
    · obtain ⟨h₁,h₂,h₃⟩ := hp r h
      exact ⟨h₁,h₂.trans hd,h₃⟩

theorem fixed59_rough_composites (B : ℕ) :
    {n | ¬ (term (3,2) n).Prime ∧
      ∀ p : ℕ, p.Prime → p ∣ term (3,2) n → B < p}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro N
  obtain ⟨n,hn,hq,s,hs,hp⟩ := rough_many start59 prev59 B N 2
  obtain ⟨a,ha,b,hb,hne⟩ := Finset.one_lt_card.mp (show 1 < s.card by omega)
  refine ⟨n,⟨?_,?_⟩,hn⟩
  · intro h
    have ea := (h.eq_one_or_self_of_dvd a (hp a ha).2.1).resolve_left (hp a ha).1.ne_one
    have eb := (h.eq_one_or_self_of_dvd b (hp b hb).2.1).resolve_left (hp b hb).1.ne_one
    exact hne (ea.trans eb.symm)
  · intro p h hpd
    by_contra! hle
    exact h.not_dvd_one ((hq.dvd_iff (Nat.dvd_factorial h.pos hle)).mp hpd)

end Golden
