import Std
namespace Signal

/- Four bits ordered iA, jA, iB, jB. Each of the four equiprobable coin
   outcomes for a given type specifies a possible underlying signal mask. -/
def even : List Nat := [0,3,12,15]
def odd : List Nat := [5,9,6,10]
def all : List Nat := even ++ odd

def bit (f i : Nat) := (f / (2^i))%2

def flip (f : Nat) : Nat :=
  bit f 2 + 2*bit f 1 + 4*bit f 0 + 8*bit f 3

theorem neutral :
    ((List.range 16).all fun i => ((all.map flip).count i == all.count i)) = true := by decide

/- Relabelling the other endpoint is the same after interchanging i,j. -/
def flipOther (f : Nat) : Nat :=
  bit f 0 + 2*bit f 3 + 4*bit f 2 + 8*bit f 1

theorem neutralOther :
    ((List.range 16).all fun i => ((all.map flipOther).count i == all.count i)) = true := by decide

def only (f a : Nat) : Bool := (f &&& a) == 1

def coeff (patterns : List Nat) (j : Nat) :=
  ((patterns.flatMap fun f =>
    (List.range 16).map fun a =>
      if only f a then (1 : Int)-2*(bit a j : Int) else 0)).sum

/- Each total has denominator 4 × 16 given that i and j are the true pair.
   Unconditional inclusion of i has probability 2/n. -/
theorem table :
    [coeff even 0,coeff even 1,coeff even 2,coeff even 3] = [-5,5,1,1] ∧
    [coeff odd 0,coeff odd 1,coeff odd 2,coeff odd 3] = [-8,0,4,4] := by decide

/- With other actions fixed, turning on a pivot changes the hit reward
   exactly in the case measured by the sole-hit feedback. -/
theorem pivot (wouldHit otherHit : Bool) :
    ((if wouldHit || otherHit then (1:Int) else 0) -
    (if otherHit then 1 else 0)) =
    (if wouldHit && !otherHit then 1 else 0) := by
  cases wouldHit <;> cases otherHit <;> decide

end Signal
#print axioms Signal.neutral
#print axioms Signal.neutralOther
#print axioms Signal.table
#print axioms Signal.pivot
