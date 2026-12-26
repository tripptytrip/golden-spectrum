import Std

/- Integer arithmetic. A and B are running counts, N is the total number of links. -/
namespace Panels

structure Cell where
  x : Int
  y : Int
  bias : Int
  skip : Int
  left : Int
  right : Int
  both : Int

def low (c : Cell) := min 0 (min c.x c.y) + c.bias
def high (c : Cell) := max 0 (max c.x c.y) + c.bias
def raw (c : Cell) (n a b : Int) := c.x * a + c.y * b + c.bias * n
def relu (c : Cell) (n a b : Int) := max 0 (raw c n a b)

theorem range (c : Cell) (n a b : Int) (ha : 0 ≤ a) (hb : 0 ≤ b) (h : a+b ≤ n) :
    low c * n ≤ raw c n a b ∧ raw c n a b ≤ high c * n := by
  have non : 0 ≤ n-a-b := by omega
  let l := min 0 (min c.x c.y)
  let r := max 0 (max c.x c.y)
  have hlx := Int.mul_le_mul_of_nonneg_right (show l ≤ c.x by unfold l; omega) ha
  have hly := Int.mul_le_mul_of_nonneg_right (show l ≤ c.y by unfold l; omega) hb
  have hl0 := Int.mul_le_mul_of_nonneg_right (show l ≤ 0 by unfold l; omega) non
  have hrx := Int.mul_le_mul_of_nonneg_right (show c.x ≤ r by unfold r; omega) ha
  have hry := Int.mul_le_mul_of_nonneg_right (show c.y ≤ r by unfold r; omega) hb
  have hr0 := Int.mul_le_mul_of_nonneg_right (show 0 ≤ r by unfold r; omega) non
  change (l + c.bias) * n ≤ _ ∧ _ ≤ (r + c.bias) * n
  unfold raw
  simp only [Int.mul_sub, Int.add_mul, Int.zero_mul] at *
  omega

def gap (c : Cell) (k : Bool) :=
  c.left + c.right - 2 * (if k then c.both else c.skip)
def floorGap (c : Cell) (k : Bool) :=
  min (gap c k * max 0 (low c)) (gap c k * max 0 (high c))

private theorem maxZero (x y : Int) (h : 0 ≤ y) :
    max 0 x * y = max 0 (x*y) := by
  by_cases hx : 0 ≤ x
  · rw [Int.max_eq_right hx, Int.max_eq_right (Int.mul_nonneg hx h)]
  have hn : x ≤ 0 := by omega
  rw [Int.max_eq_left hn, Int.max_eq_left (Int.mul_nonpos_of_nonpos_of_nonneg hn h), Int.zero_mul]

private theorem minZero (x y : Int) (h : 0 ≤ y) :
    min 0 x * y = min 0 (x*y) := by
  by_cases hx : 0 ≤ x
  · rw [Int.min_eq_left hx, Int.min_eq_left (Int.mul_nonneg hx h), Int.zero_mul]
  have hn : x ≤ 0 := by omega
  rw [Int.min_eq_right hn, Int.min_eq_right (Int.mul_nonpos_of_nonpos_of_nonneg hn h)]

private theorem hinge (x y v : Int) :
    min 0 (v*(x-y)) ≤ v * (max 0 x - max 0 y) := by
  by_cases hp : 0 ≤ v
  · by_cases h : x ≤ y
    · exact Int.le_trans (Int.min_le_right ..) (Int.mul_le_mul_of_nonneg_left (by omega) hp)
    · exact Int.le_trans (Int.min_le_left ..) (Int.mul_nonneg hp (by omega))
  · have hn : v ≤ 0 := by omega
    by_cases h : x ≤ y
    · exact Int.le_trans (Int.min_le_left ..) (Int.mul_nonneg_of_nonpos_of_nonpos hn (by omega))
    · exact Int.le_trans (Int.min_le_right ..) (Int.mul_le_mul_of_nonpos_left hn (by omega))

theorem gapCell (c : Cell) (k : Bool) (n a b : Int) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : a+b ≤ n) : floorGap c k * n ≤ gap c k * relu c n a b := by
  obtain ⟨L,H⟩ := range c n a b ha hb h
  have hn : 0 ≤ n := by omega
  have l : max 0 (low c) * n ≤ relu c n a b := by
    unfold relu
    rw [maxZero _ _ hn]
    omega
  have r : relu c n a b ≤ max 0 (high c) * n := by
    unfold relu
    rw [maxZero _ _ hn]
    omega
  unfold floorGap
  by_cases hp : 0 ≤ gap c k
  · have e := Int.mul_le_mul_of_nonneg_left l hp
    rw [←Int.mul_assoc] at e
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_right (Int.min_le_left ..) hn) e
  · have e := Int.mul_le_mul_of_nonpos_left (show gap c k ≤ 0 by omega) r
    rw [←Int.mul_assoc] at e
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_right (Int.min_le_right ..) hn) e

def coefficient (c : Cell) (balance : Bool) :=
  if balance then c.right-c.left else c.left-c.right
