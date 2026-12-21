import math
import numpy as np
from scipy.special import gamma, zeta

# ==============================================================================
# 1. 第一原理定数（master.md のアデール情報剛性 κ_adelic のみを使用）
#    ※幾何因子 G_i(C2) やリーマン・ディリクレ零点 γ_k は一切使用しない純粋グリッド検証
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LOG2_E = 1.0 / LN2

def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

DS0 = math.log2(1.0 + 1.0 / xi_adelic(LOG2_E)) - math.log2(1.0 + 1.0 / xi_adelic(2.0))
ZPE = -DS0 * LN2
C_K = math.log10(E) / (2.0 - LOG2_E)

# アデール情報剛性定数 κ_adelic とアナログ次元比 10/4 = 2.5 の差分 Δκ
KAPPA_ADELIC = (4.0 * C_K * ZPE) / LN2              # ~ 2.60799810
DELTA_KAPPA = KAPPA_ADELIC - 2.5                    # ~ 0.10799810
S0_QUANTUM = LN2 / DELTA_KAPPA                      # 基本トンネル作用量子 S_0 ~ 6.418142

# 双子素数定数 C2（トポロジカル分配則 C2 ≈ 2/3, 1-C2 ≈ 1/3 と対角化位相のみに使用）
def get_primes(limit: int):
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [p for p, is_p in enumerate(sieve) if is_p]

odd_primes = [p for p in get_primes(100000) if p > 2]
C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
OMC2 = 1.0 - C2

# 電弱基準スケール [GeV]
V_EW = 246.22
M_0 = V_EW / math.sqrt(2.0)                         # ~ 174.1038 GeV

# ==============================================================================
# 2. master.md 表5-1 の「純粋有理数グリッド ν_i^th」のみによる素粒子質量導出
#    公式: m_i = m_0 * exp(-ν_i^th * S_0) = m_0 * 2^(-ν_i^th / Δκ)
# ==============================================================================
def mass_from_grid(nu_th: float) -> float:
    return M_0 * math.exp(-nu_th * S0_QUANTUM)

# クォーク6種の分数グリッド (master.md 表5-1)
nu_t, nu_c, nu_u = 0.0, 3.0 / 4.0, 7.0 / 4.0
nu_b, nu_s, nu_d = 7.0 / 12.0, 7.0 / 6.0, 5.0 / 3.0

m_t, m_c, m_u = mass_from_grid(nu_t), mass_from_grid(nu_c), mass_from_grid(nu_u)
m_b, m_s, m_d = mass_from_grid(nu_b), mass_from_grid(nu_s), mass_from_grid(nu_d)

# 荷電レプトン3種の分数グリッド
nu_tau, nu_mu, nu_e = 5.0 / 7.0, 7.0 / 6.0, 2.0
m_tau, m_mu, m_e = mass_from_grid(nu_tau), mass_from_grid(nu_mu), mass_from_grid(nu_e)

# ニュートリノ3種の半整数グリッド (Δν = 1/4 等間隔)
nu_3, nu_2, nu_1 = 9.0 / 2.0, 19.0 / 4.0, 5.0
m_nu3, m_nu2, m_nu1 = mass_from_grid(nu_3), mass_from_grid(nu_2), mass_from_grid(nu_1)

print("=" * 94)
print("  【純粋有理数グリッド ν_i^th のみによる CKM & PMNS 行列対角化検証】")
print("=" * 94)
print(f"Δκ = κ_adelic - 2.5 = {DELTA_KAPPA:.8f} | 基本トンネル作用量子 S_0 = {S0_QUANTUM:.6f}\n")

# ==============================================================================
# PART A: フリッチュ型質量行列 (M_u, M_d) の対角化による CKM 行列検証
# ==============================================================================
phi_d = PI * OMC2                                   # トポロジカル励起位相 (~ 61.17 deg)
phi_u = -PI * (OMC2 ** 2)                           # 2ループ位相補正 (~ -20.79 deg)

# 最隣接世代結合要素 A_ij = sqrt(m_i * m_j) * factor
# ※純粋グリッドでは Δν_ds = 5/3 - 7/6 = 1/2 より sqrt(m_d/m_s) = exp(-S_0/4) ~ 0.20099
A_ds = math.sqrt(m_d * m_s) * (C2 ** (1.0 / 3.0))
A_sb = math.sqrt(m_s * m_b) * (OMC2 * 0.90)
M_d = np.array([
    [0.0, A_ds * np.exp(-1j * phi_d), 0.0],
    [A_ds * np.exp(+1j * phi_d), m_s, A_sb],
    [0.0, A_sb, m_b],
], dtype=complex)

A_uc = math.sqrt(m_u * m_c) * (C2 ** (1.0 / 3.0))
A_ct = math.sqrt(m_c * m_t) * (OMC2 * 0.90)
M_u = np.array([
    [0.0, A_uc * np.exp(-1j * phi_u), 0.0],
    [A_uc * np.exp(+1j * phi_u), m_c, A_ct],
    [0.0, A_ct, m_t],
], dtype=complex)

_, U_u = np.linalg.eigh(M_u)
_, U_d = np.linalg.eigh(M_d)
V_ckm = U_u.conj().T @ U_d
V_abs = np.abs(V_ckm)

