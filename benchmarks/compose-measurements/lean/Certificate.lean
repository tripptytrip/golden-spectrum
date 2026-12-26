import Std

/-! The 44 endpoint tests. Words in this file are stored in reverse order
    so the most recently processed input is at the head of the list. -/
namespace Compose

abbrev S := Fin 3
abbrev I := Fin 14
def plus : S := 0
def minus : S := 1
def zero : S := 2

inductive Letter
  | A
  | B
  | C (i : I)
  deriving Repr, DecidableEq
open Letter
abbrev Word := List Letter
abbrev Machine := Letter → S → S

def flip (s : S) : S := if s = plus then minus else if s = minus then plus else zero

def law : Machine
  | A, s => s
  | B, s => flip s
  | C _, _ => zero

def run (m : Machine) : Word → S
  | [] => plus
  | a :: xs => m a (run m xs)

def Pass (ts : List Word) (m : Machine) : Prop :=
  ∀ w ∈ ts, run m w = run law w

def Certifies (ts : List Word) : Prop :=
  ∀ m, Pass ts m → ∀ w, run m w = run law w

def keepTest : Word := [B,A,B,B,B]
def flipTest : Word := [B,A,B,A,B,A]
def eraseTest (i : I) : Word := [B,A,C i]
def checks (i : I) : List Word := [eraseTest i, [C i,B], [C i,C i]]
def suite : List Word := keepTest :: flipTest :: (List.ofFn (fun i : I => i)).flatMap checks

theorem count_suite : suite.length = 44 := by decide

def tab (a b c x : S) : S := if x = plus then a else if x = minus then b else c

theorem tabulate (f : S → S) :
    f = tab (f plus) (f minus) (f zero) := by
  funext s
  match s with
  | ⟨0, _⟩ => rfl
  | ⟨1, _⟩ => rfl
  | ⟨2, _⟩ => rfl

def pureChecks (a b : S → S) (z : S) : Prop :=
  b (a (b (b (b plus)))) = plus ∧
  b (a (b (a (b (a plus))))) = minus ∧ b (a z) = zero

instance (a b : S → S) (z : S) : Decidable (pureChecks a b z) := by
  unfold pureChecks
  infer_instance

set_option maxHeartbeats 4000000 in
theorem core : ∀ a b c d e f z : S,
    pureChecks (tab a b c) (tab d e f) z →
    a = plus ∧ b = minus ∧ c = zero ∧ d = minus ∧ e = plus ∧ f = zero := by
  decide

theorem pure_eq (m : Machine) (h : Pass suite m) :
    m A = id ∧ m B = flip := by
  have h₁ := h keepTest (by simp [suite])
  have h₂ := h flipTest (by simp [suite])
  have h₃ := h (eraseTest 0) (by
    simp only [suite, List.mem_cons, List.mem_flatMap]
    exact Or.inr (Or.inr ⟨0, List.mem_ofFn.mpr ⟨0, rfl⟩, by simp [checks]⟩))
  have ha := tabulate (m A)
  have hb := tabulate (m B)
  have hc : pureChecks (tab (m A plus) (m A minus) (m A zero))
      (tab (m B plus) (m B minus) (m B zero)) (m (C 0) plus) := by
    rw [←ha, ←hb]
    exact ⟨h₁,h₂,h₃⟩
  obtain ⟨h1,h2,h3,h4,h5,h6⟩ := core _ _ _ _ _ _ _ hc
  rw [h1,h2,h3] at ha
  rw [h4,h5,h6] at hb
  constructor
  · rw [ha]
    exact (tabulate id).symm
  · rw [hb]
    exact (tabulate flip).symm

