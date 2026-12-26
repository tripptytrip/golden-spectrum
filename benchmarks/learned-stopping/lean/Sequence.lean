import Std

namespace Sequence

/- Four equiprobable replies. This quantity is 16 times the conditional
   variance of an integer-valued function with values a,b,c,d. -/
def spread (a b c d : Int) :=
  4 * (a*a + b*b + c*c + d*d) - (a+b+c+d)*(a+b+c+d)

theorem irrelevant (a : Int) : spread a a a a = 0 := by
  unfold spread
  grind

theorem visited (a b : Int) (ha : a*a=1) (hb : b*b=1) :
    spread a (-a) b (-b) = 16 := by
  unfold spread
  grind

/- An entry is the vector of target signs in the four-colour fibre.
   A visited fibre has opposite signs for each branch after relabelling. -/
inductive Fibre where
  | skip (a : Int)
  | hit (a b : Int) (ha : a*a=1) (hb : b*b=1)

def variation : Fibre → Int
  | .skip a => spread a a a a
  | .hit a b _ _ => spread a (-a) b (-b)

def visits : Fibre → Int
  | .skip _ => 0
  | .hit .. => 1

theorem influence (fs : List Fibre) :
    (fs.map variation).sum = 16 * (fs.map visits).sum := by
  induction fs with
  | nil => simp
  | cons f fs ih =>
    simp only [List.map_cons,List.sum_cons,ih,Int.mul_add]
    cases f with
    | skip a => simp [variation,visits,irrelevant]
    | hit a b ha hb => simp [variation,visits,visited a b ha hb]

/- Each row specifies the fibres over other colours for one unread
   button. The right side counts all remaining visits with multiplicity. -/
theorem length_sum (rows : List (List Fibre)) :
    (rows.map fun fs => (fs.map variation).sum).sum =
    16 * (rows.map fun fs => (fs.map visits).sum).sum := by
  induction rows with
  | nil => simp
  | cons fs rows ih =>
    simp only [List.map_cons,List.sum_cons]
    rw [ih, influence, Int.mul_add]

/- Integer scaling. A correct answer is worth twenty, a reading costs one.
   The fair-guess bound applies after averaging within an incomplete history. -/
theorem advantage (d t : Int) (depth : d < 10) (ht : 0 ≤ t)
    (complete : Bool) (coverage : complete = true → d ≤ t) :
    (if complete then 20 else 10) - t ≤ 20 - d ∧
    ((if complete then 20 else 10) - t = 20 - d ↔ complete = true ∧ t = d) := by
  cases complete <;> simp_all <;> omega

theorem sum_bound {α : Type} (s : List α) (trial ideal : α → Int)
    (h : ∀ a ∈ s, trial a ≤ ideal a) :
    (s.map trial).sum ≤ (s.map ideal).sum := by
  induction s with
  | nil => simp
  | cons a s ih =>
    rw [List.forall_mem_cons] at h
    simp only [List.map_cons,List.sum_cons]
    exact Int.add_le_add h.1 (ih h.2)

/- Squared coordinates share any integer denominator u.
   The strict gap is equivalent to 5/8 < (4/5)^2. -/
theorem rms_gap (u z : Int) (hu : 0 < u) (hz : 8*(z*z) ≤ 5*(u*u)) :
    5*z < 4*u := by
  apply Int.lt_of_not_ge
  intro h
  have t := Int.mul_nonneg (show 0 ≤ 5*z-4*u by omega) (show 0 ≤ 5*z+4*u by omega)
  have p := Int.mul_pos hu hu
  grind

theorem next_wins (u act guess : Int) (hu : 0 < u)
    (a : 586*u ≤ 100*act) (g : 10*guess ≤ 7*u) : guess < act := by omega

theorem stop_wins (u act guess : Int) (hu : 0 < u)
    (a : 100*act ≤ 207*u) (g : 10*guess ≥ 54*u) : act < guess := by omega

theorem rank (a b x y : Int) (slope : 0 < a) (gap : y < x) :
    a*y+b < a*x+b := by
  have t := Int.mul_pos slope (show 0 < x-y by omega)
  rw [Int.mul_sub] at t
  omega

/- At most one correct guess on a disagreement and two on an agreement. -/
theorem indistinguishable (n disagreements wins : Int) (rate : 4*disagreements=n)
    (pair : wins ≤ disagreements + 2*(n-disagreements)) : 8*wins ≤ 7*(2*n) := by
  omega
end Sequence

#print axioms Sequence.irrelevant
#print axioms Sequence.visited
#print axioms Sequence.influence
#print axioms Sequence.length_sum
#print axioms Sequence.advantage
#print axioms Sequence.sum_bound
#print axioms Sequence.rms_gap
#print axioms Sequence.next_wins
#print axioms Sequence.stop_wins
#print axioms Sequence.rank
#print axioms Sequence.indistinguishable