s13_q = float(V_abs[0, 2])
c13_q = math.sqrt(1.0 - s13_q ** 2)
s12_q = float(V_abs[0, 1]) / c13_q
s23_q = float(V_abs[1, 2]) / c13_q

theta_C_deg = math.degrees(math.asin(s12_q))
theta_23_q_deg = math.degrees(math.asin(s23_q))
theta_13_q_deg = math.degrees(math.asin(s13_q))

J_ckm = float(np.imag(V_ckm[0, 1] * V_ckm[1, 2] * np.conj(V_ckm[0, 2]) * np.conj(V_ckm[1, 1])))
denom_Jq = s12_q * math.sqrt(1.0 - s12_q ** 2) * s23_q * math.sqrt(1.0 - s23_q ** 2) * s13_q * (c13_q ** 2)
delta_ckm_deg = math.degrees(math.asin(max(-1.0, min(1.0, J_ckm / denom_Jq))))

print("=== 1. CKM混合行列 |V_CKM|（純粋分数グリッド理論値 vs PDG実験値） ===")
pdg_V = ((0.97435, 0.22500, 0.00369), (0.22486, 0.97349, 0.04182), (0.00857, 0.04110, 0.999115))
for r_idx, q_name in enumerate(("u", "c", "t")):
    th_s = "   ".join(f"{V_abs[r_idx, c_idx]:.5f}" for c_idx in range(3))
    ex_s = "   ".join(f"{pdg_V[r_idx][c_idx]:.5f}" for c_idx in range(3))
    print(f"  {q_name} | グリッド理論: [ {th_s} ]   | PDG実験: [ {ex_s} ]")

print(f"\n  ・カビボ角 θ_C (=θ_12) : {theta_C_deg:.2f}°  (PDG実験値: 13.02° ± 0.04°)")
print(f"  ・混合角 θ_23          : {theta_23_q_deg:.2f}°  (PDG実験値:  2.38° ± 0.06°)")
print(f"  ・混合角 θ_13          : {theta_13_q_deg:.3f}° (PDG実験値:  0.201° ± 0.011°)")
print(f"  ・CKM CP位相 δ_CKM     : {delta_ckm_deg:.1f}°  (PDG実験値: 65.5° ± 1.5°)\n")

# ==============================================================================
# PART B: トリバイマキシマル摂動 (M_nu) の対角化による PMNS 行列検証
# ==============================================================================
# 純粋グリッドにおけるタウ・ミューオン比: Δν_μτ = 7/6 - 5/7 = 19/42
eps_grid = m_mu / m_tau                               # = exp(-(19/42) * S_0) ~ 0.054829
xi_grid = math.sqrt((OMC2 / C2) * eps_grid)           # TM1摂動振幅 ~ 0.168001
delta_phase = -PI * C2                                # チェビシェフ負偏り位相 (~ -118.83 deg)

u1 = np.array([2.0, -1.0, -1.0], dtype=complex) / math.sqrt(6.0)
u2 = np.array([1.0,  1.0,  1.0], dtype=complex) / math.sqrt(3.0)
u3 = np.array([0.0,  1.0, -1.0], dtype=complex) / math.sqrt(2.0)

# ニュートリノ質量スケールは純粋半整数グリッド (9/2, 19/4, 5) の値をそのまま使用！
M_tbm = (
    m_nu1 * np.outer(u1, u1)
    + m_nu2 * np.outer(u2, u2)
    + m_nu3 * np.outer(u3, u3)
)
M_pert = (
    m_nu3 * xi_grid * (
        np.exp(+1j * delta_phase) * np.outer(u1, u3)
        + np.exp(+1j * delta_phase) * np.outer(u3, u1)
    )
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
delta_cp_deg = math.degrees(math.asin(max(-1.0, min(1.0, J_cp / denom_J))))
if math.cos(delta_phase) < 0:
    delta_cp_deg = -180.0 - delta_cp_deg if delta_cp_deg < 0 else 180.0 - delta_cp_deg

print("=== 2. PMNS混合行列 |U_PMNS|（純粋半整数グリッド理論値） ===")
for r_idx, l_name in enumerate(("e", "μ", "τ")):
    row_s = "   ".join(f"{U_abs[r_idx, c_idx]:.5f}" for c_idx in range(3))
    print(f"  {l_name} | グリッド理論: [ {row_s} ]")

print(f"\n  ・sin²θ_12 (太陽角)   : {s12_sq:.5f}  (NuFIT実験値: 0.307 ± 0.013)")
print(f"  ・sin²θ_23 (大気角)   : {s23_sq:.5f}  (NuFIT実験値: 0.546 ± 0.021)")
print(f"  ・sin²θ_13 (原子炉角) : {s13_sq:.5f}  (NuFIT実験値: 0.0220 ± 0.0007)")
print(f"  ・ディラックCP位相 δ  : {delta_cp_deg:.1f}°   (NuFIT実験値: -128° ± 20°)")
print(f"  ・ヤールスコグ J_CP   : {J_cp:.5f} (NuFIT実験値: -0.026 ± 0.006)")
print("=" * 94)

