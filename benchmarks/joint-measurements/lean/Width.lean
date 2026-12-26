import Std

/- Arithmetic after the independent-set reduction in proof.md. A witness
   has s core vertices, t omitted vertices, u partners and s > t. -/
namespace Joint

def cost (s u : Nat) := s*(s-1)/2 + s*u

theorem pair_lower (s t u h : Nat) (size : s+t+u=2*h) (loss : t < s) :
    2*h ≤ cost s u + 1 := by
  unfold cost
  by_cases small : s < 4
  · have cases_s : s = 1 ∨ s = 2 ∨ s = 3 := by omega
    rcases cases_s with h1|h2|h3 <;> subst s <;> omega
  · have a := Nat.mul_le_mul_right (s-1) (show 4 ≤ s by omega)
    have b := Nat.mul_le_mul_right u (show 1 ≤ s by omega)
    omega

/- Every core member must occur with d-1-t distinct partners. When all q
   panels must include all s core members, at most q*(k-s) places remain.
   For s > k, every core member and every partner needs two appearances.
   If d-1-t > 2*(k-1), each core member needs three. -/
structure Counts (d s t u k q : Nat) : Prop where
  size : d = s+t+u
  loss : t < s
  shared : s ≤ k → (q-1)*(k-1) < d-1-t → u ≤ q*(k-s)
  twice : k < s → 2*(s+u) ≤ q*k
  thrice : k < s → 2*(k-1) < d-1-t → 3*s+2*u ≤ q*k

theorem width_lower (h s t u k q : Nat) (hk : 3 ≤ k) (hq : 2 ≤ q)
    (c : Counts (2*h) s t u k q) : 2*h ≤ q*(k-1)+1 := by
  have size := c.size
  have loss := c.loss
  apply Classical.byContradiction
  intro low
  rw [Nat.mul_sub, Nat.mul_one] at low
  by_cases small : s ≤ k
  · have need : (q-1)*(k-1) < 2*h-1-t := by
      rw [Nat.sub_mul,Nat.one_mul,Nat.mul_sub,Nat.mul_one]
      omega
    have cap := c.shared small need
    have sk := Nat.mul_le_mul_left q small
    have qs := Nat.mul_le_mul_left q (show 1 ≤ s by omega)
    rw [Nat.mul_one] at qs
    rw [Nat.mul_sub] at cap
    have a := Nat.mul_le_mul_right (s-1) hq
    rw [Nat.mul_sub q s, Nat.mul_one] at a
    omega
  · have big : k < s := by omega
    have twice := c.twice big
    have four : 4 ≤ q := by omega
    have b := Nat.mul_le_mul_right (k-1) four
    rw [Nat.mul_sub q k, Nat.mul_one] at b
    have many := c.thrice big (by omega)
    have a := Nat.mul_le_mul_left q hk
    rw [Nat.mul_comm q 3] at a
    omega

theorem single_lower (h s t u k : Nat) (c : Counts (2*h) s t u k 1) :
    h < k := by
  have size := c.size
  have loss := c.loss
  by_cases small : s ≤ k
  · have bound := c.shared small (by simp; omega)
    rw [Nat.one_mul] at bound
    omega
  · have bound := c.twice (by omega)
    rw [Nat.one_mul] at bound
    omega

end Joint

#print axioms Joint.pair_lower
#print axioms Joint.width_lower
#print axioms Joint.single_lower
