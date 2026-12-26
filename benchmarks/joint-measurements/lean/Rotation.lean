import Std

/-!
  Integer checks for the 100-link trial. See sampling.md for the probability
  reduction and definitions of the three populations. These are numerical
  certificates, separate from the argument justifying the sampling model.
-/
namespace Joint.Trial

def fall (n : Nat) : Nat → Nat
  | 0 => 1
  | j+1 => (n-j) * fall n j

def binom (n j : Nat) : Nat := fall n j / fall j j

def term (n a b j : Nat) := binom n j * a^j * b^(n-j)

def below (n a b : Nat) : Nat → Nat
  | 0 => 0
  | j+1 => below n a b j + term n a b j

def D : Nat := 9900
def oddOne (k : Nat) := 99*k
def oddNone (k : Nat) := D-oddOne k
def x (k : Nat) := k*(100-k)
def z (k : Nat) := D-x k-k*(k-1)/2
def w : Nat := 9801

/- The chord through the two conditional laws bounds the zero and single
   probabilities of each of the 50 even components, including the endpoints. -/
def chord (k m : Nat) : Bool :=
  let h := binom 100 k
  let single := m * binom (100-m) (k-1)
  let blank := (m-1)*h + binom (100-m) k
  decide (D * single ≤ x k * m * h ∧
    D * (x k * blank + (w - z k) * single) ≤ w * x k * m * h)

def chordAll (k : Nat) := (List.range 50).all fun i => chord k (2*(i+1))

/- Among n specimens exactly l use the pair component, n-l use all-or-none.
   With t singles, choose even with probability r/8. -/
def oddCost (k n t r : Nat) :=
  8 * below n (oddOne k) (oddNone k) t + r * term n (oddOne k) (oddNone k) t

def evenCost (k n t r l : Nat) :=
  w^(n-l) * (8*((x k+z k)^l - below l (x k) (z k) t) - r * term l (x k) (z k) t)

def caps (k n t r : Nat) : Bool :=
  decide (100 * oddCost k n t r < 8 * D^n) &&
    (List.range (n+1)).all fun l => decide (100 * evenCost k n t r l < 8 * D^n)

def mean (k n t : Nat) : Bool :=
  (List.range (n+1)).all fun l =>
    decide (100 * (oddCost k n t 0 + evenCost k n t 0 l) < 16 * D^n)

/- A mixture of the pair and all-or-none mechanisms with weights (m-1):1.
   The error weights for odd and even are 1:v. -/
def defeats (k h m v : Nat) : Bool :=
  let nums := (List.range (h+1)).map fun j =>
    min (term h (m * oddOne k) (m * oddNone k) j)
      (v * term h ((m-1)*x k) ((m-1)*z k+w) j)
  decide (100 * nums.sum > (v+1) * (m*D)^h)

set_option maxRecDepth 8192
set_option maxHeartbeats 6000000

theorem projection50 : chordAll 50 = true := by decide
theorem projection51 : chordAll 51 = true := by decide
theorem projection60 : chordAll 60 = true := by decide

theorem equal50 : mean 50 29 8 = true ∧ defeats 50 28 10 1 = true := by decide
theorem equal51 : mean 51 28 8 = true ∧ defeats 51 27 10 1 = true := by decide
theorem equal60 : mean 60 18 6 = true ∧ defeats 60 17 10 1 = true := by decide

theorem separate50 : caps 50 30 9 1 = true ∧ defeats 50 29 20 2 = true := by decide
theorem separate51 : caps 51 29 9 0 = true ∧ defeats 51 28 20 2 = true := by decide
theorem separate60 : caps 60 19 6 6 = true ∧ defeats 60 18 20 2 = true := by decide

end Joint.Trial

#print axioms Joint.Trial.projection50
#print axioms Joint.Trial.projection51
#print axioms Joint.Trial.projection60
#print axioms Joint.Trial.equal50
#print axioms Joint.Trial.equal51
#print axioms Joint.Trial.equal60
#print axioms Joint.Trial.separate50
#print axioms Joint.Trial.separate51
#print axioms Joint.Trial.separate60