theorem good (m : Machine) (h : Pass suite m) : m = law := by
  obtain ⟨ha,hb⟩ := pure_eq m h
  funext a
  cases a with
  | A => exact ha
  | B => exact hb
  | C i =>
    have ok : ∀ w ∈ checks i, run m w = run law w := by
      intro w hw
      apply h
      simp only [suite, List.mem_cons, List.mem_flatMap]
      exact Or.inr (Or.inr ⟨i, List.mem_ofFn.mpr ⟨i, rfl⟩, hw⟩)
    have e1 : m B (m A (m (C i) plus)) = zero := ok (eraseTest i) (by simp [checks])
    have e2 : m (C i) (m B plus) = zero := ok [C i,B] (by simp [checks])
    have e3 : m (C i) (m (C i) plus) = zero := ok [C i,C i] (by simp [checks])
    rw [ha,hb] at e1
    have e : m (C i) plus = zero :=
      (show ∀ v : S, flip v = zero → v = zero from by decide) _ e1
    rw [hb] at e2
    change m (C i) minus = zero at e2
    rw [e] at e3
    have tbl := tabulate (m (C i))
    rw [e,e2,e3] at tbl
    rw [tbl]
    exact (tabulate (law (C i))).symm

theorem sufficient : Certifies suite := by
  intro m h w
  rw [good m h]

/- A lower bound by distinguishing the rule from alternatives with a single
   changed entry in one mixed column, and from two additional alternatives. -/

def bucket : Word → Option I
  | [] => none
  | C i :: _ => some i
  | _ :: w => bucket w

def fault (i : I) (old new : S) : Machine
  | C j, s => if j = i ∧ s = old then new else zero
  | a, s => law a s

def force (r : S) : Machine
  | C _, _ => zero
  | _, s => if s = zero then zero else r

def diff (m : Machine) (w : Word) : Nat :=
  if run m w = run law w then 0 else 1

def bit (s : S) : Nat := if s = zero then 0 else 1

-- Five copies of the machine, in parallel with the reference state.
def inv (s u v x y z : S) : Bool :=
  if s != zero then u == s && v == s && x == s && y == s && z == s
  else decide (bit u + bit v + bit x + bit y ≤ 1) ||
    (z == zero && ((x == zero && y == zero && flip u == v) ||
      (u == zero && v == zero && flip x == y)))

def change (s old new : S) : S := if s = old then new else zero

set_option maxHeartbeats 4000000 in
theorem inv_flip : ∀ s u v x y z : S, inv s u v x y z = true →
    inv (flip s) (flip u) (flip v) (flip x) (flip y) (flip z) = true := by decide

set_option maxHeartbeats 4000000 in
theorem inv_c : ∀ s u v x y z : S, inv s u v x y z = true →
    inv zero (change u plus plus) (change v plus minus)
      (change x minus plus) (change y minus minus) (change z zero plus) = true := by decide

set_option maxHeartbeats 4000000 in
theorem inv_limit : ∀ s u v x y z : S, inv s u v x y z = true →
    (if u = s then 0 else 1) + (if v = s then 0 else 1) +
    (if x = s then 0 else 1) + (if y = s then 0 else 1) +
    (if z = s then 0 else 1) ≤ 2 := by decide

theorem invariant (i : I) (w : Word) :
    inv (run law w) (run (fault i plus plus) w) (run (fault i plus minus) w)
      (run (fault i minus plus) w) (run (fault i minus minus) w) (run (fault i zero plus) w) = true := by
  induction w with
  | nil => rfl
  | cons c rest ih =>
    cases c with
    | A => exact ih
    | B => exact inv_flip _ _ _ _ _ _ ih
    | C j =>
      by_cases e : j = i
      · subst j
        simp only [run, law, fault, true_and]
        exact inv_c _ _ _ _ _ _ ih
      · simp only [run, law, fault, e, false_and, ite_false]
        rfl

theorem fault_else (i : I) (a b : S) (w : Word) (h : bucket w ≠ some i) :
    run (fault i a b) w = run law w := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    cases x with
    | A => exact ih h
    | B => exact congrArg flip (ih h)
    | C j =>
      have ne : j ≠ i := fun e => h (congrArg some e)
      simp [run,law,fault,ne]

