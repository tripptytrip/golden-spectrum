import Std
namespace Value

/- An integer mass table for a finite decision problem. Each entry is a
   joint payoff contribution. A common denominator may be cleared. -/
variable {S A : Type}

def total (rows : List S) (f : S → Int) := (rows.map f).sum

private theorem leTotals (rows : List S) (f g : S → Int)
    (ge : ∀ s ∈ rows, g s ≤ f s) : total rows g ≤ total rows f := by
  induction rows with
  | nil => exact Int.le_refl 0
  | cons x xs ih =>
    rw [List.forall_mem_cons] at ge
    exact Int.add_le_add ge.1 (ih ge.2)

private theorem equalTotals (rows : List S) (f g : S → Int)
    (ge : ∀ s ∈ rows, g s ≤ f s) :
    total rows f = total rows g ↔ ∀ s ∈ rows, f s = g s := by
  induction rows with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [List.forall_mem_cons] at ge
    have lower : total xs g ≤ total xs f := by
      exact leTotals xs f g ge.2
    have p := ih ge.2
    have q := ge.1
    change f x + total xs f = g x + total xs g ↔ _
    rw [List.forall_mem_cons, ←p]
    omega

theorem zero_iff (rows : List S) (v : S → A → Int) (best : S → A) (baseline : A)
    (optimal : ∀ s ∈ rows, ∀ a, v s a ≤ v s (best s)) :
    total rows (fun s => v s (best s)) = total rows (fun s => v s baseline) ↔
    ∀ s ∈ rows, ∀ a, v s a ≤ v s baseline := by
  rw [equalTotals _ _ _ (fun s hs => optimal s hs baseline)]
  constructor
  · intro h s hs a
    rw [←h s hs]
    exact optimal s hs a
  · intro h s hs
    exact Int.le_antisymm (h s hs (best s)) (optimal s hs baseline)

/- Tied prior scores are enough for a contrast test at every signal. -/
theorem tied (rows : List S) (v : S → A → Int) (best : S → A) (baseline : A)
    (optimal : ∀ s ∈ rows, ∀ a, v s a ≤ v s (best s))
    (ties : ∀ a, total rows (fun s => v s a) = total rows (fun s => v s baseline)) :
    total rows (fun s => v s (best s)) = total rows (fun s => v s baseline) ↔
    ∀ s ∈ rows, ∀ a b, v s a = v s b := by
  constructor
  · intro eq s hs a b
    have tight (u : A) : v s (best s) = v s u :=
      (equalTotals rows (fun t => v t (best t)) (fun t => v t u)
        (fun t ht => optimal t ht u)).mp (eq.trans (ties u).symm) s hs
    exact (tight a).symm.trans (tight b)
  · intro h
    apply (zero_iff rows v best baseline optimal).mpr
    intro s hs a
    exact Int.le_of_eq (h s hs a baseline)

end Value
#print axioms Value.zero_iff
#print axioms Value.tied

namespace Value
/- f,g are scores and s,t the probabilities of the two proxy events.
   All four have been scaled by the same positive denominator m.
   Left side is twice the gain in units of 1/m^2. -/
theorem edge_gain (m f g s t : Int) (h : s-t = f-g) :
    s*f + (m-s)*g + t*g + (m-t)*f - m*(f+g) = (f-g)*(f-g) := by
  have hx : s = t + (f-g) := by omega
  rw [hx]
  grind

theorem positive (m f g s t : Int) (h : s-t = f-g) :
    0 < s*f + (m-s)*g + t*g + (m-t)*f - m*(f+g) ↔ f ≠ g := by
  rw [edge_gain m f g s t h]
  constructor
  · intro ht he
    rw [he] at ht
    simp at ht
  · intro hn
    by_cases p : g < f
    · exact Int.mul_pos (by omega) (by omega)
    have := Int.mul_pos (show 0 < g-f by omega) (show 0 < g-f by omega)
    grind
end Value

#print axioms Value.edge_gain
#print axioms Value.positive
