import Std

/-! GS80. Conditional verification of the finite policy.
The reduction from the table model to three cases is on paper. -/
namespace Golden.Evidence

def gate (s p : Int) : Prop := -s+p ≤ 0 ∧ 1+s-2*p ≤ 0

theorem gate_iff (s p : Int) (hs : 0 ≤ s ∧ s ≤ 2)
    (hp : p = 0 ∨ p = 1 ∨ p = 3) : gate s p ↔ s = 1 ∧ p = 1 := by
  unfold gate
  omega

inductive Role where
  | both
  | first
  | last
deriving Repr, DecidableEq

-- false names the first endpoint. A positive response excludes that endpoint.
def positive : Role → Bool → Bool
  | .both, _ => false
  | .first, e => e
  | .last, e => !e

def bit (b : Bool) : Int := if b then 1 else 0

def ask (s u v w z all : Int) : Int := -1 + 2*s - 2*u - 2*v - w - 2*z + all
def keep (s u _v _w z _all : Int) : Int := 1 - s + u + z

theorem middle (u v w z h : Int) (hu : 0 ≤ u) (hv : 0 ≤ v)
    (hw : 0 ≤ w) (hz : 0 ≤ z) (hh : h ≤ 1) :
    ask 0 u v w z h ≤ 0 ∧ keep 0 u v w z h > 0 := by
  unfold ask keep
  omega

def applyUnit (unit : Int → Int → Int → Int → Int → Int → Int)
    (r : Role) (e here there all : Bool) : Int :=
  unit 1 (bit (here && !(positive r e))) (bit (here && positive r e))
    (bit (there && !(positive r (!e)))) (bit (there && positive r (!e))) (bit all)

theorem query_iff (r : Role) (e here there all : Bool) :
    0 < applyUnit ask r e here there all ↔
    here = false ∧ (there = false ∨ (all = true ∧ positive r (!e) = false)) := by
  cases r <;> cases e <;> cases here <;> cases there <;> cases all <;> decide

theorem kept_iff (r : Role) (e here there all : Bool) :
    0 < applyUnit keep r e here there all ↔
    (here = true ∧ positive r e = false) ∨ (there = true ∧ positive r (!e) = true) := by
  cases r <;> cases e <;> cases here <;> cases there <;> cases all <;> decide

theorem kept_safe (r : Role) (e here there all : Bool)
    (h : 0 < applyUnit keep r e here there all) : positive r e = false := by
  rw [kept_iff] at h
  cases r <;> cases e <;> simp_all [positive]

theorem one_bit (r : Role) (e : Bool) :
    positive r (if positive r e then !e else e) = false := by
  cases r <;> cases e <;> decide

theorem no_fixed (e : Bool) :
    ¬ (positive .first e = false ∧ positive .last e = false) := by
  cases e <;> decide

theorem two_bits (r r' : Role) (h : positive r false = positive r' false)
    (g : positive r true = positive r' true) : r = r' := by
  cases r <;> cases r' <;> simp_all [positive]

theorem no_one_bit_code (encode : Role → Bool) (decode : Bool → Role) :
    ¬ (∀ r, decode (encode r) = r) := by
  intro h
  have x := h .first
  have y := h .last
  have z := h .both
  cases h1 : encode .first <;> cases h2 : encode .last <;> cases h3 : encode .both <;>
    simp_all

-- If a putative certificate omits the only distinguishing coordinate
-- of a known outside alternative, it is unsound.
theorem needed {I A : Type} (good bad : I → A) (read : I → Prop) (j : I)
    (same : ∀ i, i ≠ j → good i = bad i)
    (separates : ∃ i, read i ∧ good i ≠ bad i) : read j := by
  obtain ⟨i, hi, ne⟩ := separates
  by_cases e : i = j
  · exact e ▸ hi
  · exact False.elim (ne (same i e))

-- Arithmetic of a clean triple with n disagreements in the tested slice.
theorem extremes (L n : Int) :
    (-L + 4*n = -L ↔ n = 0) ∧ (-L + 4*n = 3*L ↔ n = L) := by
  omega
end Golden.Evidence

#print axioms Golden.Evidence.gate_iff
#print axioms Golden.Evidence.middle
#print axioms Golden.Evidence.query_iff
#print axioms Golden.Evidence.kept_iff
#print axioms Golden.Evidence.kept_safe
#print axioms Golden.Evidence.one_bit
#print axioms Golden.Evidence.no_fixed
#print axioms Golden.Evidence.two_bits
#print axioms Golden.Evidence.no_one_bit_code
#print axioms Golden.Evidence.needed
#print axioms Golden.Evidence.extremes
