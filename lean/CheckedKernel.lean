import Std

open Lean.Grind

namespace ReciprocalJensen
variable {R : Type} [Field R] [LE R] [LT R] [Std.LawfulOrderLT R]
  [Std.IsLinearOrder R] [OrderedRing R]

def total (f : R → R) : List R → R
  | [] => 0
  | y :: ys => f y + total f ys

theorem tangent (y m : R) (hy : 0 < y) (hm : 0 < m) :
    m⁻¹ + (m - y) * (m⁻¹)^2 ≤ y⁻¹ := by
  have hcancel := Field.mul_inv_cancel (Preorder.ne_of_gt hy)
  have hmean := Field.mul_inv_cancel (Preorder.ne_of_gt hm)
  have hn : 0 ≤ y⁻¹ := Field.IsOrdered.inv_nonneg_iff.mpr (Preorder.le_of_lt hy)
  have hs : 0 ≤ (1 - y * m⁻¹)^2 := OrderedRing.sq_nonneg
  have hprod := OrderedRing.mul_nonneg hn hs
  have he : y⁻¹ = m⁻¹ + (m - y) * (m⁻¹)^2 + y⁻¹ * (1 - y * m⁻¹)^2 := by grind
  rw [he]
  grind

theorem supportList (xs : List R) (m : R) (hm : 0 < m)
    (hpos : ∀ y ∈ xs, 0 < y) :
    total (fun _ => m⁻¹) xs + (m⁻¹)^2 * total (fun y => m-y) xs ≤
      total (fun y => y⁻¹) xs := by
  induction xs with
  | nil => simp only [total]; grind
  | cons y ys ih =>
    have hy : 0 < y := hpos y (by simp)
    have htail := ih (fun z hz => hpos z (by simp [hz]))
    have hpoint := tangent y m hy hm
    simp only [total]
    grind

theorem finiteJensen (xs : List R) (m : R) (hm : 0 < m)
    (hpos : ∀ y ∈ xs, 0 < y) (hmean : total (fun y => m-y) xs = 0) :
    total (fun _ => m⁻¹) xs ≤ total (fun y => y⁻¹) xs := by
  have h := supportList xs m hm hpos
  rw [hmean] at h
  grind

#print axioms finiteJensen
theorem tangentStrict (y m : R) (hy : 0 < y) (hm : 0 < m) (hne : y ≠ m) :
    m⁻¹ + (m - y) * (m⁻¹)^2 < y⁻¹ := by
  have hcancel := Field.mul_inv_cancel (Preorder.ne_of_gt hy)
  have hmean := Field.mul_inv_cancel (Preorder.ne_of_gt hm)
  have hz : 1 - y * m⁻¹ ≠ 0 := by intro h; apply hne; grind
  have hpos := OrderedRing.mul_pos (Field.IsOrdered.inv_pos_iff.mpr hy) (OrderedRing.sq_pos hz)
  have he : y⁻¹ = m⁻¹ + (m - y) * (m⁻¹)^2 + y⁻¹ * (1 - y * m⁻¹)^2 := by grind
  rw [he]
  grind

theorem supportListStrict (xs : List R) (m : R) (hm : 0 < m)
    (hpos : ∀ y ∈ xs, 0 < y) (hne : ∃ z ∈ xs, z ≠ m) :
    total (fun _ => m⁻¹) xs + (m⁻¹)^2 * total (fun y => m-y) xs <
      total (fun y => y⁻¹) xs := by
  induction xs with
  | nil => simp at hne
  | cons y ys ih =>
    have hy : 0 < y := hpos y (by simp)
    have htpos : ∀ z ∈ ys, 0 < z := fun z hz => hpos z (by simp [hz])
    by_cases h : y = m
    · have hw : ∃ z ∈ ys, z ≠ m := by
        obtain ⟨z, hz, hn⟩ := hne
        exact ⟨z, (List.mem_cons.mp hz).resolve_left (fun he => hn (he.trans h)), hn⟩
      have htail := ih htpos hw
      have hpoint := tangent y m hy hm
      simp only [total]
      grind
    · have htail := supportList ys m hm htpos
      have hpoint := tangentStrict y m hy hm h
      simp only [total]
      grind

theorem finiteJensenStrict (xs : List R) (m : R) (hm : 0 < m)
    (hpos : ∀ y ∈ xs, 0 < y) (hmean : total (fun y => m-y) xs = 0)
    (hne : ∃ z ∈ xs, z ≠ m) :
    total (fun _ => m⁻¹) xs < total (fun y => y⁻¹) xs := by
  have h := supportListStrict xs m hm hpos hne
  rw [hmean] at h
  grind

#print axioms finiteJensenStrict
theorem finiteJensenEqIff (xs : List R) (m : R) (hm : 0 < m)
    (hpos : ∀ y ∈ xs, 0 < y) (hmean : total (fun y => m-y) xs = 0) :
    total (fun _ => m⁻¹) xs = total (fun y => y⁻¹) xs ↔ ∀ y ∈ xs, y = m := by
  constructor
  · intro he y hy
    by_cases eq : y = m
    · exact eq
    · have hlt := finiteJensenStrict xs m hm hpos hmean ⟨y, hy, eq⟩
      grind
  · intro hall
    suffices h : ∀ ls : List R, (∀ y ∈ ls, y = m) →
        total (fun _ => m⁻¹) ls = total (fun y => y⁻¹) ls from h xs hall
    intro ls
    induction ls with
    | nil => intro _; rfl
    | cons y ys ih =>
      intro ha
      have hy := ha y (by simp)
      have ht := ih (fun z hz => ha z (by simp [hz]))
      simp only [total, ht, hy]

omit [LE R] [LT R] [Std.LawfulOrderLT R] [Std.IsLinearOrder R] [OrderedRing R] in
private theorem affineTotal (xs : List R) (A B m : R) :
    total (fun y => A-B*m-y) (xs.map (fun x => A-B*x)) =
      (-B) * total (fun x => m-x) xs := by
  induction xs with
  | nil => simp [total]; grind
  | cons y ys ih => simp only [List.map_cons, total, ih]; grind

theorem affineOverlapJensen (xs : List R) (A B m : R) (hB : B ≠ 0)
    (hm : 0 < A-B*m) (hpos : ∀ x ∈ xs, 0 < A-B*x)
    (hmean : total (fun x => m-x) xs = 0) :
    let ys := xs.map (fun x => A-B*x)
    (total (fun _ => (A-B*m)⁻¹) ys ≤ total (fun y => y⁻¹) ys) ∧
    (total (fun _ => (A-B*m)⁻¹) ys = total (fun y => y⁻¹) ys ↔ ∀ x ∈ xs, x = m) := by
  dsimp only
  have hp : ∀ y ∈ xs.map (fun x => A-B*x), 0 < y := by
    intro y hy
    obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
    exact hpos x hx
  have hsum := affineTotal xs A B m
  rw [hmean] at hsum
  have hz : total (fun y => A-B*m-y) (xs.map (fun x => A-B*x)) = 0 := by grind
  refine ⟨finiteJensen _ _ hm hp hz, ?_⟩
  rw [finiteJensenEqIff _ _ hm hp hz]
  constructor
  · intro hall x hx
    have heq := hall (A-B*x) (List.mem_map.mpr ⟨x, hx, rfl⟩)
    grind
  · intro hall y hy
    obtain ⟨x, hx, rfl⟩ := List.mem_map.mp hy
    rw [hall x hx]

#print axioms affineOverlapJensen
end ReciprocalJensen
