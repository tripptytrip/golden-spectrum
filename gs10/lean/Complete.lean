import Higher

namespace Golden.Separation
open Golden.Powers
def V : Set Seed := {v | start v ∧ (label v = 209 ∨ label v = 836)}
def A : Set Seed := {v | v = (14,9) ∨ v = (17,4)}

theorem bound {v : Seed} (hv : v ∈ V) : v.1 < 71 ∧ v.2 < 29 := by
  obtain ⟨hs,hl⟩ := hv
  have hl' : label v ≤ 836 := by omega
  have hx : v.1^2 ≤ 836 + 5*v.2^2 ∧ 5*v.2^2 ≤ 836 + v.1^2 := by
    unfold label at hl'
    omega
  have hy : v.2^2 ≤ 836 := by
    rcases hs.2.2.2.2 with h|h
    · nlinarith [hx.2,Nat.pow_le_pow_left h 2]
    · nlinarith [hx.1,Nat.pow_le_pow_left h 2]
  constructor <;> nlinarith [hx.1]

set_option maxRecDepth 6000 in
set_option maxHeartbeats 2000000 in
theorem bounded :
    ∀ t : Fin 71, ∀ r : Fin 29, (label (t.val,r.val) = 209 ∨ label (t.val,r.val) = 836) →
      start (t.val,r.val) → (t.val,r.val) ∈ rows.map Prod.fst := by decide

theorem complete {v : Seed} (hv : v ∈ V) : ∃ z o, (v,z,o) ∈ rows := by
  obtain ⟨ht,hr⟩ := bound hv
  have h : v ∈ rows.map Prod.fst := bounded ⟨v.1,ht⟩ ⟨v.2,hr⟩ hv.2 hv.1
  obtain ⟨⟨w,z,o⟩,hw,e⟩ := List.mem_map.mp h
  exact ⟨z,o,by rw [← e]; exact hw⟩

theorem delays {v : Seed} {z : ZMod 42571} {o : ℕ} (hr : (v,z,o) ∈ rows) :
    5 ∣ o ∧ (o ∣ 5 ↔ v ∈ A) := by
  simp only [rows,List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq] at hr
  change 5 ∣ o ∧ (o ∣ 5 ↔ v = (14,9) ∨ v = (17,4))
  rcases hr with h|h|h|h|h|h|h|h|h|h|h|h <;>
    obtain ⟨rfl,rfl,rfl⟩ := h <;> decide

theorem none_before_five {v w : Seed} (hv : v ∈ V) {k b : ℕ} (hk : 0 < k) (lt : k < 5)
    (e : Reduced v k w b) : ¬occurs 42571 w := by
  obtain ⟨z,o,hr⟩ := complete hv
  intro h
  exact Nat.not_dvd_of_pos_of_lt hk lt ((delays hr).1.trans ((higher_only hr e.2).mp h))

theorem exactly_at_five {v w : Seed} (hv : v ∈ V) {b : ℕ} (e : Reduced v 5 w b) :
    occurs 42571 w ↔ v ∈ A := by
  obtain ⟨z,o,hr⟩ := complete hv
  exact (higher_only hr e.2).trans (delays hr).2

local instance : Fact (Nat.Prime 42571) := ⟨prime42571⟩

theorem witness42571 : Certificate V A 42571 2365 9 := by
  refine ⟨prime42571,s,⟨by decide,by decide,rfl,by decide⟩,?_⟩
  intro v hv
  obtain ⟨z,o,hr⟩ := complete hv
  obtain ⟨_,_,hn,he,_⟩ := valid_table hr
  refine ⟨?_,hn,?_⟩
  · simp only [rows,List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq] at hr
    rcases hr with h|h|h|h|h|h|h|h|h|h|h|h <;>
      obtain ⟨rfl,rfl,rfl⟩ := h <;> decide
  · have eq : (ratio s v)^473 = z := by
      rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
      exact he
    rw [show 2365 = 473*5 by rfl,pow_mul,eq,← orderOf_dvd_iff_pow_eq_one,table_order hr]
    exact (delays hr).2

theorem aligned (j : ℕ) : Separates V A 42571 (2365*(1+18*j)) := by
  have h : (2365*(1+18*j)).Coprime 18 := by
    rw [Nat.coprime_mul_iff_left,Nat.coprime_add_mul_left_left]
    exact ⟨by decide,Nat.coprime_one_left _⟩
  exact certified (fun _ hv => hv.1) witness42571
    (Nat.coprime_two_right.mp (h.of_dvd_right (by decide : 2 ∣ 18)))
    (dvd_mul_right _ _) (h.of_dvd_right (by decide : 9 ∣ 18))

end Golden.Separation