def floorDir (c : Cell) (balance : Bool) :=
  let slope := coefficient c balance * (c.x-c.y)
  if 0 ≤ low c then slope else if high c ≤ 0 then 0 else min 0 slope

theorem slopeCell (c : Cell) (s : Bool) (n a b : Int) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : a+b ≤ n) (order : b ≤ a) :
    floorDir c s * (a-b) ≤ coefficient c s * (relu c n a b - relu c n b a) := by
  obtain ⟨L,H⟩ := range c n a b ha hb h
  obtain ⟨L',H'⟩ := range c n b a hb ha (by omega)
  have hn : 0 ≤ n := by omega
  have hab : 0 ≤ a-b := by omega
  have eq : raw c n a b - raw c n b a = (c.x-c.y)*(a-b) := by unfold raw; grind
  unfold floorDir relu
  split
  · next l =>
    have := Int.mul_nonneg l hn
    rw [Int.max_eq_right (by omega : 0 ≤ raw c n a b),Int.max_eq_right (by omega : 0 ≤ raw c n b a),eq, Int.mul_assoc]
    exact Int.le_refl _
  split
  · next u =>
    have := Int.mul_nonpos_of_nonpos_of_nonneg u hn
    rw [Int.max_eq_left (by omega : raw c n a b ≤ 0),Int.max_eq_left (by omega : raw c n b a ≤ 0)]
    simp
  change min 0 _ * _ ≤ _
  rw [minZero _ _ hab, Int.mul_assoc, ←eq]
  exact hinge _ _ _

structure Net where
  cells : List Cell
  skip : Int
  left : Int
  right : Int
  both : Int

def constantGap (g : Net) (k : Bool) :=
  g.left + g.right - 2*(if k then g.both else g.skip)
def minGap (g : Net) (k : Bool) :=
  constantGap g k + (g.cells.map fun c => floorGap c k).sum
def minDir (g : Net) (s : Bool) := (g.cells.map fun c => floorDir c s).sum

/- The first contrast is the sum of the two single logits minus twice the alternative,
   before panel exchange. The second is the signed, doubled single-logit difference
   after panel exchange. Both have been multiplied by the common positive denominator. -/
def margin (g : Net) (k : Bool) (n a b : Int) :=
  constantGap g k * n + (g.cells.map fun c => gap c k * relu c n a b).sum
def direction (g : Net) (s : Bool) (n a b : Int) :=
  (g.cells.map fun c => coefficient c s * (relu c n a b - relu c n b a)).sum

private theorem addBounds (cs : List Cell) (f g : Cell → Int) (x : Int)
    (h : ∀ c, f c * x ≤ g c) : (cs.map f).sum * x ≤ (cs.map g).sum := by
  induction cs with
  | nil => simp
  | cons c cs ih =>
    simp only [List.map_cons, List.sum_cons, Int.add_mul]
    exact Int.add_le_add (h c) ih

theorem marginPositive (g : Net) (k : Bool) (good : 0 < minGap g k)
    (n a b : Int) (hn : 0 < n) (ha : 0 ≤ a) (hb : 0 ≤ b) (h : a+b ≤ n) :
    0 < margin g k n a b := by
  have hp := Int.mul_pos good hn
  unfold minGap at hp
  rw [Int.add_mul] at hp
  unfold margin
  exact Int.lt_of_lt_of_le hp (Int.add_le_add (Int.le_refl _)
    (addBounds _ _ _ _ (fun c => gapCell c k n a b ha hb h)))

theorem directionPositive (g : Net) (s : Bool) (good : 0 < minDir g s)
    (n a b : Int) (ha : 0 ≤ a) (hb : 0 ≤ b) (h : a+b ≤ n) (order : b < a) :
    0 < direction g s n a b := by
  have hp := Int.mul_pos good (show 0 < a-b by omega)
  exact Int.lt_of_lt_of_le hp (addBounds _ _ _ _ (fun c => slopeCell c s n a b ha hb h (by omega)))

theorem equalCounts (g : Net) (s : Bool) (n a : Int) :
    direction g s n a a = 0 := by
  unfold direction
  induction g.cells with
  | nil => simp
  | cons c cs ih => rw [List.map_cons, List.sum_cons, ih]; simp

/- Sign-driven transitions between counts. A tie permits either orientation. -/
inductive Visit (balance : Bool) : Nat → Nat → Nat → Prop
  | start : Visit balance 0 0 0
  | left {t a b} : Visit balance t a b → (if balance then a ≤ b else b ≤ a) →
      Visit balance (t+1) (a+1) b
  | right {t a b} : Visit balance t a b → (if balance then b ≤ a else a ≤ b) →
      Visit balance (t+1) a (b+1)

theorem allSteps (s : Bool) (t a b : Nat) (path : Visit s t a b) :
    a+b = t ∧ (if s then a ≤ b+1 ∧ b ≤ a+1 else a = 0 ∨ b = 0) := by
  induction path <;> cases s <;> simp_all <;> omega

end Panels

#print axioms Panels.range
#print axioms Panels.gapCell
#print axioms Panels.slopeCell
#print axioms Panels.marginPositive
#print axioms Panels.directionPositive
#print axioms Panels.equalCounts
#print axioms Panels.allSteps
