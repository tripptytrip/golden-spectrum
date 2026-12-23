import Std

/-! GS79. Arithmetic of the two fitted filters, greedy representatives,
    and the obstruction for any selector restricted to identical inputs. -/
namespace Golden.Selection

def response (k z : Int) : Int :=
  max 0 (max (-3*z-k) (3*z-k))

theorem fires (k z : Int) :
    0 < response k z ↔ 3*z > k ∨ -3*z > k := by
  unfold response
  omega

-- The clean product sum is the core sum plus a signed residual bounded by c.
theorem classify {m c core residual : Int} (h : 2*c < m)
    (lo : -c ≤ residual) (hi : residual ≤ c)
    (terms : core = 0 ∨ core = m ∨ core = -m) :
    0 < response (m+c) (core+residual) ↔ core ≠ 0 := by
  rw [fires]
  omega

theorem sharp {m c : Int} (h : m = 2*c) (hc : 0 ≤ c) :
    response (m+c) (m-c) = 0 ∧ response (m+c) c = 0 := by
  unfold response
  omega

variable {α β : Type}

-- New representatives are kept in reverse order for constant-time insertion.
def pick (related : α → α → Bool) (reps : List α) : List α → List α
  | [] => reps
  | x :: xs =>
    if reps.any (related x) then pick related reps xs
    else pick related (x :: reps) xs

theorem found (related : α → α → Bool) (label : α → β)
    (exactEdge : ∀ x y, related x y = true ↔ label x = label y)
    (reps : List α) (x : α) :
    reps.any (related x) = true ↔ label x ∈ reps.map label := by
  simp only [List.any_eq_true, List.mem_map, exactEdge]
  constructor
  · rintro ⟨y, hy, eq⟩
    exact ⟨y, hy, eq.symm⟩
  · rintro ⟨y, hy, eq⟩
    exact ⟨y, hy, eq.symm⟩

theorem representatives (related : α → α → Bool) (label : α → β)
    (exactEdge : ∀ x y, related x y = true ↔ label x = label y)
    (reps xs : List α) (start : (reps.map label).Nodup) :
    ((pick related reps xs).map label).Nodup ∧
    (∀ b, b ∈ (pick related reps xs).map label ↔
      b ∈ reps.map label ∨ b ∈ xs.map label) ∧
    (∀ y, y ∈ pick related reps xs → y ∈ reps ∨ y ∈ xs) := by
  induction xs generalizing reps with
  | nil => simp [pick, start]
  | cons x xs ih =>
    rw [pick]
    split
    · next h =>
      have same := (found related label exactEdge reps x).mp h
      obtain ⟨nd, mem, sub⟩ := ih reps start
      refine ⟨nd, ?_, ?_⟩
      · intro b
        rw [mem, List.map_cons, List.mem_cons]
        constructor
        · rintro (u|v)
          · exact Or.inl u
          · exact Or.inr (Or.inr v)
        · rintro (u|eq|v)
          · exact Or.inl u
          · exact Or.inl (eq.symm ▸ same)
          · exact Or.inr v
      · intro y hy
        rw [List.mem_cons]
        have := sub y hy
        grind
    · next h =>
      have fresh : label x ∉ reps.map label := fun hx =>
        h ((found related label exactEdge reps x).mpr hx)
      obtain ⟨nd, mem, sub⟩ := ih (x :: reps) (by simp only [List.map_cons, List.nodup_cons]; exact ⟨fresh,start⟩)
      refine ⟨nd, ?_, ?_⟩
      · intro b
        simp only [mem, List.map_cons, List.mem_cons]
        grind
      · intro y hy
        have hsub := sub y hy
        simp only [List.mem_cons] at hsub ⊢
        grind

theorem oneBit {m c e : Int} (hm : 2*c < m) (l : -c ≤ e) (u : e ≤ c) :
    0 < m + e ∧ -m + e < 0 ∧ (m + e) - (-m + e) = 2*m := by
  omega

theorem noSelector {V G : Type} {v w : V} (same : v = w)
    (left right : G → Prop) (disjoint : ∀ g, left g → ¬ right g)
    (select : V → G) : ¬ (left (select v) ∧ right (select w)) := by
  subst w
  exact fun h => disjoint _ h.1 h.2

-- An affine function mapping every corner of a square into {0,1}
-- must be constant in at least one direction.
theorem square {x a b : Int} (p : x = 0 ∨ x = 1)
    (q : x+a = 0 ∨ x+a = 1) (r : x+b = 0 ∨ x+b = 1)
    (s : x+a+b = 0 ∨ x+a+b = 1) : a = 0 ∨ b = 0 := by
  omega

-- The sum of the possible residual positive masses over exceptional cells.
def residualCap (n : Nat) := if n = 0 then 0 else n + 1

theorem residualBound (ns : List Nat) : (ns.map residualCap).sum ≤ 2 * ns.sum := by
  induction ns with
  | nil => simp
  | cons n ns ih =>
    simp only [List.map_cons, List.sum_cons, residualCap]
    split <;> omega

theorem noThree (a b c : Bool) (ab : a ≠ b) (ac : a ≠ c) : b = c := by
  cases a <;> cases b <;> cases c <;> simp_all

end Golden.Selection

#print axioms Golden.Selection.fires
#print axioms Golden.Selection.classify
#print axioms Golden.Selection.sharp
#print axioms Golden.Selection.found
#print axioms Golden.Selection.representatives
#print axioms Golden.Selection.oneBit
#print axioms Golden.Selection.noSelector
#print axioms Golden.Selection.square
#print axioms Golden.Selection.residualBound
#print axioms Golden.Selection.noThree
