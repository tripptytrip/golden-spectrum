import Std

/- Numerical certificates for the probability reductions in safety.md. -/
namespace Blind.Risk

def fall (n : Nat) : Nat → Nat
  | 0 => 1
  | j+1 => (n-j)*fall n j

def binom (n j : Nat) := fall n j / fall j j
def term (n x z j : Nat) := binom n j * x^j * z^(n-j)

/- Tail at nine for two independent blocks after excluding all multiple hits. -/
def under (n x z m a b : Nat) : Nat :=
  ((List.range 9).map fun i =>
     term n x z i * ((List.range (9-i)).map fun j => term m a b j).sum).sum

def evenPass (i j : Nat) : Bool :=
  let all := (833+2042)^i * (49+121)^j
  let low := under i 833 2042 j 49 121
  let r := 29-i-j
  decide (low ≤ all ∧ 100*(all-low)*99^r < 3300^i * 194^j * 100^r)

/- For given total m and b reversals in the a chosen positions, count
   compatible completions with zero or one hit. -/
def blank (a m b : Nat) :=
  if b = 0 then binom (100-a-(m-b)) (51-a) else 0

def single (a m b : Nat) :=
  if b ≤ 1 then binom (m-b) (1-b) * binom (100-a-(m-b)) (50-a+b) else 0

def bound (a m p z d : Nat) : Bool :=
  let size := binom (100-a) (51-a)
  let none := blank a m 0
  let one := single a m 0
  let covers := (List.range (a+1)).all fun b =>
    decide (m-b ≤ 100-a → b ≤ m → blank a m b ≤ none ∧ single a m b ≤ one)
  covers && decide (d*one ≤ p*m*size ∧ 100*z ≤ 99*d ∧
    100*p*((m-1)*size+none) + (99*d-100*z)*one ≤ 99*p*m*size)

set_option maxRecDepth 8192
set_option maxHeartbeats 12000000

theorem uniform_bounds : ((List.range 50).all fun i =>
    bound 0 (2*i+2) 833 2042 3300) = true := by decide

theorem adaptive_bounds : ((List.range 50).all fun i =>
    bound 2 (2*i+2) 49 121 194) = true := by decide

theorem all_coefficients : ((List.range 21).all fun i =>
    (List.range 10).all fun j => evenPass i j) = true := by decide

theorem odd_safe : 100 * under 20 51 49 9 1 1 < 100^20 * 2^9 := by decide

theorem odd_counterexample :
    100 * under 19 51 49 10 50001 49999 > 100^19 * 100000^10 := by decide

end Blind.Risk

#print axioms Blind.Risk.uniform_bounds
#print axioms Blind.Risk.adaptive_bounds
#print axioms Blind.Risk.all_coefficients
#print axioms Blind.Risk.odd_safe
#print axioms Blind.Risk.odd_counterexample
