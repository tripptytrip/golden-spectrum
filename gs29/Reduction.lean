import Std

/-!
GS29. Arithmetic consequences of the finite searches. No enumeration is
imported as an axiom. The hypotheses of each theorem state the necessary
inequalities, including those supplied by the external computations.
-/
namespace GS29

/-- D is the total price in units of 1/1024. -/
theorem small_limit (e D q : Nat)
    (score : 117 * 1024 + 10 * D < 10240 * e)
    (least : 256 * q ≤ D) (small : e ≤ 18) :
    D ≤ 6451 ∧ q ≤ 25 := by
  omega

/-- The price of a cheapest next row respects the remaining allowance. -/
theorem next_row (r paid u cross inside reserve : Nat)
    (room : paid + cross + inside ≤ 6451)
    (minimal : r * u ≤ cross)
    (outside : 256 * reserve ≤ inside) :
    paid + r * u + 256 * reserve ≤ 6451 := by
  omega

/-- Summing the two projections after adjoining a bit. The two masks
    are neighbours, so each contributes once to the opposite load. -/
theorem project (t x y a b h : Nat)
    (lo : t*x + y + a ≤ h)
    (hi : t*y + x + b ≤ h) :
    (t+1)*(x+y) + (a+b) ≤ 2*h := by
  simp only [Nat.add_mul, Nat.mul_add, Nat.one_mul]
  omega

/-- There are no crossing edges in a split. Here e and f are the two
    edge counts, M bounds f, and D is the price within the first part. -/
theorem split_limit (e f M D cross rest r u : Nat)
    (score : 117 * 1024 + 10 * (D + cross + rest) < 10240 * (e + f))
    (cap : f ≤ M) (minimal : r * u ≤ cross) :
    117 * 1024 + 10 * (D + r*u) < 10240 * (e + M) := by
  omega

/-- In a graph on six vertices with no component of order six, at most
    eight edges are possible given the five-vertex bound. -/
theorem six_remainder (a b c d f y : Nat)
    (size : a + 2*b + 3*c + 4*d + 5*f = 6)
    (edges : y ≤ b + 3*c + 6*d + 8*f) : y ≤ 8 := by
  by_cases hf : 1 ≤ f
  · have h : b+c+d = 0 := by omega
    omega
  by_cases hd : 1 ≤ d
  · have h : c = 0 := by omega
    omega
  omega

/-- The seven variables a,b,c,d,f,g,h count components of sizes one through seven. Large
    components contain v vertices and w edges in total. The external
    checks give the caps 8,9,10 and maximum degree three in large ones. -/
theorem component_bound (a b c d f g h v w e : Nat)
    (size : a + 2*b + 3*c + 4*d + 5*f + 6*g + 7*h + v = 12)
    (large : v = 0 ∨ 8 ≤ v)
    (degree : 2*w ≤ 3*v)
    (edges : e ≤ b + 3*c + 6*d + 8*f + 9*g + 10*h + w) :
    e ≤ 18 := by
  have twice : 2*e ≤ 36 + f := by omega
  by_cases hf : f ≤ 1
  · omega
  have hf2 : f = 2 := by omega
  have z : c+d+g+h+v = 0 := by omega
  omega

/-- The two search outcomes cannot hold in a hypothetical solution. -/
theorem contradiction (a b c d f g h v w e D : Nat)
    (score : 117 * 1024 + 10 * D < 10240 * e)
    (priceSearch : 6451 < D)
    (size : a + 2*b + 3*c + 4*d + 5*f + 6*g + 7*h + v = 12)
    (large : v = 0 ∨ 8 ≤ v)
    (degree : 2*w ≤ 3*v)
    (edges : e ≤ b + 3*c + 6*d + 8*f + 9*g + 10*h + w) :
    False := by
  have u := component_bound a b c d f g h v w e size large degree edges
  omega

end GS29

-- Check the dependencies of all seven theorems.
#print axioms GS29.small_limit
#print axioms GS29.next_row
#print axioms GS29.project
#print axioms GS29.split_limit
#print axioms GS29.six_remainder
#print axioms GS29.component_bound
#print axioms GS29.contradiction
