import Std

/-! GS78. Abstract decision trees, the fitted integer weights and the order of evidence.
The front end that enumerates possible worlds and the fitting procedure are outside this file. -/
namespace Golden.Transfer

inductive Game where
  | done
  | ask (mass : Nat) (no yes : Game)
  | choose (left right : Game)

-- All attainable aggregate costs. A choice means the reader picks one policy.
-- An answer branch is different: we must serve both populations.
inductive Pays : Game → Int → Prop where
  | done : Pays .done 0
  | ask {a b x y} (m : Nat) : Pays a x → Pays b y → Pays (.ask m a b) (m + x + y)
  | left {a x} (b : Game) : Pays a x → Pays (.choose a b) x
  | right {b y} (a : Game) : Pays b y → Pays (.choose a b) y

-- [-1] on mass, [+1] on each branch, zero on the other input features.
def score : Game → Int
  | .done => 0
  | .ask m a b => -(m : Int) + score a + score b
  | .choose a b => max (score a) (score b)

theorem attainable (p : Game) : Pays p (-score p) := by
  induction p with
  | done => exact Pays.done
  | ask m a b ha hb =>
    have h := Pays.ask m ha hb
    have e : -score (.ask m a b) = (m : Int) + -score a + -score b := by
      simp only [score]
      omega
    rw [e]
    exact h
  | choose a b ha hb =>
    simp only [score]
    by_cases h : score a ≤ score b
    · rw [Int.max_eq_right h]
      exact Pays.right a hb
    · rw [Int.max_eq_left (by omega : score b ≤ score a)]
      exact Pays.left b ha

theorem lower {p : Game} {c : Int} (h : Pays p c) : -score p ≤ c := by
  induction h with
  | done => simp [score]
  | ask m ha hb ia ib => simp only [score]; omega
  | left b ha ia => simp only [score]; omega
  | right a hb ib => simp only [score]; omega

abbrev Comparison := Game × Game
-- A candidate can achieve a cost at most that of every policy using its rival.
def wins (x : Comparison) : Prop :=
  ∃ v, Pays x.1 v ∧ ∀ y, Pays x.2 y → v ≤ y

def margin (x : Comparison) : Int := -score x.1 + score x.2

theorem margin_iff (x : Comparison) : margin x ≤ 0 ↔ wins x := by
  unfold wins margin
  constructor
  · intro h
    refine ⟨_, attainable x.1, ?_⟩
    intro y e
    have u := lower e
    omega
  · rintro ⟨v, hv, h⟩
    have a := lower hv
    have b := h _ (attainable x.2)
    omega

-- A nonempty list of (candidate, rival) pairs over all possible tables and rivals.
structure Test where
  first : Comparison
  rest : List Comparison

def headScore (t : Test) : Int :=
  -(t.rest.foldr (fun x z => max (margin x) z) (margin t.first))

theorem pool_iff (a : Comparison) (l : List Comparison) :
    l.foldr (fun x z => max (margin x) z) (margin a) ≤ 0 ↔
    wins a ∧ ∀ x ∈ l, wins x := by
  induction l with
  | nil => simp [margin_iff]
  | cons b l ih =>
    simp only [List.foldr_cons, Int.max_le, margin_iff, ih, List.forall_mem_cons]
    exact ⟨fun ⟨b1,a1,u⟩ => ⟨a1,b1,u⟩, fun ⟨a1,b1,u⟩ => ⟨b1,a1,u⟩⟩

def safe (t : Test) : Prop := wins t.first ∧ ∀ x ∈ t.rest, wins x

theorem accept_iff (t : Test) : 0 ≤ headScore t ↔ safe t := by
  unfold headScore safe
  rw [← pool_iff]
  omega

abbrev Level := List Test

def ready (l : Level) : Bool := l.any (fun t => decide (0 ≤ headScore t))

theorem ready_iff (l : Level) : ready l = true ↔ ∃ t ∈ l, safe t := by
  simp [ready, List.any_eq_true, accept_iff]

-- Count how many insufficient levels precede the first acceptable one.
def skipped : List Level → Nat
  | [] => 0
  | l :: ls => if ready l then 0 else 1 + skipped ls

theorem first_sufficient (earlier : List Level) (l : Level) (later : List Level)
    (no : ∀ k ∈ earlier, ¬∃ t ∈ k, safe t) (yes : ∃ t ∈ l, safe t) :
    skipped (earlier ++ l :: later) = earlier.length := by
  induction earlier with
  | nil => simp [skipped, (ready_iff l).mpr yes]
  | cons k ks ih =>
    have bad : ready k ≠ true := fun h => no k (by simp) ((ready_iff k).mp h)
    have hs := ih (fun i hi => no i (by simp [hi]))
    rw [List.cons_append, skipped, ite_eq_right bad, List.length_cons]
    omega

end Golden.Transfer

#print axioms Golden.Transfer.attainable
#print axioms Golden.Transfer.lower
#print axioms Golden.Transfer.margin_iff
#print axioms Golden.Transfer.pool_iff
#print axioms Golden.Transfer.accept_iff
#print axioms Golden.Transfer.ready_iff
#print axioms Golden.Transfer.first_sufficient
