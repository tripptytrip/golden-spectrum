import Mathlib.Algebra.Order.Ring.Abs
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Scalar ingredients of GS64. The linear independence and matrix checks are separate. -/
namespace Golden.Missing

def h (a b c v : ℤ) := a + b + c - 2*v

theorem reflect (a b c v : ℤ) :
    h (15-a) (15-b) (15-c) (15-v) = 15-h a b c v := by
  unfold h
  ring

theorem coefficientSum (a b c v : ℤ) :
    (a+b+c-v-15) + (a-v) + (b-v) + (c-v) = 2*h a b c v-15 := by
  unfold h
  ring

theorem endpoint (m a b c d : ℤ) (lo : 3 ≤ m) (ma : m ≤ a)
    (ab : a < b) (bc : b < c) (cd : c < d)
    (noa : a ≠ 4) (nob : b ≠ 4)
    (total : a+b+c+d = 15+2*m) :
    m = 3 ∧ a = 3 ∧ b = 5 ∧ c = 6 ∧ d = 7 := by
  omega

theorem coefficientScore (a b c v i j k l : ℤ) :
    2*(i*a+j*b+k*c+l*v) =
      (-l)*h a b c v + ((2*i+l)*a+(2*j+l)*b+(2*k+l)*c) := by
  unfold h
  ring

theorem ordered (p x y err s t : ℤ) (hp : 0 < p) (hxy : x < y)
    (low : -p < err) (eq : 2*(t-s) = p*(y-x)+err) : s < t := by
  have step := mul_le_mul_of_nonneg_left (show 1 ≤ y-x by omega) (le_of_lt hp)
  linarith

theorem compensation (t : ℤ) (ht : -3 ≤ t ∧ t ≤ 18) :
    let r := min 15 (max t 0)
    let s := max (-t) 0
    let p := max (t-15) 0
    r-s+p = t ∧ 0 ≤ r ∧ r ≤ 15 ∧ 0 ≤ s ∧ s ≤ 3 ∧ 0 ≤ p ∧ p+1 ≤ 4 := by
  dsimp
  omega

theorem nextCoefficient (x y : ℤ) (hy : y = -x) :
    -(y + (-x) + (-x)) = 3*x := by
  omega

theorem flip (e : ℕ) :
    (3:ℤ)^e - 2*(-(3^e)) = 3^(e+1) := by
  rw [pow_succ]
  ring

def removed : ℕ → ℤ
  | 0 => 0
  | n+1 => removed n + 2*3^n

theorem prefixSum (n : ℕ) : removed n = (3:ℤ)^n - 1 := by
  induction n with
  | zero => simp [removed]
  | succ n ih =>
    rw [removed, ih, pow_succ]
    ring

theorem pathValue (E e : ℕ) :
    (3:ℤ)^E - (removed E - removed e) = (3:ℤ)^e := by
  rw [prefixSum, prefixSum]
  ring

theorem alternateTriple (x y z L : ℤ)
    (choices :
        ((x = 6 ∨ x = 14) ∧ (y = 8 ∨ y = 12) ∧ z = 10) ∨
        ((x = 13 ∨ x = 21) ∧ (y = 15 ∨ y = 19) ∧ z = 17))
    (sum : x+y+z = 27+L)
    (digit : ∃ a b c d : ℤ,
       (a=0 ∨ a=1) ∧ (b=0 ∨ b=1) ∧ (c=0 ∨ c=1) ∧ (d=0 ∨ d=1) ∧
       L-2 = 4*a+6*b+7*c+8*d) :
    L = 9 ∧ x-L = 5 ∧ y-L = 3 ∧ z-L = 1 := by
  obtain ⟨a,b,c,d,ha,hb,hc,hd,hdigit⟩ := digit
  omega

end Golden.Missing
#print axioms Golden.Missing.reflect
#print axioms Golden.Missing.coefficientSum
#print axioms Golden.Missing.endpoint
#print axioms Golden.Missing.coefficientScore
#print axioms Golden.Missing.ordered
#print axioms Golden.Missing.compensation
#print axioms Golden.Missing.nextCoefficient
#print axioms Golden.Missing.flip
#print axioms Golden.Missing.prefixSum
#print axioms Golden.Missing.pathValue
#print axioms Golden.Missing.alternateTriple
