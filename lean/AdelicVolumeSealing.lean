import Mathlib.MeasureTheory.Measure.Basic
import Mathlib.MeasureTheory.Measure.OuterMeasure
import Mathlib.Data.Finset.Basic
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.InnerProductSpace.PiL2

open scoped BigOperators ENNReal
open MeasureTheory Set Finset

namespace NumberTheoreticUnifiedTheory

/-!
# Core Formalization of Deterministic Adelic Volume Covering & Logarithmic Lattice Bounds
1. `measure_covering_bound` & `volume_pigeonhole_zero`:
   Proves deterministically that if a finite disjoint family of measurable cells inside `Ω`
   each has normalized adelic measure at least `1`, and `μ Ω` is strictly less than `1`,
   then the index set `s` is empty (`M = 0`).
2. `harmonic_mean_gram_lower_bound`:
   Proves the pointwise deterministic Cauchy–Schwarz harmonic-mean lower bound on the logarithmic
   lattice Gram matrix `G_diag = diag((log₂ pᵢ)²)`.
3. `indicator_exp_bound`:
   Proves the deterministic Chernoff indicator inequality without probabilistic assumptions.
4. `rank1_schur_complement_form`:
   Proves the algebraic rank-1 Schur complement perturbation form for `G_Sel`.
-/

-- ==============================================================================
-- Part 1: Deterministic Measure-Covering Pigeonhole Principle (Lemma 1C)
-- ==============================================================================

theorem measure_covering_bound
    {α : Type*} [MeasurableSpace α] (μ : Measure α)
    {ι : Type*} (s : Finset ι)
    (B : ι → Set α) (Ω : Set α) (V_min : ℝ≥0∞)
    (h_meas : ∀ j ∈ s, MeasurableSet (B j))
    (h_disj : (s : Set ι).PairwiseDisjoint B)
    (h_sub : ∀ j ∈ s, B j ⊆ Ω)
    (h_vol : ∀ j ∈ s, V_min ≤ μ (B j)) :
    (s.card : ℝ≥0∞) * V_min ≤ μ Ω := by
  calc
    (s.card : ℝ≥0∞) * V_min
      = ∑ _j ∈ s, V_min := by
          rw [Finset.sum_const, nsmul_eq_mul]
    _ ≤ ∑ j ∈ s, μ (B j) := by
          exact Finset.sum_le_sum h_vol
    _ = μ (⋃ j ∈ s, B j) := by
          exact (measure_biUnion_finset h_disj h_meas).symm
    _ ≤ μ Ω := by
          apply measure_mono
          intro x hx
          rcases mem_iUnion₂.mp hx with ⟨j, hj, hxj⟩
          exact h_sub j hj hxj

theorem volume_pigeonhole_zero
    {α : Type*} [MeasurableSpace α] (μ : Measure α)
    {ι : Type*} (s : Finset ι)
    (B : ι → Set α) (Ω : Set α)
    (h_meas : ∀ j ∈ s, MeasurableSet (B j))
    (h_disj : (s : Set ι).PairwiseDisjoint B)
    (h_sub : ∀ j ∈ s, B j ⊆ Ω)
    (h_vol : ∀ j ∈ s, (1 : ℝ≥0∞) ≤ μ (B j))
    (h_allowed : μ Ω < 1) :
    s = ∅ := by
  by_contra h_nonempty
  obtain ⟨j₀, hj₀⟩ := Finset.nonempty_iff_ne_empty.mpr h_nonempty
  have h_card_pos : (1 : ℝ≥0∞) ≤ (s.card : ℝ≥0∞) := by
    have h1 : 1 ≤ s.card := Finset.one_le_card.mpr ⟨j₀, hj₀⟩
    exact Nat.one_le_cast.mpr h1
  have h_cov := measure_covering_bound μ s B Ω 1 h_meas h_disj h_sub h_vol
  rw [mul_one] at h_cov
  have h_contra : (1 : ℝ≥0∞) < 1 := lt_of_le_of_lt (le_trans h_card_pos h_cov) h_allowed
  exact lt_irrefl 1 h_contra

/--
**Real-Valued Deterministic Floor Zero-Sealing Hub (`⌊μ⌋ = 0` for `0 ≤ μ < 1`):**
Unified hub lemma for all real-valued admissible measure bounds across the treatise
(Fermat, Beal, Pillai, Vojta, Inverse GRH, Hodge, Collatz KL/QPR, and Geometric
Langlands): whenever `0 ≤ μ < 1`, discrete floor truncation yields `Int.floor μ = 0`.
-/
theorem floor_pigeonhole_zero
    (mu : ℝ) (h_nonneg : 0 ≤ mu) (h_lt1 : mu < 1) :
    Int.floor mu = 0 := by
  rw [Int.floor_eq_iff]
  norm_num
  exact ⟨h_nonneg, h_lt1⟩

/--
**Real-Valued Deterministic Floor Generation Hub (`1 ≤ ⌊μ⌋` for `1 ≤ μ`):**
Dual counterpart to `floor_pigeonhole_zero` (Section 3.5.1 of `master.md`):
whenever the admissible continuous measure meets or exceeds the fundamental unit
cell volume `V_min = 1` (`1 ≤ mu`), discrete floor truncation guarantees at least
one realized state/open-set witness (`1 ≤ Int.floor mu`).
-/
theorem floor_generation_pos
    (mu : ℝ) (h_ge1 : 1 ≤ mu) :
    1 ≤ Int.floor mu := by
  exact Int.le_floor.mpr (by exact_mod_cast h_ge1)

