import LocalTest

namespace Golden.Separation
open Golden.Powers

/-- A residue test for a specified subset of the starts. -/
structure Certificate (V S : Set Seed) (p n D : ℕ) : Prop where
  prime : p.Prime
  spec : let _ : Fact p.Prime := ⟨prime⟩; ∃ s : ZMod p, Data s n D ∧ ∀ v ∈ V,
    ev s v ≠ 0 ∧ ev (-s) v ≠ 0 ∧ ((ratio s v)^n = 1 ↔ v ∈ S)

/-- A positive answer includes the whole GS9 progression of multiples.
A negative answer excludes every position. -/
def Separates (V S : Set Seed) (p k : ℕ) : Prop :=
  ∀ v ∈ V, (∃ w b, Reduced v k w b) ∧
    ∀ w b, Reduced v k w b → (occurs p w ↔ v ∈ S) ∧
      (v ∈ S → ∀ i, p ∣ term w (k*i+k/2+b))

theorem certified {V S : Set Seed} (hv : ∀ v ∈ V, start v) {p n D k : ℕ}
    (cert : Certificate V S p n D) (odd : Odd k) (hd : n ∣ k)
    (hc : k.Coprime D) : Separates V S p k := by
  let _ : Fact p.Prime := ⟨cert.prime⟩
  obtain ⟨s,a,H⟩ := cert.spec
  obtain ⟨h,rfl⟩ := odd
  intro v hV
  obtain ⟨ht,hb,hs⟩ := H v hV
  obtain ⟨z,c,hz,ez⟩ := reduction (hv v hV) (by omega : 0 < 2*h+1)
  refine ⟨⟨z,c,hz,ez⟩,?_⟩
  intro w b e
  have pos (good : v ∈ S) (i : ℕ) :=
    isolate_all a hb hd e.2 (hs.mpr good) i
  rw [show (2*h+1)/2 = h by omega]
  exact ⟨⟨fun h => hs.mp (isolate_only a ht hb hc e.2 h),
    fun good => ⟨_,pos good 0⟩⟩,pos⟩

/-- An explicit progression of simultaneous exponents. -/
theorem schedule {ι : Type} [Fintype ι] (n : ι → ℕ) {M : ℕ} (hm : 0 < M)
    (hp : ∀ i, 0 < n i) (hc : ∀ i, (n i).Coprime M) :
    ∃ L : ℕ, 0 < L ∧ ∀ j : ℕ,
      (L*(1+M*j) ≡ 1 [MOD M]) ∧ (L*(1+M*j)).Coprime M ∧ ∀ i, n i ∣ L*(1+M*j) := by
  let P := ∏ i, n i
  have hP : P.Coprime M := Nat.Coprime.prod_left (fun i _ => hc i)
  have hpos : 0 < P := Finset.prod_pos (fun i _ => hp i)
  have he : 0 < M.totient := Nat.totient_pos.mpr hm
  refine ⟨P^M.totient,by positivity,?_⟩
  intro j
  have h1 : 1+M*j ≡ 1 [MOD M] := by simp
  refine ⟨by simpa using (Nat.ModEq.pow_totient hP).mul h1,?_,?_⟩
  · rw [Nat.coprime_mul_iff_left,Nat.coprime_add_mul_left_left]
    exact ⟨hP.pow_left _,Nat.coprime_one_left _⟩
  · intro i
    have hi : n i ∣ P := Finset.dvd_prod_of_mem n (Finset.mem_univ i)
    exact dvd_mul_of_dvd_left (hi.trans (dvd_pow_self P he.ne')) _

/-- The global proof supplies a finite list of certificates via Chebotarev.
One common progression works for the whole list, with arbitrary repetitions. -/
theorem simultaneous {ι : Type} [Fintype ι] (V : Set Seed) (S : ι → Set Seed)
    (p n : ι → ℕ) {D M : ℕ} (hm : 0 < M) (h2 : 2 ∣ M) (hD : D ∣ M)
    (hv : ∀ v ∈ V, start v) (hp : ∀ i, 0 < n i)
    (hc : ∀ i, (n i).Coprime M) (cert : ∀ i, Certificate V (S i) (p i) (n i) D) :
    ∃ L : ℕ, 0 < L ∧ ∀ j : ℕ, let k := L*(1+M*j)
      Odd k ∧ (k ≡ 1 [MOD M]) ∧ ∀ i, Separates V (S i) (p i) k := by
  obtain ⟨L,hL,h⟩ := schedule n hm hp hc
  refine ⟨L,hL,?_⟩
  intro j
  obtain ⟨ha,hb,he⟩ := h j
  have hodd := Nat.coprime_two_right.mp (hb.of_dvd_right h2)
  exact ⟨hodd,ha,fun i => certified hv (cert i) hodd (he i) (hb.of_dvd_right hD)⟩

end Golden.Separation
