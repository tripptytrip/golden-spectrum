import Weights

/-! A clean graph of signed observations. The graph may branch, have cycles
    or include comparisons which do not establish any relation. -/
namespace Compose
namespace Graph

variable {V : Type}

def hard (z : Int) : S := if z > 0 then plus else if z < 0 then minus else zero

def valid (q z : Int) (active : Bool) : Prop :=
  if active then (if q = 1 then z > 0 else z < 0) else z = 0

theorem combine (q x y : Int) (a b : Bool)
    (hx : valid q x a) (hy : valid q y b) : valid q (x + y) (a || b) := by
  by_cases h : q = 1 <;> cases a <;> cases b <;> simp [valid,h] at * <;> omega

theorem receive (q x : Int) (a : Bool) (hq : q = 1 ∨ q = -1) (hx : valid q x a) :
    value (hard x) = if a then q else 0 := by
  rcases hq with hq | hq <;> subst q <;> cases a <;> simp [valid] at hx
  · rw [hx]; rfl
  · rw [show hard x = plus from by simp [hard,hx]]; rfl
  · rw [hx]; rfl
  · have hh : ¬x > 0 := by omega
    rw [show hard x = minus from by simp [hard,hh,hx]]; rfl

def allowed (e : Letter) : Bool := polarity e != 0

def reachable (start : V → Bool) (ins : V → List (V × Letter)) : Nat → V → Bool
  | 0,v => start v
  | n+1,v => reachable start ins n v ||
      (ins v).any (fun z => allowed z.2 && reachable start ins n z.1)

def state (start : V → Bool) (ins : V → List (V × Letter)) : Nat → V → S
  | 0,v => if start v then plus else zero
  | n+1,v => hard (value (state start ins n v) +
      ((ins v).map (fun z => value (trained z.2 (state start ins n z.1)))).sum)

theorem support (q : Int) (l : List (V × Letter))
    (p : V → Int) (y : V → S) (r : V → Bool)
    (hq : q = 1 ∨ q = -1)
    (h : ∀ z ∈ l, polarity z.2 = 0 ∨ polarity z.2 * p z.1 = q)
    (ih : ∀ v, value (y v) = if r v then p v else 0) :
    valid q ((l.map (fun z => value (trained z.2 (y z.1)))).sum)
        (l.any (fun z => allowed z.2 && r z.1)) := by
  induction l with
  | nil => rfl
  | cons z tail step =>
    rw [List.map_cons,List.sum_cons,List.any_cons]
    apply combine
    · rw [learned,signedStep,ih]
      by_cases hz : polarity z.2 = 0
      · simp [allowed,valid,hz]
      · have he := (h z (List.mem_cons_self)).resolve_left hz
        cases hr : r z.1 <;> rcases hq with eq | eq <;> simp [allowed,valid,hz,he,eq]
    · exact step (fun t ht => h t (List.mem_cons_of_mem z ht))

theorem propagation (start : V → Bool) (ins : V → List (V × Letter))
    (p : V → Int) (hp : ∀ v, p v = 1 ∨ p v = -1)
    (initial : ∀ v, start v = true → p v = 1)
    (consistent : ∀ v, ∀ z ∈ ins v, polarity z.2 = 0 ∨ polarity z.2 * p z.1 = p v)
    (n : Nat) (v : V) :
    value (state start ins n v) = if reachable start ins n v then p v else 0 := by
  induction n generalizing v with
  | zero =>
    rw [state,reachable]
    cases h : start v
    · rfl
    · rw [initial v h]; rfl
  | succ n ih =>
    rw [state,reachable]
    apply receive _ _ _ (hp v)
    apply combine
    · rw [ih]
      cases h : reachable start ins n v <;> rcases hp v with e | e <;> simp [valid,e]
    · exact support _ (ins v) p (state start ins n) (reachable start ins n) (hp v)
          (consistent v) ih

end Graph
end Compose

#print axioms Compose.Graph.propagation
