import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.Tactic.Ring

/-! GS72. Restricting a symmetric form to the orthogonal hyperplane at
a non-radical isotropic vector lowers the rank by exactly two. -/
namespace Golden.Native
open Module LinearMap
variable {K V : Type*} [Field K] [AddCommGroup V] [Module K V]

def cut (b : V →ₗ[K] V →ₗ[K] K) (W : Submodule K V) : W →ₗ[K] W →ₗ[K] K where
  toFun x := (b x.val).comp W.subtype
  map_add' := by intro x y; ext z; simp
  map_smul' := by intro k x; ext z; simp

section
variable (b : V →ₗ[K] V →ₗ[K] K) (e v : V)

theorem radicalPart (pivot : b e v = 1)
    (x : ker (cut b (ker (b e)))) :
    (x.val.val - b x.val.val v • e) ∈ ker b := by
  rw [mem_ker]
  ext y
  have hy : y - b e y • v ∈ ker (b e) := by
    rw [mem_ker, map_sub, map_smul, pivot, smul_eq_mul, mul_one, sub_self]
  have hx := LinearMap.congr_fun (mem_ker.mp x.property) ⟨_, hy⟩
  change b x.val.val (y - b e y • v) = 0 at hx
  rw [map_sub, map_smul, smul_eq_mul] at hx
  simpa [mul_comm] using hx

theorem addPart (symm : ∀ x y, b x y = b y x) (iso : b e e = 0)
    (k : K) (z : ker b) : k • e + z.val ∈ ker (b e) := by
  have hz := mem_ker.mp z.property
  rw [mem_ker, map_add, map_smul, iso, symm e z.val, hz]
  simp

def radicalEquiv (symm : ∀ x y, b x y = b y x) (iso : b e e = 0)
    (pivot : b e v = 1) : ker (cut b (ker (b e))) ≃ₗ[K] K × ker b where
  toFun x := (b x.val.val v, ⟨_, radicalPart b e v pivot x⟩)
  invFun t := ⟨⟨_, addPart b e symm iso t.1 t.2⟩, by
    rw [mem_ker]
    ext y
    change b (t.1 • e + t.2.val) y.val = 0
    simp [mem_ker.mp t.2.property, mem_ker.mp y.property]⟩
  left_inv x := by
    apply Subtype.ext
    apply Subtype.ext
    exact add_sub_cancel _ _
  right_inv t := by
    apply Prod.ext
    · change b (t.1 • e + t.2.val) v = t.1
      simp [mem_ker.mp t.2.property, pivot]
    · apply Subtype.ext
      change t.1 • e + t.2.val - b (t.1 • e + t.2.val) v • e = t.2.val
      simp [mem_ker.mp t.2.property, pivot]
  map_add' x y := by
    apply Prod.ext
    · simp
    · apply Subtype.ext
      simp [add_smul]
      abel
  map_smul' k x := by
    apply Prod.ext
    · simp
    · apply Subtype.ext
      simp [smul_sub,smul_smul]

theorem rankDrop [FiniteDimensional K V] (symm : ∀ x y, b x y = b y x)
    (iso : b e e = 0) (pivot : b e v = 1) :
    finrank K (range (cut b (ker (b e)))) + 2 = finrank K (range b) := by
  have hker := (radicalEquiv b e v symm iso pivot).finrank_eq
  rw [finrank_prod, finrank_self] at hker
  have hsurj : Function.Surjective (b e) := by
    intro k
    exact ⟨k • v, by simp [pivot]⟩
  have hdim := (b e).finrank_range_add_finrank_ker
  rw [range_eq_top.mpr hsurj, finrank_top, finrank_self] at hdim
  have hfull := b.finrank_range_add_finrank_ker
  have hcut := (cut b (ker (b e))).finrank_range_add_finrank_ker
  omega
end
section
variable {A : Type*} [CommRing A] [Algebra K A]

def moment (l : A →ₗ[K] K) : A →ₗ[K] A →ₗ[K] K where
  toFun x := {
    toFun y := l (x*y)
    map_add' := by intros; simp [mul_add]
    map_smul' := by intros; simp }
  map_add' := by intros; ext; simp [add_mul]
  map_smul' := by intros; ext; simp

theorem nativeRankDrop [FiniteDimensional K A] (l : A →ₗ[K] K)
    (hne : l ≠ 0) (hz : l 1 = 0) :
    finrank K (range (cut (moment l) (ker l))) + 2 = finrank K (range (moment l)) := by
  have hn : ∃ z, l z ≠ 0 := by
    by_contra! h
    exact hne (LinearMap.ext h)
  obtain ⟨z,hz'⟩ := hn
  have hs : ∀ x y, moment l x y = moment l y x := by
    intro x y
    exact congrArg l (mul_comm x y)
  have he : moment l 1 = l := LinearMap.ext fun x => congrArg l (one_mul x)
  have hu : moment l 1 1 = 0 := by rw [he, hz]
  have hv : moment l 1 ((l z)⁻¹ • z) = 1 := by
    rw [he, map_smul, smul_eq_mul, inv_mul_cancel₀ hz']
  have hr := rankDrop (moment l) 1 _ hs hu hv
  rwa [he] at hr

theorem squareAtHit (l : A →ₗ[K] K) (x y z : A) (w : A) (hw : x*w=1)
    (a b : K) :
    l (w*((y+a • x)*(z+b • x))) =
    l (w*(y*z)) + b*l y + a*l z + a*b*l x := by
  have eq : w*((y+a • x)*(z+b • x)) =
      w*(y*z) + b • ((x*w)*y) + a • ((x*w)*z) + (a*b) • ((x*w)*x) := by
    simp only [Algebra.smul_def, map_mul]
    ring
  rw [eq, hw]
  simp

end

end Golden.Native

#print axioms Golden.Native.rankDrop
#print axioms Golden.Native.nativeRankDrop
#print axioms Golden.Native.squareAtHit
