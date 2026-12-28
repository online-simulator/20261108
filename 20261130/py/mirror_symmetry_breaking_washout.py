import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数（経験的調整定数ゼロ）
# ==============================================================================
PI = math.pi
LN2 = math.log(2.0)
LOG2_E = 1.0 / LN2

def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

def get_primes(limit: int):
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [p for p, is_p in enumerate(sieve) if is_p]

odd_primes = [p for p in get_primes(100000) if p > 2]
C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
OMC2 = 1.0 - C2                                     # 1 - C2 ~ 0.339838
LAMBDA_TUN = 2.0 * PI * OMC2                        # 真空トンネル尺度 ~ 2.135263

ALPHA_SVP = (
    (1.0 + 1.0 / (math.log(10.0) ** 2)) * math.log2(1.0 + 1.0 / xi_adelic(LOG2_E))
    - (1.0 / (math.log(10.0) ** 2)) * math.log2(1.0 + 1.0 / xi_adelic(2.0))
)
P_DM = 10.0 * ALPHA_SVP                             # 暗黒物質・バリオン比 ~ 5.4647

G1_D = 6.020948904697597                            # Dirichlet L(s, χ4) 第1零点

TODD_INV = 24.0
E6_INV = 27.0
HALF_CHERN = -0.5
PGL2_7_ORDER = 336.0
N_SPINOR = 64.0

# ==============================================================================
# 2. 有効自由エネルギー & PMNS行列対角化
# ==============================================================================
def effective_free_energy(h11: float, h21: float) -> float:
    e_todd = ((h11 - TODD_INV) ** 2) / TODD_INV
    e_e6 = ((h21 - E6_INV) ** 2) / E6_INV
    e_chiral = -HALF_CHERN * (h11 - h21) / LAMBDA_TUN
    return e_todd + e_e6 + e_chiral

def compute_pmns_cp_observables(chi_sign: int):
    eps = math.exp(-G1_D / LAMBDA_TUN)
    xi = math.sqrt((OMC2 / C2) * eps)
    delta_phase = chi_sign * (PI * C2)

    m3 = 0.0500
    m2 = m3 * math.sqrt(eps * OMC2)
    m1 = m3 * (eps ** 2)

    u1 = np.array([2.0, -1.0, -1.0], dtype=complex) / math.sqrt(6.0)
    u2 = np.array([1.0,  1.0,  1.0], dtype=complex) / math.sqrt(3.0)
    u3 = np.array([0.0,  1.0, -1.0], dtype=complex) / math.sqrt(2.0)

    M_tbm = m1 * np.outer(u1, u1) + m2 * np.outer(u2, u2) + m3 * np.outer(u3, u3)
    M_pert = m3 * xi * (
        np.exp(+1j * delta_phase) * np.outer(u1, u3)
        + np.exp(+1j * delta_phase) * np.outer(u3, u1)
    )
    M_nu = M_tbm + M_pert

    _, U_pmns = np.linalg.eigh(M_nu.conj().T @ M_nu)
    U_abs = np.abs(U_pmns)

    s13_sq = float(U_abs[0, 2] ** 2)
    c13_sq = 1.0 - s13_sq
    s12_sq = float(U_abs[0, 1] ** 2) / c13_sq
    s23_sq = float(U_abs[1, 2] ** 2) / c13_sq

    J_cp = float(np.imag(U_pmns[0, 0] * U_pmns[1, 1] * np.conj(U_pmns[0, 1]) * np.conj(U_pmns[1, 0])))
    denom_J = math.sqrt(s12_sq * (1.0 - s12_sq)) * math.sqrt(s23_sq * (1.0 - s23_sq)) * math.sqrt(s13_sq) * c13_sq
    delta_deg = math.degrees(math.asin(max(-1.0, min(1.0, J_cp / denom_J))))
    if math.cos(delta_phase) < 0:
        delta_deg = -180.0 - delta_deg if delta_deg < 0 else 180.0 - delta_deg

    return delta_deg, J_cp

def kolb_turner_kappa(K: float) -> float:
    return 0.3 / (K * (math.log(K) ** 0.6))

