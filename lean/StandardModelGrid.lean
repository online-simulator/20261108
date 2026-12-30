import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Basic.Complex.Basic
import Mathlib.Data.Matrix.Basic
import Mathlib.LinearAlgebra.Matrix.ConjTranspose
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

open Real Complex Matrix

namespace NumberTheoreticUnifiedTheory

/-!
# Formalization of Rational-Grid Mass Quantization & Fritzsch Relative-Phase Invariance
Corresponds to:
- `master.md` / `master_en.md`, Sections 5.2, 5.3, & 5.4
- `particle.md` / `particle_en.md`, Sections 5.1, 6.1, & 6.2
- `Fermat.md` / `Fermat_en.md`, Section 5.2.3 (`KS-Resonant (24, 27)` Yukawa Hierarchy)
-/

-- ==============================================================================
-- Part 1: Fundamental Action Quantum S₀ = ln 2 / Δκ & Binary Rational Grid
-- ==============================================================================

/-- Fundamental tunneling action quantum `S₀ = ln 2 / Δκ`. -/
noncomputable def fundamental_action_quantum (dk : ℝ) : ℝ :=
  Real.log 2 / dk

/--
**Positivity of `S₀` & Exact Binary Grid Scaling (`master.md`, Section 5.2):**
Whenever `Δκ = κ_adelic - 10/4 > 0`, the action quantum `S₀ = ln 2 / Δκ` is
strictly positive, and the Boltzmann weight at rational grid index `ν` reduces
identically to `exp(-ν * S₀) = 2 ^ (-ν / Δκ)`.
-/
theorem fundamental_action_quantum_pos_and_grid
    (dk nu : ℝ) (hdk : dk > 0) :
    fundamental_action_quantum dk > 0 ∧
    Real.exp (-nu * fundamental_action_quantum dk) = (2 : ℝ) ^ (-nu / dk) := by
  unfold fundamental_action_quantum
  have hln2 : Real.log 2 > 0 := Real.log_pos (by norm_num)
  refine ⟨div_pos hln2 hdk, ?_⟩
  rw [Real.rpow_def_of_pos (by norm_num : (0 : ℝ) < 2)]
  congr 1
  ring

-- ==============================================================================
-- Part 2: LCM = 840 = 5 * |PSL(2,7)| Rational Grid Alignment
-- ==============================================================================

/--
**Rational Grid Denominator Lock (`LCM = 840 = 5 * 168`) & Holographic Ceiling `[0, 5]`:**
Verifies that the Klein-holographic denominator bound `840 = 5 * 168` is divisible
by every rational grid denominator `{1, 3, 5, 6, 7}` across the 17 Standard Model
particles, and that every canonical grid index `ν_i^th` lies within `[0, 5]`.
-/
theorem rational_grid_lcm_840_alignment :
    let lcm_840 : ℕ := 5 * 168
    let nu_t : ℚ := 0
    let nu_Z : ℚ := 2 / 7
    let nu_W : ℚ := 1 / 3
    let nu_H : ℚ := 1 / 6
    let nu_d : ℚ := 12 / 5
    let nu_u : ℚ := 13 / 5
    let nu_e : ℚ := 14 / 5
    let nu_nutau : ℚ := 24 / 5
    lcm_840 = 840 ∧
    (1 : ℕ) ∣ lcm_840 ∧
    (3 : ℕ) ∣ lcm_840 ∧
    (5 : ℕ) ∣ lcm_840 ∧
    (6 : ℕ) ∣ lcm_840 ∧
    (7 : ℕ) ∣ lcm_840 ∧
    0 ≤ nu_t ∧ nu_t ≤ 5 ∧
    0 ≤ nu_Z ∧ nu_Z ≤ 5 ∧
    0 ≤ nu_W ∧ nu_W ≤ 5 ∧
    0 ≤ nu_H ∧ nu_H ≤ 5 ∧
    0 ≤ nu_d ∧ nu_d ≤ 5 ∧
    0 ≤ nu_u ∧ nu_u ≤ 5 ∧
    0 ≤ nu_e ∧ nu_e ≤ 5 ∧
    0 ≤ nu_nutau ∧ nu_nutau ≤ 5 := by
  dsimp only
  refine ⟨by decide, by decide, by decide, by decide, by decide, by decide, ?_⟩
  norm_num

-- ==============================================================================
-- Part 3: Fritzsch Nearest-Neighbor Hermitian Texture & Phase Reparametrization
-- ==============================================================================

/-- Complex phase factor `exp(i * φ)` on `ℂ`. -/
noncomputable def cphase (φ : ℝ) : ℂ :=
  Complex.exp ((φ : ℂ) * Complex.I)

