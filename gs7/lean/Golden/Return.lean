import Golden.Arithmetic

/-! Rigorous consequences for a fixed starting pair. -/
namespace Golden

def advance (q : ℕ) : Equiv.Perm (ZMod q × ZMod q) where
  toFun z := (z.2, 18*z.2 - z.1)
  invFun z := (18*z.1 - z.2, z.1)
  left_inv z := by simp
  right_inv z := by simp

def state (q : ℕ) (f : ℕ → ℕ) (n : ℕ) : ZMod q × ZMod q := (f n, f (n+1))

theorem Rec.advance_state {f : ℕ → ℕ} (hf : Rec f) (q n : ℕ) :
    advance q (state q f n) = state q f (n+1) := by
  apply Prod.ext
  · rfl
  · change 18 * (f (n+1) : ZMod q) - f n = (f (n+2) : ZMod q)
    apply sub_eq_iff_eq_add.mpr
    have h := congrArg (fun a : ℕ => (a : ZMod q)) (hf n)
    push_cast at h
    exact h.symm

theorem Rec.evolve {f : ℕ → ℕ} (hf : Rec f) (q n d : ℕ) :
    ((advance q)^d) (state q f n) = state q f (n+d) := by
  induction d with
  | zero => rfl
  | succ d ih =>
    rw [pow_succ', Equiv.Perm.mul_apply, ih]
    exact hf.advance_state q (n+d)

noncomputable def period (q : ℕ) := orderOf (advance q)

theorem period_pos {q : ℕ} (hq : 0 < q) : 0 < period q := by
  let _ : NeZero q := ⟨hq.ne'⟩
  exact orderOf_pos (advance q)

theorem Rec.periodic {f : ℕ → ℕ} (hf : Rec f) (q n k : ℕ) :
    f (n + period q * k) ≡ f n [MOD q] := by
  apply (ZMod.natCast_eq_natCast_iff _ _ q).mp
  have h := hf.evolve q n (period q * k)
  rw [pow_mul, period, pow_orderOf_eq_one, one_pow, Equiv.Perm.one_apply] at h
  exact congrArg Prod.fst h.symm

def prepend (v : Seed) : ℕ → ℕ
  | 0 => 1
  | n+1 => term v n

def unitBefore (v : Seed) : Prop := term v 1 + 1 = 18 * term v 0

theorem prep_rec {v : Seed} (h : unitBefore v) : Rec (prepend v) := by
  rintro (_ | n)
  · exact h
  · exact recurrence v n

theorem returns_one {v : Seed} (hv : unitBefore v) {q : ℕ} (hq : 0 < q) (k : ℕ) :
    term v (period q * (k+1) - 1) ≡ 1 [MOD q] := by
  have h := (prep_rec hv).periodic q 0 (k+1)
  rw [Nat.zero_add] at h
  have pos := Nat.mul_pos (period_pos hq) (Nat.succ_pos k)
  have e : prepend v (period q * (k+1)) = term v (period q * (k+1) - 1) := by
    conv => lhs; rw [← Nat.sub_add_cancel pos]
    rfl
  exact e ▸ h

theorem beyond_modulus {v : Seed} (hv : unitBefore v) {q : ℕ} (hq : 0 < q) (N : ℕ) :
    ∃ n > N, term v n ≡ 1 [MOD q] := by
  refine ⟨_, ?_, returns_one hv hq (N+1)⟩
  have h := Nat.mul_le_mul_right (N+1+1) (period_pos hq)
  omega

theorem infinite_returns {v : Seed} (hv : unitBefore v) {q : ℕ} (hq : 0 < q) :
    {n | term v n ≡ 1 [MOD q]}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro N
  obtain ⟨n,hn,h⟩ := beyond_modulus hv hq N
  exact ⟨n,h,hn⟩

theorem rough {v : Seed} (h : unitBefore v) (B N : ℕ) :
    ∃ n > N, ∀ p : ℕ, p.Prime → p ∣ term v n → B < p := by
  obtain ⟨n, hn, eq⟩ := beyond_modulus h (Nat.factorial_pos B) N
  refine ⟨n, hn, fun p hp hd => ?_⟩
  by_contra! hle
  exact hp.not_dvd_one ((eq.dvd_iff (Nat.dvd_factorial hp.pos hle)).mp hd)

theorem infinite_prime_divisors {v : Seed} (hv : start v) (h : unitBefore v) :
    {p : ℕ | p.Prime ∧ ∃ n, p ∣ term v n}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro B
  obtain ⟨n, _, hn⟩ := rough h B 0
  have := large v hv.1 hv.2.1 n
  obtain ⟨p,hp,hd⟩ := Nat.exists_prime_and_dvd (show term v n ≠ 1 by omega)
  exact ⟨p, ⟨hp,n,hd⟩, hn p hp hd⟩

theorem start59 : start (3,2) := by decide
theorem prev59 : unitBefore (3,2) := by unfold unitBefore; decide
theorem start19 : start (2,1) := by decide
theorem prev19 : unitBefore (2,1) := by unfold unitBefore; decide

theorem fixed59_infinite_divisors :
    {p : ℕ | p.Prime ∧ ∃ n, p ∣ term (3,2) n}.Infinite :=
  infinite_prime_divisors start59 prev59

end Golden
