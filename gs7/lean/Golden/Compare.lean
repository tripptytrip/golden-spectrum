import Golden.Return

/-! A family with just one prime that survives every finite divisor test. -/
namespace Golden

-- Consecutive Lucas numbers at indices 2n+3 and 2n+4.
def oddPair : ℕ → ℕ × ℕ
  | 0 => (4,7)
  | n+1 => ((oddPair n).1 + (oddPair n).2, (oddPair n).1 + 2*(oddPair n).2)

theorem pell (n : ℕ) :
    (oddPair n).2^2 = (oddPair n).1 * (oddPair n).2 + (oddPair n).1^2 + 5 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [oddPair]
    nlinarith only [ih]

def cubic (n : ℕ) := (oddPair n).1 * ((oddPair n).1^2 + 3)

theorem cubic_rec : Rec cubic := by
  intro n
  have h := congrArg (fun a : ℕ => 9*((oddPair n).1 + (oddPair n).2) * a) (pell n)
  simp only [cubic, oddPair]
  nlinarith only [h]

theorem factor19 (n : ℕ) : 4 * term (2,1) n = cubic n := by
  have h : Rec (fun i => 4 * term (2,1) i) := by
    intro i
    change 4 * term (2,1) (i+2) + 4 * term (2,1) i = 18*(4*term (2,1) (i+1))
    rw [← Nat.mul_add, recurrence]
    ring
  exact congrFun (h.unique cubic_rec rfl rfl) n

theorem oddPair_large (n : ℕ) : 4 < (oddPair (n+1)).1 ∧ 0 < (oddPair (n+1)).2 := by
  induction n with
  | zero => decide
  | succ n ih =>
    rw [oddPair]
    simp only
    omega

theorem exactly_one_19 (n : ℕ) : (term (2,1) n).Prime ↔ n = 0 := by
  cases n with
  | zero =>
    change Nat.Prime 19 ↔ 0 = 0
    decide
  | succ k =>
    have hf := factor19 (k+1)
    unfold cubic at hf
    set a := (oddPair (k+1)).1
    have ha : 4 < a := (oddPair_large k).1
    have hb : 4 < a^2+3 := by nlinarith
    have h₁ : a < term (2,1) (k+1) := by
      nlinarith [Nat.mul_lt_mul_of_pos_left hb
        (show 0 < a by omega)]
    have h₂ : a^2+3 < term (2,1) (k+1) := by
      nlinarith [Nat.mul_lt_mul_of_pos_right ha
        (show 0 < a^2+3 by omega)]
    constructor
    · intro hp
      have hd : term (2,1) (k+1) ∣ a * (a^2+3) := by rw [← hf]; exact dvd_mul_left _ 4
      rcases hp.dvd_mul.mp hd with hd|hd
      · have := Nat.le_of_dvd (show 0 < a by omega) hd
        omega
      · have := Nat.le_of_dvd (show 0 < a^2+3 by omega) hd
        omega
    · omega

theorem finite_sieve_counterexample :
    (∀ B N : ℕ, ∃ n > N, ∀ p : ℕ, p.Prime → p ∣ term (2,1) n → B < p) ∧
    (∀ n : ℕ, (term (2,1) n).Prime ↔ n = 0) :=
  ⟨rough prev19, exactly_one_19⟩

end Golden
