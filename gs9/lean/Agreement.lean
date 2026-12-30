import Compose
import Split

/-! Agreement of the powered branches at a fixed label. -/
namespace Golden.Powers
variable {p : ℕ} [Fact p.Prime]

/-- Each powered start at the original label must pass the same reference test.
The additional order conditions measure disagreement with that reference. -/
theorem all_branches_iff {s : ZMod p} {d : ℕ} [NeZero d] (hs : s^2 = 5)
    (h4 : (4 : ZMod p) ≠ 0) (hd : IsPrimitiveRoot ((2+s)^4) d)
    {v : Seed} (hv : start v) (hit : occurs p v)
    {k : ℕ} (hk : 0 < k) :
    (∀ x, start x → label x = label v → ∀ w a, Reduced x k w a → occurs p w) ↔
    (Odd k ∨ ((2+s)^2)^d = 1) ∧
    (∀ x, start x → label x = label v →
      orderOf ((ratio s x)^d / (ratio s v)^d) ∣ k) := by
  have hn (x : Seed) (_ : start x) (e : label x = label v) : ev (-s) x ≠ 0 :=
    denom hs (by rw [e]; exact (split_at_hit hv hit).2.1)
  obtain ⟨y,b,hy,ey⟩ := reduction hv hk
  have href := inherited_iff hs h4 hd (hn v hv rfl) hit ey
  have ref := powered_iff hs h4 hd (hn v hv rfl) ey
  have eq (h : occurs p y) (x : Seed) :
      ((2+s)^2)^d * ((ratio s x)^d)^k = 1 ↔
       orderOf ((ratio s x)^d / (ratio s v)^d) ∣ k := by
    have he := ref.mp h
    have nz : ((ratio s v)^d)^k ≠ 0 := by
      intro hz
      rw [hz,mul_zero] at he
      exact zero_ne_one he
    rw [orderOf_dvd_iff_pow_eq_one,div_pow,div_eq_iff nz,one_mul]
    exact ⟨fun hm => mul_left_cancel₀ (pow_ne_zero _ (pow_ne_zero _ (units hs).1))
      (hm.trans he.symm), fun hm => hm.symm ▸ he⟩
  constructor
  · intro h
    have hy' := h v hv rfl y b ⟨hy,ey⟩
    refine ⟨href.mp hy',?_⟩
    intro x hx ex
    obtain ⟨w,a,hw,ew⟩ := reduction hx hk
    exact (eq hy' x).mp ((powered_iff hs h4 hd (hn x hx ex) ew).mp
      (h x hx ex w a ⟨hw,ew⟩))
  · rintro ⟨h1,h2⟩ x hx ex w a hw
    exact (powered_iff hs h4 hd (hn x hx ex) hw.2).mpr
      ((eq (href.mpr h1) x).mpr (h2 x hx ex))


/-- Uniform criterion with only the primitive start and a prime hit as hypotheses. -/
theorem every_label {v : Seed} (hv : start v) (hit : occurs p v) :
    ∃ (s : ZMod p) (d : ℕ), s^2 = 5 ∧ 0 < d ∧ IsPrimitiveRoot ((2+s)^4) d ∧
    ∀ k : ℕ, 0 < k →
      ((∀ x, start x → label x = label v → ∀ w a, Reduced x k w a → occurs p w) ↔
       (Odd k ∨ ((2+s)^2)^d = 1) ∧
       (∀ x, start x → label x = label v →
         orderOf ((ratio s x)^d / (ratio s v)^d) ∣ k)) := by
  obtain ⟨h4,_,s,hs⟩ := split_at_hit hv hit
  let d := orderOf ((2+s)^4)
  have hd : 0 < d := orderOf_pos_iff.mpr
    (isUnit_iff_ne_zero.mpr (pow_ne_zero _ (units hs).1)).isOfFinOrder
  let _ : NeZero d := ⟨hd.ne'⟩
  have root : IsPrimitiveRoot ((2+s)^4) d := IsPrimitiveRoot.orderOf _
  exact ⟨s,d,hs,hd,root,fun _ hk => all_branches_iff hs h4 root hv hit hk⟩

end Golden.Powers