lemma cphase_zero : cphase 0 = 1 := by
  unfold cphase
  simp

lemma conj_cphase (φ : ℝ) : starRingEnd ℂ (cphase φ) = cphase (-φ) := by
  unfold cphase
  rw [← Complex.exp_conj]
  congr 1
  simp [Complex.conj_ofReal]

lemma cphase_mul_cphase (φ₁ φ₂ : ℝ) : cphase φ₁ * cphase φ₂ = cphase (φ₁ + φ₂) := by
  unfold cphase
  rw [← Complex.exp_add]
  congr 1
  push_cast
  ring

/--
$3 \times 3$ Hermitian Fritzsch nearest-neighbor Yukawa matrix governed by
`S₄ ⊂ PSL(2,7)` topological zero-selection rules (`(1,1) = (1,3) = (3,1) = 0`).
-/
noncomputable def fritzschMatrix (a b c : ℝ) (φ₁₂ φ₂₃ : ℝ) : Matrix (Fin 3) (Fin 3) ℂ :=
  !![0, (a : ℂ) * cphase φ₁₂, 0;
     (a : ℂ) * cphase (-φ₁₂), (b : ℂ), (c : ℂ) * cphase φ₂₃;
     0, (c : ℂ) * cphase (-φ₂₃), 0]

/-- Diagonal $3 \times 3$ phase reparametrization matrix `diag(e^{i θ₁}, e^{i θ₂}, e^{i θ₃})`. -/
noncomputable def diagPhaseMatrix (θ₁ θ₂ θ₃ : ℝ) : Matrix (Fin 3) (Fin 3) ℂ :=
  Matrix.diagonal ![cphase θ₁, cphase θ₂, cphase θ₃]

/--
**Hermiticity & Diagonal Phase Reparametrization of the Fritzsch Matrix:**
Proves that `fritzschMatrix a b c φ₁₂ φ₂₃` is strictly Hermitian (`Mᴴ = M`) and
that conjugating by `P = diag(e^{i θ₁}, e^{i θ₂}, e^{i θ₃})` shifts the phases
to `φ₁₂' = φ₁₂ + θ₁ - θ₂` and `φ₂₃' = φ₂₃ + θ₂ - θ₃`.
-/
theorem fritzsch_hermitian_and_relative_phase_invariance
    (a b c φ₁₂ φ₂₃ θ₁ θ₂ θ₃ : ℝ) :
    (fritzschMatrix a b c φ₁₂ φ₂₃)ᴴ = fritzschMatrix a b c φ₁₂ φ₂₃ ∧
    diagPhaseMatrix θ₁ θ₂ θ₃ * fritzschMatrix a b c φ₁₂ φ₂₃ * (diagPhaseMatrix θ₁ θ₂ θ₃)ᴴ =
      fritzschMatrix a b c (φ₁₂ + θ₁ - θ₂) (φ₂₃ + θ₂ - θ₃) := by
  constructor
  · ext i j
    fin_cases i <;> fin_cases j <;>
      simp [fritzschMatrix, conj_cphase]
  · have h01 : cphase θ₁ * ((a : ℂ) * cphase φ₁₂) * cphase (-θ₂) =
        (a : ℂ) * cphase (φ₁₂ + θ₁ - θ₂) := by
      calc
        cphase θ₁ * ((a : ℂ) * cphase φ₁₂) * cphase (-θ₂)
          = (a : ℂ) * (cphase θ₁ * cphase φ₁₂ * cphase (-θ₂)) := by ring
        _ = (a : ℂ) * cphase (φ₁₂ + θ₁ - θ₂) := by
            rw [cphase_mul_cphase, cphase_mul_cphase]
            congr 2
            ring
    have h10 : cphase θ₂ * ((a : ℂ) * cphase (-φ₁₂)) * cphase (-θ₁) =
        (a : ℂ) * cphase (θ₂ - (φ₁₂ + θ₁)) := by
      calc
        cphase θ₂ * ((a : ℂ) * cphase (-φ₁₂)) * cphase (-θ₁)
          = (a : ℂ) * (cphase θ₂ * cphase (-φ₁₂) * cphase (-θ₁)) := by ring
        _ = (a : ℂ) * cphase (θ₂ - (φ₁₂ + θ₁)) := by
            rw [cphase_mul_cphase, cphase_mul_cphase]
            congr 2
            ring
    have h11 : cphase θ₂ * (b : ℂ) * cphase (-θ₂) = (b : ℂ) := by
      calc
        cphase θ₂ * (b : ℂ) * cphase (-θ₂)
          = (b : ℂ) * (cphase θ₂ * cphase (-θ₂)) := by ring
        _ = (b : ℂ) := by
            rw [cphase_mul_cphase, add_neg_cancel, cphase_zero, mul_one]
    have h12 : cphase θ₂ * ((c : ℂ) * cphase φ₂₃) * cphase (-θ₃) =
        (c : ℂ) * cphase (φ₂₃ + θ₂ - θ₃) := by
      calc
        cphase θ₂ * ((c : ℂ) * cphase φ₂₃) * cphase (-θ₃)
          = (c : ℂ) * (cphase θ₂ * cphase φ₂₃ * cphase (-θ₃)) := by ring
        _ = (c : ℂ) * cphase (φ₂₃ + θ₂ - θ₃) := by
            rw [cphase_mul_cphase, cphase_mul_cphase]
            congr 2
            ring
    have h21 : cphase θ₃ * ((c : ℂ) * cphase (-φ₂₃)) * cphase (-θ₂) =
        (c : ℂ) * cphase (θ₃ - (φ₂₃ + θ₂)) := by
      calc
        cphase θ₃ * ((c : ℂ) * cphase (-φ₂₃)) * cphase (-θ₂)
          = (c : ℂ) * (cphase θ₃ * cphase (-φ₂₃) * cphase (-θ₂)) := by ring
        _ = (c : ℂ) * cphase (θ₃ - (φ₂₃ + θ₂)) := by
            rw [cphase_mul_cphase, cphase_mul_cphase]
            congr 2
            ring
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [diagPhaseMatrix, fritzschMatrix, Matrix.mul_apply, Fin.sum_univ_three,
            conj_cphase, h01, h10, h11, h12, h21]

