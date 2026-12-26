import Weights

/-! Every adversarial alternative used in the lower bound is implemented by
    at most seven ReLU units, using the same input and output conventions. -/
namespace Compose
open Letter

def network (g : List UnitRow) (b : Int) (l : Letter) (s : S) : S :=
  let z := 1000*b + (g.map (fun u => term u (encoding l) s)).sum
  if 500000 ≤ z then plus else if z ≤ -500000 then minus else zero

def sizeAtMost (n : Nat) (m : Machine) : Prop :=
  ∃ g b, g.length ≤ n ∧ m = network g b

def neuron (l : Letter) (t b w : Int) : UnitRow :=
  let k := encoding l
  ⟨1000*t,1000*obs k 1,1000*obs k 2,1000*obs k 4,1000*obs k 8,1000*b,1000*w⟩

def coreRows : List UnitRow :=
  [neuron A 1 (-4) 1, neuron A (-1) (-4) (-1),
   neuron B 1 (-4) (-1), neuron B (-1) (-4) 1]

def forceRows (s : S) : List UnitRow :=
  [neuron A 1 (-4) (value s), neuron A (-1) (-4) (value s),
   neuron B 1 (-4) (value s), neuron B (-1) (-4) (value s)]

def extra (i : I) (s v : S) : List UnitRow :=
  if s = zero then
    [neuron (C i) 0 (-3) (value v), neuron (C i) 1 (-4) (-value v),
     neuron (C i) (-1) (-4) (-value v)]
  else [neuron (C i) (value s) (-4) (value v)]

set_option maxHeartbeats 80000000
set_option maxRecDepth 4096

theorem small_law : sizeAtMost 7 law := by
  refine ⟨coreRows,0,by decide,?_⟩
  funext l s
  cases l with
  | A | B => revert s; decide
  | C i => revert i s; decide

theorem small_force (a : S) : sizeAtMost 7 (force a) := by
  refine ⟨forceRows a,0,by exact Nat.le.step (Nat.le.step (Nat.le.step (Nat.le_refl 4))),?_⟩
  funext l s
  cases l with
  | A | B => revert a s; decide
  | C i => revert i a s; decide

theorem small_fault (i : I) (x y : S) : sizeAtMost 7 (fault i x y) := by
  refine ⟨coreRows ++ extra i x y,0,?_,?_⟩
  · simp only [extra]
    split <;> change _ ≤ 7 <;> simp [coreRows]
  funext l s
  cases l with
  | A | B => revert i x y s; decide
  | C j => revert i j x y s; decide

theorem small_rival (m : Machine) (r : Rival m) : sizeAtMost 7 m := by
  cases r with
  | v0 | v1 | v2 | v3 | v4 => exact small_fault _ _ _
  | v5 | v6 => exact small_force _

theorem trained_size : sizeAtMost 24 trained := by
  rw [learned]
  obtain ⟨g,b,h,e⟩ := small_law
  exact ⟨g,b,by omega,e⟩

def certifiesWidth (width : Nat) (ts : List Word) : Prop :=
  ∀ m, sizeAtMost width m → Pass ts m → ∀ w, run m w = run law w

theorem width_bound (n : Nat) (hn : 7 ≤ n) (ts : List Word) (h : certifiesWidth n ts) :
    44 ≤ ts.length := by
  apply against_rivals
  intro m hm
  obtain ⟨g,b,hg,e⟩ := small_rival m hm
  exact h m ⟨g,b,Nat.le_trans hg hn,e⟩

theorem width_optimum (n : Nat) (hn : 7 ≤ n) :
    certifiesWidth n suite ∧ suite.length = 44 ∧
    ∀ ts, certifiesWidth n ts → suite.length ≤ ts.length :=
  ⟨fun m _ => sufficient m,count_suite,fun ts h => count_suite.symm ▸ width_bound n hn ts h⟩

end Compose

#print axioms Compose.small_law
#print axioms Compose.small_rival
#print axioms Compose.width_optimum