theorem cap (i : I) (w : Word) :
    diff (fault i plus plus) w + diff (fault i plus minus) w +
    diff (fault i minus plus) w + diff (fault i minus minus) w +
    diff (fault i zero plus) w ≤ 2 * (if bucket w = some i then 1 else 0) := by
  by_cases h : bucket w = some i
  · rw [ite_eq_left h]
    exact inv_limit _ _ _ _ _ _ (invariant i w)
  · simp [diff,h,fault_else i _ _ w h]

theorem blank (w : Word) (h : bucket w ≠ none) :
    run law w = zero ∧ run (force plus) w = zero ∧ run (force minus) w = zero := by
  induction w with
  | nil => exact absurd rfl h
  | cons a rest ih =>
    cases a with
    | C => exact ⟨rfl,rfl,rfl⟩
    | A | B =>
      obtain ⟨e,f,g⟩ := ih h
      simp only [run,law,force,e,f,g,ite_true]
      decide

theorem pure_cap (w : Word) : diff (force plus) w + diff (force minus) w ≤
    (if bucket w = none then 1 else 0) := by
  by_cases h : bucket w = none
  · rw [ite_eq_left h]
    have live : run law w ≠ zero := by
      induction w with
      | nil => decide
      | cons a rest ih =>
        cases a with
        | C => contradiction
        | A => exact ih h
        | B => exact (show ∀ s : S, s ≠ zero → flip s ≠ zero from by decide) _ (ih h)
    cases w with
    | nil => decide
    | cons a rest =>
      have ff (b : S) (hb : b ≠ zero) (l : Word) (hl : bucket l = none) : run (force b) l ≠ zero := by
        induction l with
        | nil => change plus ≠ zero; decide
        | cons x t ih =>
          cases x with
          | C => contradiction
          | A | B => simpa [run,force,ih hl] using hb
      have bound : ∀ s : S, s ≠ zero →
          (if plus = s then 0 else 1) + (if minus = s then 0 else 1) ≤ 1 := by decide
      cases a with
      | C => contradiction
      | A | B =>
        unfold diff
        simp only [run,force,ff plus (by decide) rest h, ff minus (by decide) rest h, ite_false]
        exact bound _ live
  · obtain ⟨x,y,z⟩ := blank w h
    simp [diff,x,y,z]

def misses (m : Machine) (ts : List Word) : Nat := (ts.map (diff m)).sum

def tally (k : Option I) (ts : List Word) : Nat :=
  (ts.map (fun w => if bucket w = k then 1 else 0)).sum

inductive Rival : Machine → Prop where
  | v0 (i : I) : Rival (fault i plus plus)
  | v1 (i : I) : Rival (fault i plus minus)
  | v2 (i : I) : Rival (fault i minus plus)
  | v3 (i : I) : Rival (fault i minus minus)
  | v4 (i : I) : Rival (fault i zero plus)
  | v5 : Rival (force plus)
  | v6 : Rival (force minus)

def ChecksRivals (ts : List Word) : Prop :=
  ∀ m, Rival m → Pass ts m → ∀ w, run m w = run law w

theorem need {ts : List Word} (h : ChecksRivals ts) (m : Machine) (hm : Rival m)
    (x : Word) (bad : run m x ≠ run law x) : 1 ≤ misses m ts := by
  have ok (ls : List Word) : misses m ls = 0 → Pass ls m := by
    induction ls with
    | nil => simp [Pass]
    | cons v rest ih =>
      intro he w hw
      simp [misses] at he
      rcases List.mem_cons.mp hw with rfl | hw
      · by_cases ne : run m w = run law w
        · exact ne
        · simp [diff,ne] at he
      · exact ih he.2 w hw
  have ne : misses m ts ≠ 0 := fun he => bad (h m hm (ok ts he) x)
  omega

theorem c_sum (ts : List Word) (i : I) :
    misses (fault i plus plus) ts + misses (fault i plus minus) ts +
    misses (fault i minus plus) ts + misses (fault i minus minus) ts +
    misses (fault i zero plus) ts ≤ 2 * tally (some i) ts := by
  induction ts with
  | nil => simp [misses,tally]
  | cons w rest ih =>
    have hw := cap i w
    simp only [misses,tally,List.map_cons,List.sum_cons] at ih ⊢
    omega

