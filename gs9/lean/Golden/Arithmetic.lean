import Mathlib.Data.Nat.Prime.Factorial
import Mathlib.Data.ZMod.Basic
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Data.Fintype.Perm
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-! Arithmetic of the golden families. All indices start at zero. -/
namespace Golden

abbrev Seed := ℕ × ℕ

def step (v : Seed) : Seed := (2 * v.1 + 5 * v.2, v.1 + 2 * v.2)
def U (v : Seed) : ℕ := v.1^2 + 5*v.1*v.2 + 5*v.2^2
def label (v : Seed) : ℕ := (v.1^2 - 5*v.2^2) + (5*v.2^2 - v.1^2)
def start (v : Seed) : Prop :=
  0 < v.1 ∧ 0 < v.2 ∧ Nat.Coprime v.1 v.2 ∧ ¬ 5 ∣ v.1 ∧
  (v.1 ≤ 2*v.2 ∨ 5*v.2 ≤ 2*v.1)

instance (v : Seed) : Decidable (start v) := by unfold start; infer_instance

def point (v : Seed) : ℕ → Seed
  | 0 => v
  | n+1 => step (point v n)

def term (v : Seed) (n : ℕ) := U (point v n)

theorem label_step (v : Seed) : label (step v) = label v := by
  have h : (2*v.1 + 5*v.2)^2 + v.1^2 = 5*(v.1+2*v.2)^2 + 5*v.2^2 := by ring
  simp only [label, step]
  omega

theorem label_point (v : Seed) (n : ℕ) : label (point v n) = label v := by
  induction n with
  | zero => rfl
  | succ n ih => exact (label_step _).trans ih

def Rec (f : ℕ → ℕ) : Prop := ∀ n, f (n+2) + f n = 18 * f (n+1)

theorem recurrence (v : Seed) : Rec (term v) := by
  intro n
  simp only [term, point, U, step]
  ring

theorem first (v : Seed) : term v 0 = U v := rfl

theorem second (v : Seed) :
    term v 1 = 19*v.1^2 + 85*v.1*v.2 + 95*v.2^2 := by
  simp only [term, point, U, step]
  ring

theorem Rec.unique {f g : ℕ → ℕ} (hf : Rec f) (hg : Rec g)
    (h₀ : f 0 = g 0) (h₁ : f 1 = g 1) : f = g := by
  have h (n : ℕ) : f n = g n ∧ f (n+1) = g (n+1) := by
    induction n with
    | zero => exact ⟨h₀, h₁⟩
    | succ n ih =>
      have := hf n
      have := hg n
      exact ⟨ih.2, by change f (n+2) = g (n+2); omega⟩
  exact funext fun n => (h n).1

theorem increasing (v : Seed) (hv : 0 < v.1) : StrictMono (term v) := by
  apply strictMono_nat_of_lt_succ
  intro n
  induction n with
  | zero =>
    rw [first, second]
    unfold U
    nlinarith [show 0 < v.1^2 by positivity]
  | succ n ih =>
    change term v (n+1) < term v (n+2)
    have := recurrence v n
    omega

theorem large (v : Seed) (ht : 0 < v.1) (hr : 0 < v.2) (n : ℕ) :
    5 + v.1 < term v n := by
  have h := (increasing v ht).monotone (Nat.zero_le n)
  rw [first] at h
  unfold U at h
  nlinarith [Nat.one_le_iff_ne_zero.mpr (show v.2 ≠ 0 by omega),
    show 1 ≤ v.1*v.2 by exact Nat.mul_pos ht hr]

theorem prime_forces_start (v : Seed) (ht : 0 < v.1) (hr : 0 < v.2)
    (hred : v.1 ≤ 2*v.2 ∨ 5*v.2 ≤ 2*v.1)
    (n : ℕ) (hp : (term v n).Prime) : start v := by
  have big := large v ht hr n
  refine ⟨ht, hr, Nat.coprime_of_dvd ?_, ?_, hred⟩
  · intro p pp h₁ h₂
    have hd (i : ℕ) : p ∣ (point v i).1 ∧ p ∣ (point v i).2 := by
      induction i with
      | zero => exact ⟨h₁, h₂⟩
      | succ i ih =>
        exact ⟨dvd_add (dvd_mul_of_dvd_right ih.1 _) (dvd_mul_of_dvd_right ih.2 _),
          dvd_add ih.1 (dvd_mul_of_dvd_right ih.2 _)⟩
    have dv : p ∣ term v n := by
      obtain ⟨a,b⟩ := hd n
      simp only [term, U, sq]
      exact dvd_add (dvd_add (dvd_mul_of_dvd_left a _)
        (dvd_mul_of_dvd_right b _)) (dvd_mul_of_dvd_right (dvd_mul_of_dvd_left b _) _)
    exact Nat.not_prime_of_dvd_of_lt dv pp.two_le (by have := Nat.le_of_dvd ht h₁; omega) hp
  · intro h₅
    have h (i : ℕ) : 5 ∣ (point v i).1 := by
      induction i with
      | zero => exact h₅
      | succ i ih => exact dvd_add (dvd_mul_of_dvd_right ih _) (dvd_mul_right 5 _)
    have dv : 5 ∣ term v n := by
      simp only [term, U, sq]
      exact dvd_add (dvd_add (dvd_mul_of_dvd_left (h n) _)
        (dvd_mul_of_dvd_left (dvd_mul_right 5 _) _)) (dvd_mul_right 5 _)
    exact Nat.not_prime_of_dvd_of_lt dv (by decide) (by omega) hp

end Golden
