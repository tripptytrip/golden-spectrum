import Std

namespace Delayed

/- The value of a terminal history includes its probability, scaled by a
   common denominator, relative to the optimal blind action. It may be negative. -/
variable {P A : Type} [DecidableEq A]

def subtotal (paths : List P) (tag : P → A) (v : P → Int) (a : A) : Int :=
  (paths.map fun p => if tag p = a then v p else 0).sum

private theorem one (s : List A) (nd : s.Nodup) (label : A) (x : Int) :
    (s.map (fun a => if label = a then x else 0)).sum =
        if label ∈ s then x else 0 := by
  induction s with
  | nil => simp
  | cons a s ih =>
    rw [List.nodup_cons] at nd
    by_cases h : label = a
    · subst label
      simp [ih nd.2,nd.1]
    · simp [ih nd.2,h]

omit [DecidableEq A] in
private theorem add (s : List A) (f g : A → Int) :
    (s.map fun a => f a + g a).sum = (s.map f).sum + (s.map g).sum := by
  induction s with
  | nil => simp
  | cons a s ih =>
    simp only [List.map_cons,List.sum_cons,ih]
    omega

theorem partition (s : List A) (nd : s.Nodup) (paths : List P)
    (tag : P → A) (v : P → Int) (complete : ∀ p ∈ paths, tag p ∈ s) :
    (s.map (subtotal paths tag v)).sum = (paths.map v).sum := by
  induction paths with
  | nil =>
    change (s.map fun _ => (0:Int)).sum = 0
    clear complete nd
    induction s with
    | nil => rfl
    | cons a s ih => simp [ih]
  | cons p ps ih =>
    rw [List.forall_mem_cons] at complete
    have h : subtotal (p::ps) tag v =
        fun a => (if tag p = a then v p else 0) + subtotal ps tag v a := by
      funext a
      simp [subtotal]
    rw [h,add s (fun a => if tag p = a then v p else 0) (subtotal ps tag v)]
    rw [one s nd, ite_eq_left complete.1, ih complete.2]
    simp

omit [DecidableEq A] in
theorem budget (s : List A) (f : A → Int) (cap : Int) (h : ∀ a ∈ s, f a ≤ cap) :
    (s.map f).sum ≤ (s.length:Int)*cap := by
  induction s with
  | nil => simp
  | cons a s ih =>
    rw [List.forall_mem_cons] at h
    simp only [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_add,Int.natCast_one,
      Int.add_mul,Int.one_mul]
    have := ih h.2
    have := h.1
    omega

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _+1 => 0
  | n+1,k+1 => choose n k + choose n (k+1)

/- Each tag denotes a size-h set containing the first button. If observations
   are fixed in advance, a policy restricted to a given set can be simulated
   with just that set, reverting to the blind action at the first unavailable test.
   The probability argument supplies fixed and the count of sets. -/
theorem adaptive_bound (n h : Nat) (s : List A) (nd : s.Nodup)
    (card : s.length = choose (n-1) (h-1))
    (paths : List P) (tag : P → A) (v : P → Int) (complete : ∀ p ∈ paths, tag p ∈ s)
    (cap : Int) (fixed : ∀ a ∈ s, subtotal paths tag v a ≤ cap) :
    (paths.map v).sum ≤ (choose (n-1) (h-1):Int)*cap := by
  rw [← partition s nd paths tag v complete,← card]
  exact budget s _ cap fixed

theorem relu_contrast (x b : Int) :
    max 0 (b+x) + max 0 (b-x) - 2 * max 0 b =
        max 0 (max x (-x) - max b (-b)) := by
  omega

theorem attention (q a b : Int) (hq : 1 < q) (h : b < a) :
    a + (q-1)*b < q*a := by
  have t := Int.mul_pos (show 0 < q-1 by omega) (show 0 < a-b by omega)
  rw [Int.mul_sub,Int.sub_mul,Int.sub_mul] at t
  simp only [Int.one_mul] at t
  rw [Int.sub_mul,Int.one_mul]
  omega

omit [DecidableEq A] in
theorem tight (s : List A) (f : A → Int) (cap : Int) (h : ∀ a ∈ s, f a ≤ cap) :
    (s.map f).sum = (s.length:Int)*cap ↔ ∀ a ∈ s, f a = cap := by
  induction s with
  | nil => simp
  | cons a s ih =>
    rw [List.forall_mem_cons] at h
    rw [List.forall_mem_cons, ← ih h.2]
    simp only [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_add,Int.natCast_one,
      Int.add_mul,Int.one_mul]
    have := budget s f cap h.2
    have := h.1
    omega
end Delayed

#print axioms Delayed.partition
#print axioms Delayed.budget
#print axioms Delayed.adaptive_bound
#print axioms Delayed.relu_contrast
#print axioms Delayed.attention
#print axioms Delayed.tight
