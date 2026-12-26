import Std

namespace Split

/- Integer sums, with no normalising denominators. A bit of the frequency
   specifies the sum (false) or difference (true) of the two slices. -/
def Cube : Nat → Type
| 0 => Unit
| n+1 => Bool × Cube n

def zero : (n : Nat) → Cube n
| 0 => ()
| n+1 => (false,zero n)

def coef : (n : Nat) → (Cube n → Int) → Cube n → Int
| 0, f, _ => f ()
| n+1, f, (s,t) =>
    coef n (fun x => f (false,x)) t +
    (if s then -coef n (fun x => f (true,x)) t else coef n (fun x => f (true,x)) t)

theorem injective (n : Nat) (f g : Cube n → Int)
    (h : ∀ u, coef n f u = coef n g u) : ∀ x, f x = g x := by
  induction n with
  | zero =>
    intro x
    cases x
    exact h ()
  | succ n ih =>
    have pieces (b : Bool) : ∀ u, coef n (fun x => f (b,x)) u =
        coef n (fun x => g (b,x)) u := by
      intro u
      have plus := h (false,u)
      have minus := h (true,u)
      simp [coef] at plus minus
      cases b <;> omega
    rintro ⟨b,x⟩
    exact ih _ _ (pieces b) x

theorem flat (n : Nat) (f : Cube n → Int) :
    (∀ u, u ≠ zero n → coef n f u = 0) ↔ ∀ x, f x = f (zero n) := by
  induction n with
  | zero => simp [zero, Cube]
  | succ n ih =>
    let a : Cube n → Int := fun x => f (false,x)
    let b : Cube n → Int := fun x => f (true,x)
    constructor
    · intro h
      have equal : ∀ t, coef n a t = coef n b t := by
        intro t
        have p := h (true,t) (by intro he; have e : true = false := congrArg (@Prod.fst Bool (Cube n)) he; cases e)
        simp [coef] at p
        change coef n a t + -coef n b t = 0 at p
        omega
      have same := injective n a b equal
      have con : ∀ x, a x = a (zero n) := by
        apply (ih a).mp
        intro t ht
        have p := h (false,t) (by intro he; exact ht (congrArg (@Prod.snd Bool (Cube n)) he))
        simp only [coef, Bool.false_eq_true, ite_false] at p
        change coef n a t + coef n b t = 0 at p
        rw [←equal t] at p
        omega
      rintro ⟨s,t⟩
      cases s
      · exact con t
      · exact (same t).symm.trans (con t)
    · intro h
      have eq : a = b := funext fun t => (h (false,t)).trans (h (true,t)).symm
      have vanish := (ih a).mpr (fun t => h (false,t))
      rintro ⟨s,t⟩ hu
      cases s
      · have ht : t ≠ zero n := by intro e; apply hu; rw [e]; rfl
        change coef n a t + coef n b t = 0
        rw [←eq,vanish t ht]
        rfl
      · change coef n a t + -coef n b t = 0
        rw [←eq]; omega

theorem pivotal (other x y : Bool) :
    ((if other || x then (1:Int) else 0) - (if other || y then 1 else 0)) =
    ((if !other && x then 1 else 0) - (if !other && y then 1 else 0)) := by
  cases other <;> cases x <;> cases y <;> decide

theorem sub (n : Nat) (f g : Cube n → Int) (s : Cube n) :
    coef n (fun x => f x - g x) s = coef n f s - coef n g s := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨b,t⟩ := s
    cases b <;> simp only [coef, Bool.false_eq_true, ite_true, ite_false] <;>
      rw [ih (fun x => f (false,x)) (fun x => g (false,x)),
          ih (fun x => f (true,x)) (fun x => g (true,x))] <;> omega

/- Place the chosen link first in the coordinate order. -/
theorem recover (n : Nat) (hit sole : Cube (n+1) → Int)
    (h : ∀ t : Cube n, hit (false,t) - hit (true,t) = sole (false,t) - sole (true,t))
    (s : Cube n) : coef (n+1) hit (true,s) = coef (n+1) sole (true,s) := by
  have e := congrArg (fun f => coef n f s) (funext h)
  change coef n (fun t => hit (false,t) - hit (true,t)) s =
    coef n (fun t => sole (false,t) - sole (true,t)) s at e
  rw [sub n (fun t => hit (false,t)) (fun t => hit (true,t)),
      sub n (fun t => sole (false,t)) (fun t => sole (true,t))] at e
  simp only [coef, ite_true]
  omega

end Split
#print axioms Split.injective
#print axioms Split.flat
#print axioms Split.pivotal
#print axioms Split.sub
#print axioms Split.recover
