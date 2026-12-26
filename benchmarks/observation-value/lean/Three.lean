import Std

namespace Three
/- The even panel law has weights (3,1,1,1)/6, the odd law (1,1,1)/3.
   After mixing the two independent panels with weights 4/7 and 3/7,
   use integer mass out of 63 for an ordered pair of specimens. -/
def even : List (Nat × Nat) := [(0,3),(3,1),(5,1),(6,1)]
def odd : List (Nat × Nat) := [(1,1),(2,1),(4,1)]
def joint (t : List (Nat × Nat)) (k : Nat) :=
  t.flatMap fun (x,a) => t.map fun (y,b) => (x+8*y, k*a*b)
def law := joint even 1 ++ joint odd 3

def mass (f : Nat → Bool) : Nat :=
  (law.map fun (m,w) => if f m then w else 0).sum

def size (a : Nat) := ((List.range 6).map fun i => (a / 2^i)%2).sum
def hits (a : Nat) := mass fun m => (m &&& a) != 0
def price (a : Nat) := 7 * size a
def property (a : Nat) := decide (hits a ≤ 24 + price a ∧
    (hits a = 24 + price a ↔ size a = 3))

set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

theorem normalized : mass (fun _ => true) = 63 := by decide

theorem all_six_marginals :
    ((List.range 6).all fun i => hits (2^i) == 21) = true := by decide

/- The same two links on the same specimen have joint count 6.
   Moving the second measurement to the other specimen changes it to 7. -/
theorem visible :
    mass (fun m => (m &&& 3) == 3) = 6 ∧
    mass (fun m => (m &&& 17) == 17) = 7 := by decide

theorem sixty_four : ((List.range 64).all property) = true := by decide

theorem optimal (a : Nat) (ha : a < 64) :
    hits a ≤ 24 + price a ∧ (hits a = 24 + price a ↔ size a = 3) := by
  have hp := (List.all_eq_true.mp sixty_four) a (List.mem_range.mpr ha)
  exact of_decide_eq_true hp

theorem average (masks : List Nat) (valid : ∀ a ∈ masks, a < 64) :
    (masks.map hits).sum ≤ 24 * masks.length + (masks.map price).sum ∧
    ((masks.map hits).sum = 24 * masks.length + (masks.map price).sum ↔
        ∀ a ∈ masks, size a = 3) := by
  induction masks with
  | nil => simp
  | cons x xs ih =>
    simp only [List.forall_mem_cons] at valid
    obtain ⟨a,b⟩ := optimal x valid.1
    obtain ⟨c,d⟩ := ih valid.2
    simp only [List.length_cons,List.map_cons,List.sum_cons,List.forall_mem_cons]
    rw [←b, ←d]
    omega

end Three
#print axioms Three.normalized
#print axioms Three.all_six_marginals
#print axioms Three.visible
#print axioms Three.sixty_four
#print axioms Three.optimal
#print axioms Three.average