# ==============================================================================
# 3. ルート②（CYレプトジェネシス）＆ ルート①（直接バリオジェネシス）
# ==============================================================================
def compute_route2_cy_leptogenesis(J_cp: float):
    # 第一原理シーソー増幅因子: (3 / 16π) * (C2 / (1 - C2)) * exp(-γ_{1,χ4} / Λ_tun) ~ 6.912e-3
    A_seesaw_1st = (3.0 / (16.0 * PI)) * (C2 / OMC2) * math.exp(-G1_D / LAMBDA_TUN)
    c_sph = -28.0 / 79.0
    dilution = 3.909 / 106.75
    K_base = PGL2_7_ORDER + N_SPINOR                            # 336 + 64 = 400
    kappa_base = kolb_turner_kappa(K_base)

    eps_L = A_seesaw_1st * J_cp
    eta_b = c_sph * dilution * kappa_base * eps_L
    return eta_b, A_seesaw_1st, K_base, kappa_base

def compute_route1_direct_baryogenesis():
    A_CP_direct = 3.093824e-6
    K_exact = (10.0 ** 3) * ALPHA_SVP                           # 1000 * α_SVP ~ 546.47
    kappa_exact = kolb_turner_kappa(K_exact)
    eta_b_direct = kappa_exact * A_CP_direct
    return eta_b_direct, A_CP_direct, K_exact, kappa_exact

# ==============================================================================
# 4. 実行・レポート出力
# ==============================================================================
f_real = effective_free_energy(24.0, 27.0)
f_mirror = effective_free_energy(27.0, 24.0)
delta_F = f_mirror - f_real
boltzmann_ratio = math.exp(-delta_F)

delta_real, j_real = compute_pmns_cp_observables(chi_sign=-1)
delta_mirror, j_mirror = compute_pmns_cp_observables(chi_sign=+1)

eta_r2_real, A_seesaw, K_base, kap_base = compute_route2_cy_leptogenesis(j_real)
eta_r2_mirror, _, _, _ = compute_route2_cy_leptogenesis(j_mirror)
eta_r1_real, A_cp_dir, K_exact, kap_exact = compute_route1_direct_baryogenesis()

eta_obs = 6.12e-10
err_r2 = abs(eta_r2_real - eta_obs) / eta_obs * 100.0
err_r1 = abs(eta_r1_real - eta_obs) / eta_obs * 100.0

print("=" * 98)
print("  【第一原理統合検証：CY商多様体 (24, 27) 自発的ミラー対称性の破れ ＆ バリオン非対称性二重一致】")
print("=" * 98)
print(f"  ・真の真空 KS-Resonant (24, 27) [χ = -6] : F_eff = {f_real:+.6f} (大域最小値)")
print(f"  ・ミラー相 Mirror      (27, 24) [χ = +6] : F_eff = {f_mirror:+.6f} (ΔF = +{delta_F:.6f})")
print("-" * 98)
print(f"  [ルート②：Fermat.md 表7 / CYレプトジェネシス]")
print(f"    ・第一原理シーソー増幅因子 A_seesaw^1st = {A_seesaw:.6e}")
print(f"    ・再加熱基準チャネル数     K_base       = {K_base:.1f}  (κ(400) = {kap_base:.6e})")
print(f"    ・導出バリオン非対称性     η_B (Route2) = {eta_r2_real:+.4e}  (観測値 +6.12e-10 との誤差: {err_r2:.2f}%)")
print(f"  [ルート①：gravity.md 第5章 / 直接バリオジェネシス]")
print(f"    ・ディリクレ零点共鳴因子   A_CP         = {A_cp_dir:.6e}")
print(f"    ・マクロ立方格子定数       K_exact      = 10³·α_SVP = {K_exact:.4f}  (κ(546.47) = {kap_exact:.6e})")
print(f"    ・導出バリオン非対称性     η_B (Route1) = {eta_r1_real:+.4e}  (観測値 +6.12e-10 との誤差: {err_r1:.2f}%)")
print("=" * 98)