-- ==============================================================================
-- Part 4: S₄ Octant Topological Phases & KS-Resonant (24, 27) Hierarchy
-- ==============================================================================

/--
**`S₄` Octant Topological Phase Lock (`Fermat.md`, Section 5.2.3):**
For the twin-prime constant `0 < C₂ < 1`, the quark topological phase
`φ_d = π * (1 - C₂)` lies strictly in `(0, π)` and the charged-lepton phase
`φ_l = -π * C₂` lies strictly in `(-π, 0)`.
-/
theorem s4_octant_topological_phase_lock (C2 : ℝ) (hC2_pos : 0 < C2) (hC2_lt1 : C2 < 1) :
    let phi_d := Real.pi * (1 - C2)
    let phi_l := -Real.pi * C2
    0 < phi_d ∧ phi_d < Real.pi ∧ -Real.pi < phi_l ∧ phi_l < 0 := by
  intro phi_d phi_l
  dsimp only [phi_d, phi_l]
  have hpi : 0 < Real.pi := Real.pi_pos
  refine ⟨?_, ?_, ?_, ?_⟩
  · exact mul_pos hpi (by linarith)
  · nlinarith
  · nlinarith
  · nlinarith

/--
**Three-Generation Mass Hierarchy Order on `KS-Resonant (24, 27)` (`Table 8`):**
Given rational grid indices `0 ≤ ν₃ < ν₂ < ν₁` and `S₀ > 0`, proves strict
inter-generational mass ordering `m₃ > m₂ > m₁ > 0` across all charged fermion
sectors (`m_i = m₀ * exp(-ν_i * S₀)`).
-/
theorem ks_24_27_yukawa_hierarchy_order
    (m0 S0 nu1 nu2 nu3 : ℝ)
    (hm0 : m0 > 0) (hS0 : S0 > 0) (h32 : nu3 < nu2) (h21 : nu2 < nu1) :
    let m1 := m0 * Real.exp (-nu1 * S0)
    let m2 := m0 * Real.exp (-nu2 * S0)
    let m3 := m0 * Real.exp (-nu3 * S0)
    m3 > m2 ∧ m2 > m1 ∧ m1 > 0 := by
  intro m1 m2 m3
  dsimp only [m1, m2, m3]
  have he1 : -nu1 * S0 < -nu2 * S0 := by nlinarith
  have he2 : -nu2 * S0 < -nu3 * S0 := by nlinarith
  refine ⟨?_, ?_, ?_⟩
  · exact mul_lt_mul_of_pos_left (Real.exp_lt_exp.mpr he2) hm0
  · exact mul_lt_mul_of_pos_left (Real.exp_lt_exp.mpr he1) hm0
  · exact mul_pos hm0 (Real.exp_pos _)

end NumberTheoreticUnifiedTheory