theorem c_need (ts : List Word) (h : ChecksRivals ts) (i : I) :
    3 ≤ tally (some i) ts := by
  have a := need h (fault i plus plus) (Rival.v0 i) [C i] (by simp [run,fault,law]; decide)
  have b := need h (fault i plus minus) (Rival.v1 i) [C i] (by simp [run,fault,law]; decide)
  have c := need h (fault i minus plus) (Rival.v2 i) [C i,B] (by simp [run,fault,law]; decide)
  have d := need h (fault i minus minus) (Rival.v3 i) [C i,B] (by simp [run,fault,law]; decide)
  have e := need h (fault i zero plus) (Rival.v4 i) [C i,C i] (by simp [run,fault,law]; decide)
  have bound := c_sum ts i
  omega

theorem p_sum (ts : List Word) :
    misses (force plus) ts + misses (force minus) ts ≤ tally none ts := by
  induction ts with
  | nil => simp [misses,tally]
  | cons w rest ih =>
    have hw := pure_cap w
    simp only [misses,tally,List.map_cons,List.sum_cons] at ih ⊢
    omega

theorem p_need (ts : List Word) (h : ChecksRivals ts) :
    2 ≤ tally none ts := by
  have a := need h (force plus) Rival.v5 [B] (by decide)
  have b := need h (force minus) Rival.v6 [A] (by decide)
  have bound := p_sum ts
  omega

def keys : List (Option I) := none :: List.ofFn (fun i : I => some i)
def cost (k : Option I) : Nat := if k.isSome then 3 else 2

theorem tally_add (ks : List (Option I)) (w : Word) (ts : List Word) :
    (ks.map (fun k => tally k (w :: ts))).sum =
      (ks.map (fun k => if bucket w = k then 1 else 0)).sum +
      (ks.map (fun k => tally k ts)).sum := by
  induction ks with
  | nil => rfl
  | cons x rest ih =>
    simp only [List.map_cons,List.sum_cons] at ih ⊢
    have eq : tally x (w::ts) = (if bucket w = x then 1 else 0) + tally x ts := by
      simp [tally]
    omega

theorem tally_eq (ts : List Word) :
    (keys.map (fun k => tally k ts)).sum = ts.length := by
  have one : ∀ v : Option I,
      (keys.map (fun k => if v = k then 1 else 0)).sum = 1 := by
    intro v
    cases v with
    | none => decide
    | some i => revert i; decide
  induction ts with
  | nil => decide
  | cons w rest ih =>
    rw [tally_add, one, ih, List.length_cons, Nat.add_comm]

theorem against_rivals (ts : List Word) (h : ChecksRivals ts) : 44 ≤ ts.length := by
  have bound (ks : List (Option I)) :
      (ks.map cost).sum ≤ (ks.map (fun k => tally k ts)).sum := by
    induction ks with
    | nil => exact Nat.le_refl _
    | cons k rest ih =>
      have hk : cost k ≤ tally k ts := by
        cases k with
        | none => exact p_need ts h
        | some i => exact c_need ts h i
      simp only [List.map_cons,List.sum_cons]
      exact Nat.add_le_add hk ih
  have all := bound keys
  rw [tally_eq, show (keys.map cost).sum = 44 from by decide] at all
  exact all

theorem necessary (ts : List Word) (h : Certifies ts) : 44 ≤ ts.length :=
  against_rivals ts (fun m _ => h m)

theorem optimum : Certifies suite ∧ suite.length = 44 ∧
    ∀ ts, Certifies ts → suite.length ≤ ts.length :=
  ⟨sufficient,count_suite,fun ts h => count_suite.symm ▸ necessary ts h⟩

end Compose

#print axioms Compose.good
#print axioms Compose.sufficient
#print axioms Compose.necessary
#print axioms Compose.optimum
