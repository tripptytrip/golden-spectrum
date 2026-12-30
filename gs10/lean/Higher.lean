import Signs
import Mathlib.Tactic.NormNum.Prime

namespace Golden.Separation
open Golden.Powers

theorem prime42571 : Nat.Prime 42571 := by norm_num
local instance : Fact (Nat.Prime 42571) := ⟨prime42571⟩
def s : ZMod 42571 := 4372

theorem root473 : IsPrimitiveRoot ((2+s)^4) 473 := by
  have h : orderOf ((2+s)^4) = 473 := by
    apply orderOf_eq_of_pow_and_pow_div_prime (by decide) (by decide)
    intro q hq hd
    rw [show 473 = 11*43 by rfl,hq.dvd_mul] at hd
    have split : q = 11 ∨ q = 43 := by
      rw [Nat.dvd_prime (by decide : Nat.Prime 11),Nat.dvd_prime (by decide : Nat.Prime 43)] at hd
      exact hd.imp (fun e => e.resolve_left hq.ne_one) (fun e => e.resolve_left hq.ne_one)
    rcases split with rfl | rfl <;> decide
  rw [← h]
  exact IsPrimitiveRoot.orderOf _

def rows : List (Seed × ZMod 42571 × ℕ) :=
  [((6,7),19241,45), ((14,9),28185,5), ((17,4),37857,5), ((23,8),27756,45),
   ((3,13),4309,15), ((17,15),23178,45), ((29,1),34208,45), ((31,5),4625,15),
   ((37,21),405,15), ((41,13),12462,45), ((53,27),10868,45), ((59,23),9761,15)]

def Valid (v : Seed) (z : ZMod 42571) (o : ℕ) : Prop :=
  start v ∧ (label v = 209 ∨ label v = 836) ∧
  ev (-s) v ≠ 0 ∧ (ev s v ^ 2)^473 = z*(ev (-s) v ^ 2)^473 ∧
  0 < o ∧ o ∣ 45 ∧ z^o = 1 ∧ (3 ∣ o → z^(o/3) ≠ 1) ∧ z^(o/5) ≠ 1

set_option maxHeartbeats 1500000 in
theorem valid_table {v : Seed} {z : ZMod 42571} {o : ℕ} (hr : (v,z,o) ∈ rows) :
    Valid v z o := by
  simp only [rows,List.mem_cons,List.not_mem_nil,or_false,Prod.mk.injEq] at hr
  rcases hr with h|h|h|h|h|h|h|h|h|h|h|h <;>
    obtain ⟨rfl,rfl,rfl⟩ := h <;> unfold Valid <;> decide

theorem table_order {v : Seed} {z : ZMod 42571} {o : ℕ} (hr : (v,z,o) ∈ rows) :
    orderOf z = o := by
  obtain ⟨_,_,_,_,ho,hd,hz,h3,h5⟩ := valid_table hr
  apply orderOf_eq_of_pow_and_pow_div_prime ho hz
  intro q hq h
  have hq' := h.trans hd
  rw [show 45 = 3^2*5 by rfl,hq.dvd_mul] at hq'
  rcases hq' with f|f
  · have e := (Nat.dvd_prime (by decide : Nat.Prime 3)).mp (hq.dvd_of_dvd_pow f)
    have := e.resolve_left hq.ne_one
    subst q
    exact h3 h
  · have e := (Nat.dvd_prime (by decide : Nat.Prime 5)).mp f
    have := e.resolve_left hq.ne_one
    subst q
    exact h5

theorem higher_only {v w : Seed} {z : ZMod 42571} {o : ℕ} (hr : (v,z,o) ∈ rows)
    {k c a : ℕ} (e : power v k = scale c (point w a)) : occurs 42571 w ↔ o ∣ k := by
  obtain ⟨_,_,hn,he,_⟩ := valid_table hr
  have eq : (ratio s v)^473 = z := by
    rw [ratio,div_pow,div_pow,div_eq_iff (pow_ne_zero _ (pow_ne_zero _ hn))]
    exact he
  rw [powered_iff (show s^2 = 5 by decide) (by decide) root473 hn e,
    show ((2+s)^2)^473 = 1 by decide,one_mul,eq,← orderOf_dvd_iff_pow_eq_one,table_order hr]

end Golden.Separation
