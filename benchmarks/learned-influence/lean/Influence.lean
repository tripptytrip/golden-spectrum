import Std

namespace Influence

-- p/n is the proportion of positive labels, q/n the forecast probability.
theorem ticketLoss (n p q : Int) :
    p*(n-q)*(n-q) + (n-p)*q*q = n*(p*(n-p) + (q-p)*(q-p)) := by
  grind

theorem relation (n p : Int) :
    let h := 2 * min p (n-p)
    4*p*(n-p) = h*(2*n-h) := by
  by_cases h : p ≤ n-p
  · simp only [show min p (n-p) = p by omega]
    grind
  · simp only [show min p (n-p) = n-p by omega]
    grind

theorem gap (n h : Int) (lo : 0 ≤ h) (hi : h ≤ n) :
    0 ≤ h*(2*n-h)-n*h ∧ 4*(h*(2*n-h)-n*h) ≤ n*n := by
  have t := Int.mul_nonneg lo (show 0 ≤ n-h by omega)
  have s : 0 ≤ (n-2*h)*(n-2*h) := by
    by_cases e : 0 ≤ n-2*h
    · exact Int.mul_nonneg e e
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  grind

-- Here each score has common unit n. The two opposite margins sum to at most n/4.
theorem reversalBound (n a b c d : Int) (ha : a ≤ c) (hb : 4*(d-b) ≤ n) :
    8*min (a-b) (d-c) ≤ n := by omega

-- Four colours. A rest setting has k positive outcomes.
def cost (k : Int) := min k (4-k)

theorem fourColours (k : Int) (lo : 0 ≤ k) (hi : k ≤ 4) :
    cost k % 2 = k % 2 ∧ k*(4-k) = 2*cost k + k%2 := by
  have cases : k=0 ∨ k=1 ∨ k=2 ∨ k=3 ∨ k=4 := by omega
  rcases cases with h|h|h|h|h <;> subst k <;> decide

theorem parity (s : List Int) (ok : ∀ k ∈ s, 0 ≤ k ∧ k ≤ 4) :
    (s.map cost).sum % 2 = s.sum % 2 := by
  induction s with
  | nil => simp
  | cons k s ih =>
    rw [List.forall_mem_cons] at ok
    simp only [List.map_cons,List.sum_cons]
    have a := (fourColours k ok.1.1 ok.1.2).1
    have b := ih ok.2
    omega

theorem noReverse (u v oddU oddV : Int) (same : u%2=v%2) (win : u>v)
    (lo : 0 ≤ oddU) (hi : oddV ≤ 4) :
    2*u+oddU ≥ 2*v+oddV := by omega

-- The two slices of the witness in the note. The selector repeats each twice.
def grid (c i j : Nat) : Int :=
  let row := if c < 2 then [7, 4, 2, 1] else [4, 4, 1, 1]
  (((row[i]?.getD 0 : Nat) / 2^j) % 2 : Nat)

def over4 (f : Nat → Int) : Int := f 0 + f 1 + f 2 + f 3

def total (f : Int → Int) (axis : Nat) : Int :=
  over4 fun i => over4 fun j =>
    f (over4 fun k => match axis with
      | 0 => grid k i j
      | 1 => grid i k j
      | _ => grid i j k)

-- Both are in units of 1/64, ordered as selector, row, column.
theorem reversalWitness :
    [0,1,2].map (total fun k => 2*cost k) = [16,40,32] ∧
    [0,1,2].map (total fun k => k*(4-k)) = [16,40,48] := by decide

theorem keepOrder (a b x y e : Int) (h : 2*e < a-b)
    (ha : a-x ≤ e) (hb : y-b ≤ e) : y < x := by omega

-- Once the grouping is established, uniform pointwise error controls averages.
theorem sumBound (s : List Int) (e : Int) (h : ∀ a ∈ s, -e ≤ a ∧ a ≤ e) :
    -((s.length : Int)*e) ≤ s.sum ∧ s.sum ≤ (s.length : Int)*e := by
  induction s with
  | nil => simp
  | cons a s ih =>
    rw [List.forall_mem_cons] at h
    have t := ih h.2
    simp only [List.sum_cons,List.length_cons,Int.natCast_add,Int.natCast_one,
      Int.add_mul,Int.one_mul]
    omega

end Influence

#print axioms Influence.ticketLoss
#print axioms Influence.relation
#print axioms Influence.gap
#print axioms Influence.reversalBound
#print axioms Influence.fourColours
#print axioms Influence.parity
#print axioms Influence.noReverse
#print axioms Influence.reversalWitness
#print axioms Influence.keepOrder
#print axioms Influence.sumBound
