import Nearest

namespace Golden.Maps

def cube (v : Seed) : Seed := (v.1^3+15*v.1*v.2^2,3*v.1^2*v.2+5*v.2^3)

theorem cube_step (v : Seed) : cube (step v) = step (step (step (cube v))) := by
  ext <;> simp only [cube,step] <;> ring

theorem cube_point (i : ℕ) :
    point (56,19) (3*i+2) = step (cube (point (3,2) i)) := by
  induction i with
  | zero => rfl
  | succ i ih =>
    rw [show 3*(i+1)+2 = (3*i+2)+1+1+1 by omega]
    rw [point,point,point,ih]
    simp only [point,cube_step]

theorem cubic_embed (i : ℕ) :
    term (56,19) (3*i+2) = term (3,2) i * (16*(term (3,2) i)^2+363) := by
  have h : label (point (3,2) i) = 11 := (label_point _ i).trans rfl
  unfold term
  rw [cube_point]
  generalize point (3,2) i = v at *
  unfold label at h
  have hs : v.1^4+25*v.2^4 = 121+10*v.1^2*v.2^2 := by
    have he : v.1^2 = 5*v.2^2+11 ∨ 5*v.2^2 = v.1^2+11 := by omega
    rcases he with e|e <;> nlinarith only [congrArg (fun a : ℕ => a*a) e,
      congrArg (fun a : ℕ => a * v.1^2) e,congrArg (fun a : ℕ => a * v.2^2) e]
  simp only [U,step,cube]
  have he := congrArg (fun x => (3 * (v.1^2+5*v.1*v.2+5*v.2^2)) * x) hs
  nlinarith only [he]

theorem proper_cube (i : ℕ) :
    start (56,19) ∧ term (3,2) i ∣ term (56,19) (3*i+2) ∧
    term (3,2) i < term (56,19) (3*i+2) := by
  rw [cubic_embed]
  have h := large (3,2) (by decide) (by decide) i
  exact ⟨by decide,dvd_mul_right _ _,by nlinarith [Nat.zero_le (term (3,2) i ^ 3)]⟩

end Golden.Maps