/--
**Saddle-Point Orthogonal Decomposition Generation Lemma (`M + E ≥ 1`):**
From Section 3.5.1 of `master.md` and `Polignac_Goldbach.md`: when the admissible
measure splits into a main term `M > 0` and spectral error `E` with `|E| ≤ η * M`
(`0 ≤ η < 1`) and `(1 - η) * M ≥ 1`, the total measure satisfies `1 ≤ M + E` and
yields `1 ≤ Int.floor (M + E)`.
-/
theorem saddle_generation_pos
    (M E eta : ℝ)
    (_hM_pos : 0 < M) (_heta_nonneg : 0 ≤ eta) (_heta_lt1 : eta < 1)
    (h_err : |E| ≤ eta * M)
    (h_eff_ge1 : 1 ≤ (1 - eta) * M) :
    1 ≤ M + E ∧ 1 ≤ Int.floor (M + E) := by
  have h_abs := abs_le.mp h_err
  have h_ge1 : 1 ≤ M + E := by linarith
  exact ⟨h_ge1, floor_generation_pos (M + E) h_ge1⟩

-- ==============================================================================
-- Part 2: Pointwise Harmonic-Mean Lower Bound on the Logarithmic Lattice (Lemma BSD-1)
-- ==============================================================================

theorem harmonic_mean_gram_lower_bound
    {ι : Type*} (s : Finset ι) (ℓ m : ι → ℝ)
    (hℓ : ∀ i ∈ s, 1 ≤ ℓ i) :
    (∑ i ∈ s, |m i|) ^ 2 ≤ (∑ i ∈ s, 1 / ℓ i) * (∑ i ∈ s, (m i) ^ 2 * (ℓ i) ^ 2) := by
  have hℓ_pos : ∀ i ∈ s, 0 < ℓ i := fun i hi => lt_of_lt_of_le zero_lt_one (hℓ i hi)
  have h_cs := Finset.sum_mul_sq_le_sq_mul_sq s
    (fun i => 1 / Real.sqrt (ℓ i))
    (fun i => |m i| * Real.sqrt (ℓ i))
  have h_lhs :
      ∑ i ∈ s, (1 / Real.sqrt (ℓ i)) * (|m i| * Real.sqrt (ℓ i)) =
        ∑ i ∈ s, |m i| := by
    apply Finset.sum_congr rfl
    intro i hi
    have h_sqrt_ne : Real.sqrt (ℓ i) ≠ 0 := Real.sqrt_ne_zero'.mpr (hℓ_pos i hi)
    field_simp [h_sqrt_ne]
  have h_rhs1 : ∑ i ∈ s, (1 / Real.sqrt (ℓ i)) ^ 2 = ∑ i ∈ s, 1 / ℓ i := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [div_pow, one_pow, Real.sq_sqrt (le_of_lt (hℓ_pos i hi))]
  have h_rhs2 :
      ∑ i ∈ s, (|m i| * Real.sqrt (ℓ i)) ^ 2 = ∑ i ∈ s, (m i) ^ 2 * (ℓ i) := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [mul_pow, sq_abs, Real.sq_sqrt (le_of_lt (hℓ_pos i hi))]
  rw [h_lhs, h_rhs1, h_rhs2] at h_cs
  refine le_trans h_cs ?_
  apply mul_le_mul_of_nonneg_left
  · apply Finset.sum_le_sum
    intro i hi
    have h1 : 1 ≤ ℓ i := hℓ i hi
    have h_diff : 0 ≤ ℓ i - 1 := sub_nonneg.mpr h1
    have h_prod : 0 ≤ (m i) ^ 2 * ℓ i * (ℓ i - 1) :=
      mul_nonneg (mul_nonneg (sq_nonneg (m i)) (le_of_lt (hℓ_pos i hi))) h_diff
    have h_expand : (m i) ^ 2 * ℓ i * (ℓ i - 1) = (m i) ^ 2 * (ℓ i) ^ 2 - (m i) ^ 2 * ℓ i := by
      ring
    linarith
  · apply Finset.sum_nonneg
    intro i hi
    exact div_nonneg zero_le_one (le_of_lt (hℓ_pos i hi))

-- ==============================================================================
-- Part 3: Deterministic Chernoff Indicator Bound (Lemma 1B / Lemma Fermat-1B)
-- ==============================================================================

theorem indicator_exp_bound (Q Q_crit θ : ℝ) (hθ : 0 ≤ θ) :
    Set.indicator {x : ℝ | Q_crit ≤ x} (fun _ => (1 : ℝ)) Q ≤
      Real.exp (θ * (Q - Q_crit)) := by
  by_cases hQ : Q_crit ≤ Q
  · have hmem : Q ∈ {x : ℝ | Q_crit ≤ x} := hQ
    rw [Set.indicator_of_mem hmem]
    have h_nonneg : 0 ≤ θ * (Q - Q_crit) := mul_nonneg hθ (sub_nonneg.mpr hQ)
    exact Real.one_le_exp h_nonneg
  · have hnmem : Q ∉ {x : ℝ | Q_crit ≤ x} := hQ
    rw [Set.indicator_of_notMem hnmem]
    exact le_of_lt (Real.exp_pos _)

-- ==============================================================================
-- Part 4: Rank-1 Schur Complement Perturbation Form (Lemma BSD-1)
-- ==============================================================================

theorem rank1_schur_complement_form
    {ι : Type*} (s : Finset ι) (d u m : ι → ℝ) :
    (∑ i ∈ s, d i * (m i) ^ 2) -
      (1 / (1 + ∑ i ∈ s, (u i) ^ 2 / d i)) * (∑ i ∈ s, u i * m i) ^ 2 =
    (∑ i ∈ s, d i * (m i) ^ 2) -
      ((∑ i ∈ s, u i * m i) ^ 2) / (1 + ∑ i ∈ s, (u i) ^ 2 / d i) := by
  ring

end NumberTheoreticUnifiedTheory
