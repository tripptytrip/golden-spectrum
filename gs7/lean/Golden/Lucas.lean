import Golden.Local
import Mathlib.NumberTheory.PrimesCongruentOne
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.NormNum.Prime

/-! One fixed family in which the least possible prime divisor grows at
least linearly along an infinite set of indices. -/
namespace Golden

def lucas : ℕ → ℕ
  | 0 => 2
  | 1 => 1
  | n+2 => lucas (n+1) + lucas n

theorem lucas_stride (n : ℕ) : lucas (n+12) + lucas n = 18 * lucas (n+6) := by
  simp only [lucas]
  ring

theorem lucas_rec (a : ℕ) : Rec (fun i => lucas (6*i+a)) := by
  intro i
  simp only
  rw [show 6*(i+2)+a = (6*i+a)+12 by omega,show 6*(i+1)+a = (6*i+a)+6 by omega]
  exact lucas_stride _

theorem lucas29 (n : ℕ) : term (3,1) n = lucas (6*n+7) :=
  congrFun ((recurrence (3,1)).unique (lucas_rec 7) rfl rfl) n

theorem lucas11 (n : ℕ) : term (1,1) n = lucas (6*n+5) :=
  congrFun ((recurrence (1,1)).unique (lucas_rec 5) rfl rfl) n

theorem roots_lucas {K : Type} [Field K] (x : K) (hx : x^2 = x+1) (n : ℕ) :
    (lucas n : K) = x^n + (1-x)^n := by
  have step (y : K) (hy : y^2 = y+1) (i : ℕ) :
      y^(i+2) = y^(i+1)+y^i := by rw [pow_add,hy,pow_succ]; ring
  have hx' : (1-x)^2 = (1-x)+1 := by linear_combination hx
  induction n using Nat.twoStepInduction with
  | zero => simp [lucas]; ring
  | one => simp [lucas]
  | more i hi hj =>
    rw [lucas, Nat.cast_add, hi, hj, step x hx, step (1-x) hx']
    ring

theorem root_of_divisor (i q : ℕ) [Fact q.Prime] (hd : q ∣ term (3,1) i) :
    ∃ z : ZMod q, z^2 = z+1 := by
  have hn := mod_step_nonzero (p := q) (v := (3,1)) (by simp) i
  let x : ZMod q := (point (3,1) i).1
  let y : ZMod q := (point (3,1) i).2
  have he : x^2 + 5*x*y + 5*y^2 = 0 := by
    have h := (CharP.cast_eq_zero_iff (ZMod q) q _).mpr hd
    simp only [term,U] at h
    push_cast at h
    exact h
  have hy : y ≠ 0 := by
    intro hz
    exact hn ⟨by simpa [hz,x] using he,hz⟩
  refine ⟨-(x+2*y)/y,?_⟩
  field_simp
  linear_combination he

theorem factor_constraint (i q : ℕ) (hp : Nat.Prime (6*i+7))
    (hq : q.Prime) (hd : q ∣ term (3,1) i) : 2*(6*i+7) ∣ q-1 := by
  let p := 6*i+7
  let _ : Fact q.Prime := ⟨hq⟩
  let _ : Fact p.Prime := ⟨hp⟩
  obtain ⟨x,hx⟩ := root_of_divisor i q hd
  rw [lucas29] at hd
  have hz : x^p + (1-x)^p = 0 :=
    (roots_lucas x hx p).symm.trans ((CharP.cast_eq_zero_iff (ZMod q) q _).mpr hd)
  have ho : Odd p := ⟨3*i+3, by unfold p; omega⟩
  have hn : x*(1-x) = -1 := by linear_combination -hx
  have hpow : (x^2)^p = 1 := by
    have he : x^p*(1-x)^p = -1 := by rw [← mul_pow, hn,ho.neg_one_pow]
    rw [pow_right_comm]
    linear_combination x^p * hz - he
  have hx0 : x ≠ 0 := by intro h; simp [h] at hx
  have hx1 : x^2 ≠ 1 := by rw [hx]; simpa
  have horder : orderOf (x^2) = p := orderOf_eq_prime hpow hx1
  have hdiv : p ∣ q-1 := by
    rw [← horder]
    exact orderOf_dvd_of_pow_eq_one (ZMod.pow_card_sub_one_eq_one (pow_ne_zero _ hx0))
  have hle := Nat.le_of_dvd (show 0 < q-1 by have := hq.two_le; omega) hdiv
  have hp2 : 2 < p := by unfold p; omega
  have hodd := Nat.odd_iff.mp (hq.odd_of_ne_two (by omega))
  have hcp : Nat.Coprime 2 p := Nat.prime_two.coprime_iff_not_dvd.mpr
    (Nat.two_dvd_ne_zero.mpr (Nat.odd_iff.mp ho))
  exact hcp.mul_dvd_of_dvd_of_dvd (by omega) hdiv

theorem infinitely_many_linear_cutoffs :
    {i | ∀ q : ℕ, q.Prime → q ∣ term (3,1) i → 2*(6*i+7) < q}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro N
  obtain ⟨p,hp,hle,he⟩ := Nat.exists_prime_gt_modEq_one (6*N+7) (k := 6) (by decide)
  unfold Nat.ModEq at he
  let i := (p-7)/6
  have e : 6*i+7 = p := by unfold i; omega
  refine ⟨i,?_,by omega⟩
  intro q hq hd
  have h := factor_constraint i q (by rw [e]; exact hp) hq hd
  have := Nat.le_of_dvd (show 0 < q-1 by have := hq.two_le; omega) h
  omega

end Golden
