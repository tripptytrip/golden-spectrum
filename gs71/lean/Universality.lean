import Mathlib.Tactic.Ring

/-! GS71. Local identities. The finite-exception proof and the scans are separate. -/
namespace Golden.Universality

section
variable {R : Type} [CommRing R]

theorem tribonacci_cube (x : R) (h : x^3-x^2-x-1=0) :
    (x^2-x)^3=2*x := by
  calc
    _ = 2*x+(x^3-2*x^2+2*x)*(x^3-x^2-x-1) := by ring
    _ = _ := by rw [h]; ring

theorem change_basis (x : R) (h : x^3-x^2-x-1=0) :
    (x^2-x)^2-(x^2-x)+1=x := by
  calc
    _ = x+(x-1)*(x^3-x^2-x-1) := by ring
    _ = _ := by rw [h]; ring

theorem cubic_index (a b u v w : R) :
    v*(v^2+2*u*w+2*a*v*w+(a^2+b)*w^2)
      -w*(2*u*v+2*b*v*w+(a*b+1)*w^2) =
    v^3+2*a*v^2*w+(a^2-b)*v*w^2-(a*b+1)*w^3 := by ring

theorem index_scale (d v w h k : R) :
    d*v*(d^2*k)-d*w*(d^2*h) = d^3*(v*k-w*h) := by ring

theorem displacement (x y z : R) :
    (-3:R)*x+9*y-5*z-(-3*x+8*y-4*z) = y-z := by ring

end

theorem three_steps (j u : ℤ) :
    3*(6*j+2*u+3) = 6*(3*j+u+1)+3 := by ring

theorem odd_steps (m j u : ℤ) :
    (6*m+3)*(6*j+2*u+3) =
      6*((6*m+3)*j+(2*m+1)*u+3*m+1)+3 := by ring

theorem read_back (j u t k : ℤ) (h : t=3*j+u+1-k)
    (hu : 0 ≤ u ∧ u < 3) (hk : k%3=0) : (t-1)%3=u := by omega

theorem one_tick (j a b c d l : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 2) (hb : 0 ≤ b ∧ b ≤ 2)
    (hc : 0 ≤ c ∧ c ≤ 2) (hd : 0 ≤ d ∧ d ≤ 2)
    (h : 6*j+2*(a+b-c-d)=6*l) : -1 ≤ j-l ∧ j-l ≤ 1 := by omega

theorem carry_table (a b c d : ℤ)
    (ha : 0 ≤ a ∧ a ≤ 2) (hb : 0 ≤ b ∧ b ≤ 2)
    (hc : 0 ≤ c ∧ c ≤ 2) (hd : 0 ≤ d ∧ d ≤ 2)
    (h : (5*b-4*a)/3=(5*d-4*c)/3) :
    (a=c ∧ b=d) ∨ (a=b ∧ c=d) := by
  have ha' : a=0 ∨ a=1 ∨ a=2 := by omega
  have hb' : b=0 ∨ b=1 ∨ b=2 := by omega
  have hc' : c=0 ∨ c=1 ∨ c=2 := by omega
  have hd' : d=0 ∨ d=1 ∨ d=2 := by omega
  rcases ha' with rfl|rfl|rfl <;> rcases hb' with rfl|rfl|rfl <;>
    rcases hc' with rfl|rfl|rfl <;> rcases hd' with rfl|rfl|rfl <;> omega

theorem carry_mod (x y T z : ℤ) (hT : T ≥ 7)
    (hx : -3 ≤ x ∧ x ≤ 3) (hy : -3 ≤ y ∧ y ≤ 3)
    (h : x-y=T*z) : x=y := by
  rcases lt_trichotomy z 0 with hz | hz | hz
  · have u : T*z ≤ T*(-1) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    omega
  · rw [hz, mul_zero] at h
    omega
  · have u : T*1 ≤ T*z := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
    omega

theorem carry_lift (a b x y : ℤ) :
    (5*(3*y+b)-4*(3*x+a))/3=5*y-4*x+(5*b-4*a)/3 := by omega

end Golden.Universality

#print axioms Golden.Universality.tribonacci_cube
#print axioms Golden.Universality.change_basis
#print axioms Golden.Universality.cubic_index
#print axioms Golden.Universality.index_scale
#print axioms Golden.Universality.displacement
#print axioms Golden.Universality.three_steps
#print axioms Golden.Universality.odd_steps
#print axioms Golden.Universality.read_back
#print axioms Golden.Universality.one_tick
#print axioms Golden.Universality.carry_table
#print axioms Golden.Universality.carry_mod
#print axioms Golden.Universality.carry_lift
