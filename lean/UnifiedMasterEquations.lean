import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Algebra.Order.Field.Basic

open Real

namespace NumberTheoreticUnifiedTheory

/-!
# Formalization of Unified Master Equations (M-1 to M-5)
Corresponds to `master.md` / `master_en.md`, Section 1.2:
1. `master_M1_cell_density_pos` (M-1):
   Positivity of the adelic basic cell state density `N_sol = exp(-ΔS)`.
2. `master_M2_mass_spectrum_order` (M-2):
   Monotonicity of the unified mass spectrum `m_i = m_0 * G_i * N_sol^α`.
3. `master_M3_M4_extinction_duality` (M-3 & M-4):
   Algebraic equivalence between the power-law base and the
   Height-Count Extinction Identity.
4. `master_M5_genus_critical_cutoff` (M-5a):
   Closed-form critical genus `g_crit(d)` where `Δh_hat(d, g) = ln(573/h_min)`.
5. `master_M5_spiro_quadratic_root` (M-5b):
   Positive quadratic root `u_eff(ε)` solving `u * (u + 1) = A / ν`.
-/

-- ==============================================================================
-- M-1: Adelic Basic Cell State Density N_sol = exp(-ΔS)
-- ==============================================================================

noncomputable def N_sol (dS : ℝ) : ℝ := Real.exp (-dS)

theorem master_M1_cell_density_pos (dS : ℝ) : N_sol dS > 0 := by
  exact Real.exp_pos (-dS)

-- ==============================================================================
-- M-2: Unified Mass Spectrum Equation m_i = m_0 * G_i * (N_sol_i)^α
-- ==============================================================================

noncomputable def mass_spectrum (m0 G dS alpha : ℝ) : ℝ :=
  m0 * G * Real.exp (-dS * alpha)

theorem master_M2_mass_spectrum_order
    (m0 G dS1 dS2 alpha : ℝ)
    (hm0 : m0 > 0) (hG : G > 0) (halpha : alpha > 0) (hdS : dS2 > dS1) :
    mass_spectrum m0 G dS1 alpha > mass_spectrum m0 G dS2 alpha := by
  unfold mass_spectrum
  have hmG : m0 * G > 0 := mul_pos hm0 hG
  apply mul_lt_mul_of_pos_left _ hmG
  apply Real.exp_lt_exp.mpr
  nlinarith

-- ==============================================================================
-- M-3 & M-4: Height-Count Extinction Duality Identity
-- ==============================================================================

theorem master_M3_M4_extinction_duality
    (K_dg two_minus_s Phi C_K : ℝ)
    (hK : K_dg > 0) (hCK : C_K > 0) :
    let ln_N_sol := K_dg / C_K
    let alpha_dioph := two_minus_s * Phi * C_K * Real.log 10
    let delta_h_hat := 8 * Real.pi / K_dg
    alpha_dioph * ln_N_sol =
      (8 * Real.pi * Real.log 10 / delta_h_hat) * two_minus_s * Phi := by
  intro ln_N_sol alpha_dioph delta_h_hat
  dsimp only [ln_N_sol, alpha_dioph, delta_h_hat]
  have hK_ne : K_dg ≠ 0 := ne_of_gt hK
  have hCK_ne : C_K ≠ 0 := ne_of_gt hCK
  have hpi_ne : Real.pi ≠ 0 := Real.pi_ne_zero
  field_simp [hK_ne, hCK_ne, hpi_ne]

-- ==============================================================================
-- M-5a: Closed-Form Critical Genus Boundary g_crit(d)
-- ==============================================================================

theorem master_M5_genus_critical_cutoff
    (K_d0 L_mod : ℝ) (hK0 : K_d0 > 0) (hL : L_mod > 0) :
    let g_crit := ((8 * Real.pi) / (K_d0 * L_mod) - 1) / 2
    let K_dg := K_d0 * (2 * g_crit + 1)
    let delta_h_hat := 8 * Real.pi / K_dg
    delta_h_hat = L_mod := by
  intro g_crit K_dg delta_h_hat
  dsimp only [g_crit, K_dg, delta_h_hat]
  have hK0_ne : K_d0 ≠ 0 := ne_of_gt hK0
  have hL_ne : L_mod ≠ 0 := ne_of_gt hL
  have hpi_ne : Real.pi ≠ 0 := Real.pi_ne_zero
  field_simp [hK0_ne, hL_ne, hpi_ne]
  ring

-- ==============================================================================
-- M-5b: Closed-Form Spiro Quadratic Cutoff Root u_eff(ε)
-- ==============================================================================

theorem master_M5_spiro_quadratic_root
    (A nu : ℝ) (hA : A > 0) (hnu : nu > 0) :
    let u_eff := (-1 + Real.sqrt (1 + 4 * A / nu)) / 2
    u_eff > 0 ∧ u_eff * (u_eff + 1) = A / nu := by
  intro u_eff
  dsimp only [u_eff]
  have h_ratio_pos : 4 * A / nu > 0 := div_pos (mul_pos (by norm_num) hA) hnu
  have h_lt : (1 : ℝ) < 1 + 4 * A / nu := by linarith
  have h_disc_nonneg : (0 : ℝ) ≤ 1 + 4 * A / nu := by linarith
  constructor
  · have h_sqrt_gt_one : (1 : ℝ) < Real.sqrt (1 + 4 * A / nu) := by
      have h_sq_lt : (1 : ℝ) ^ 2 < 1 + 4 * A / nu := by linarith
      exact Real.lt_sqrt_of_sq_lt h_sq_lt
    linarith
  · have h_sq : (Real.sqrt (1 + 4 * A / nu)) ^ 2 = 1 + 4 * A / nu :=
      Real.sq_sqrt h_disc_nonneg
    calc
      ((-1 + Real.sqrt (1 + 4 * A / nu)) / 2) *
          ((-1 + Real.sqrt (1 + 4 * A / nu)) / 2 + 1)
        = ((Real.sqrt (1 + 4 * A / nu)) ^ 2 - 1) / 4 := by ring
      _ = ((1 + 4 * A / nu) - 1) / 4 := by rw [h_sq]
      _ = A / nu := by ring

end NumberTheoreticUnifiedTheory
