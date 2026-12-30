import Hierarchy

namespace Golden.Powers

theorem growth {m : ℕ} (h : 1 < m) (n : ℕ) : n < m^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ]
    have := Nat.mul_le_mul_left (m^n) (show 2 ≤ m by omega)
    omega

/-- For every non-unit odd part, infinitely many labels support an
individual descendant carrying the entire source sequence. -/
theorem infinitely_many {v : Seed} (hv : start v) (hm : 1 < label v)
    (h4 : label v ≠ 4) :
    {M : ℕ | ∃ w h d, start w ∧ label w = M ∧
       ∀ i, term v i ∣ term w ((2*h+1)*i+h+d)}.Infinite := by
  apply Set.infinite_of_forall_exists_gt
  intro n
  by_cases he : 2 ∣ label v
  · obtain ⟨m,e,ho⟩ := four_odd (even_coords hv he)
    have high : 1 < m := by omega
    obtain ⟨w,d,hw,ew,ht⟩ := even_label hv he n
    refine ⟨label w,⟨w,n,d,hw,rfl,ht⟩,?_⟩
    rw [ew,e,Nat.mul_div_cancel_left m (by decide : 0 < 4)]
    have := growth high (2*n+1)
    split <;> omega
  · obtain ⟨w,d,hw,ew,ht⟩ := odd_label hv he n
    refine ⟨label w,⟨w,n,d,hw,rfl,ht⟩,?_⟩
    rw [ew]
    have := growth hm (2*n+1)
    omega

end Golden.Powers
