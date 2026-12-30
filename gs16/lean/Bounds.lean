import Std

/-!
GS16. Integer certificates for the 17-column counting proof.
The correspondence between sets of words and the hypotheses below is
proved in the paper. These lemmas need only the Lean standard library.
-/
namespace Golden.GS16

/-- Each unit column accounts for at most two internal disagreements. -/
theorem min_units {t d e f : Nat} (a : 4 ≤ d) (b : 4 ≤ e) (c : 4 ≤ f)
    (total : d+e+f ≤ 2*t) : 6 ≤ t := by omega

/-- When both triples cover every point, a block of size w has total
    distance t+w to the three blocks of the other triple. -/
theorem full_row {t w : Nat} {x y z : Nat} (partition : x+y+z = w)
    (tot : 2*(x+y+z) ≤ t+3*w) :
    t+3*w-2*(x+y+z) = t+w := by omega

theorem common_cell {t : Nat} (h : t ≤ 9) (a : 9*4 ≤ 4*t) : t = 9 := by omega

theorem six_shape {a b c : Nat} (o : a ≤ b) (p : b ≤ c)
    (q : a+b ≥ 4) (r : a+b+c ≤ 6) : a=2 ∧ b=2 ∧ c=2 := by omega

theorem six (h : 11*(3*512) ≤ 15*1024) : False := by omega

theorem seven_shape {a b c : Nat} (o : a ≤ b) (p : b ≤ c)
    (q : a+b ≥ 4) (r : a+b+c ≤ 7) :
    (a=1 ∧ b=3 ∧ c=3) ∨ (a=2 ∧ b=2 ∧ c=2) ∨ (a=2 ∧ b=2 ∧ c=3) := by omega

/-- A full opposite triple forces every block here to have size at least two.
    If both cover all points, their two smallest blocks require eight
    distinct positions, since intersecting 2-blocks would be too close. -/
theorem seven_full {a b c : Nat} (o : a ≤ b) (p : b ≤ c)
    (q : a+b+c = 7) (r : 9 ≤ 7+a) : a=2 ∧ b=2 ∧ c=3 := by omega

/-- Of seven positions either all are covered twice, or exactly one
    position is missed on one side. Two misses give too small a total. -/
theorem seven_misses {both once neither : Nat} (h : both+once+neither = 7)
    (d : 3*9 ≤ 4*both+3*once) (e : both < 7) :
    both=6 ∧ once=1 ∧ neither=0 := by omega

/-- A block against the deficient partition has total distance
    6+w+2*m, where m is 1 if it contains the omitted point. -/
theorem seven_block {w m : Nat} (a : 6+w+2*m=9) :
    (m=0 ∧ w=3) ∨ (m=1 ∧ w=1) := by omega

/-- Among nine neighbors let x,y,z count the shapes 133,222,223.
    Singletons exclude their points. Two distinct 3-blocks forbid
    at least five of the twenty-one pairs. -/
theorem seven_neighborhood {x y z : Nat} (n : x+y+z = 9) (h : x ≤ 7)
    (p : 3*y+2*z ≤ (7-x)*(6-x)/2) (r : z ≥ 2 → 3*y+2*z ≤ 16) : False := by
  match x with
  | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 => simp at p <;> omega
  | _+8 => omega

/-- Count occupied-to-occupied edges at the two types of endpoint. -/
theorem seven {x y z edges : Nat} (n : x+y+z = 512) (a : edges ≤ y)
    (b : edges ≤ 3*x) (incidence : 10*512 ≤ 8*512 + 2*edges) : False := by omega

/-- Across an edge from a singleton, either its point is missed or
    some opposing block has size at least four. -/
theorem eight_neighbor {a b c : Nat} (o : a ≤ b) (p : b ≤ c)
    (q : a+b+c ≤ 8) (r : 2 ≤ a) (s : a+b+c < 8 ∨ c ≥ 4) :
    a=2 ∧ b=2 := by omega

/-- Variables a,...,f count 133,134,222,223,224,233 respectively. -/
theorem eight {a b c d e f : Nat} (n : a+b+c+d+e+f=512)
    (edges : 9*(a+b) ≤ 9*(c+d+e))
    (layer1 : 9*a+9*b+6*c+4*d+4*e+2*f ≤ 8*256)
    (layer2 : 13*a+10*b+27*c+21*d+18*e+15*f ≤ 28*256) : False := by omega

/-- Two co-located triples exhaust the cross-distance budget. -/
theorem nine_equality {both once neither : Nat} (h : both+once+neither = 9)
    (d : 4*9 ≤ 4*both+3*once) : both=9 ∧ once=0 ∧ neither=0 := by omega

theorem nine_block {w : Nat} (a : 9+w=12) : w=3 := by omega

/-- k,h are occupancies. u,v count singleton blocks, z,w empty blocks.
    A singleton forbids a multiple neighbor. Four plus one is possible
    only when the single triple contains an empty block. -/
theorem nine_edge {k h u v z w : Nat}
    (mu : u=0 ∨ (u=1 ∧ k=1 ∧ h≤1)) (mv : v=0 ∨ (v=1 ∧ h=1 ∧ k≤1))
    (cap : k≤4 ∧ h≤4) (multi : k≥2 → h≥2 → k+h≤4)
    (left : k=4 → h=1 → w=1) (right : h=4 → k=1 → z=1) :
    k+h+u+v ≤ 4+z+w := by omega

theorem nine_sum {u z : Nat}
    (edges : 8*512+8*u ≤ 4*(8*256/2)+8*z) : u ≤ z := by omega

/-- Counts of 044,045,133,134,135,144,222,223,224,225,233,234,333.
    The three packing inequalities are independent of the edge sum. -/
theorem nine {a b c d e f g h i j k l m : Nat}
    (n : a+b+c+d+e+f+g+h+i+j+k+l+m=512)
    (adj : c+d+e+f ≤ a+b)
    (layer0 : 8*a+8*b+c+d+e+f ≤ 128)
    (layer2 : 14*c+11*d+11*e+8*f+24*g+19*h+16*i+16*j+14*k+11*l+9*m ≤ 36*128)
    (layer3 : 8*a+4*b+16*c+12*d+8*e+8*f+21*g+22*h+18*i+14*j+23*k+19*l+24*m ≤ 84*128) :
    False := by
  have weighted := Nat.add_le_add (Nat.mul_le_mul_left 5 layer2) (Nat.mul_le_mul_left 2 layer3)
  clear layer2 layer3
  have lb : 93*512 ≤ 44544 + 85*(a+b) + 37*(c+d+e+f) := by
    clear adj layer0
    grind
  clear weighted n
  grind

/-- Pick any ten unit columns. Variables a,...,e count weights 0,...,4.
    Variable f counts all weights at least five. -/
theorem ten_or_more {a b c d e f : Nat} (n : a+b+c+d+e+f=1536)
    (weight : b+2*c+3*d+4*e+5*f ≤ 512*10) (layer0 : 7*a+b ≤ 64)
    (layer2 : 9*b+7*c+3*d ≤ 45*64) (layer3 : 8*c+7*d+4*e ≤ 120*64) :
    False := by omega

end Golden.GS16
