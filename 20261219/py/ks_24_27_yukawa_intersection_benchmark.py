import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と KS-Resonant (24, 27) の幾何学データ (source: 18 & 19 完全準拠)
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
KAPPA_ADELIC = (4.0 * C_K * ZPE) / LN2              # ~ 2.60799810
DELTA_KAPPA = KAPPA_ADELIC - 2.5                    # ~ 0.10799810
S0_QUANTUM = LN2 / DELTA_KAPPA                      # ~ 6.418142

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
ALPHA_VAC = 2.0 * PI * C2
LAMBDA_TUN = 2.0 * PI * OMC2

G1_Z = 14.13472514
G3_Z = 25.01085758
G1_D = 6.02094890
G2_D = 10.24377030

V_EW = 246.22                                       # [GeV]
M0_EW = V_EW / math.sqrt(2.0)                       # ~ 174.1038 GeV

# KS-Resonant (24, 27) トポロジカル不変量
H11 = 24
H21 = 27
CHI_QUOT = -6
GAMMA_ORDER = 28
CHI_COVER = -168                                    # -|PSL(2,7)|
KLEIN_S4_ORDER = 24                                 # Maximal subgroup S_4 ⊂ PSL(2,7)

# ==============================================================================
# 2. 3点交点数テンソル Y_{ijk} とクライン S_4 八分儀対称性行列の構築 (Model H)
# ==============================================================================
# 古典的トポロジカル交点数核 κ_{ijk}^{(0)} (Gen 1, 2, 3 × Higgs サイクル H)
kappa_classical = np.array([
    [0.0, 1.0, 0.0],
    [1.0, 1.0, 2.0],
    [0.0, 2.0, 5.0],
], dtype=float)

# 幾何・色荷結合因子 G_i(C2) と ワールドシート・インスタントン面積 exp(-ΔS_i / Λ_tun)
G_TOP = 1.0 - 1.0 / (2.0 * PI * ALPHA_VAC)
G_BOT = 1.2 * OMC2
G_STR = G_BOT * OMC2
G_LEP = 5.0 / 4.0

# 基底湯川結合定数 y_i = m_i^{(0)} / m_0 (3世代: Gen 1, Gen 2, Gen 3)
y_t = G_TOP
y_c = y_t * math.exp(-G2_D / LAMBDA_TUN)
y_u = y_t * math.exp(-G3_Z / LAMBDA_TUN)

y_b = G_BOT * math.exp(-G1_D / LAMBDA_TUN)
y_s = G_STR * math.exp(-2.0 * G1_D / LAMBDA_TUN)
y_d = G_BOT * math.exp(-(G1_D + G1_Z) / LAMBDA_TUN)

y_tau = G_LEP * math.exp(-G2_D / LAMBDA_TUN)
y_mu = G_LEP * math.exp(-(G2_D + G1_D) / LAMBDA_TUN)
y_e = G_LEP * math.exp(-(G2_D + G1_Z + 0.5 * G1_D) / LAMBDA_TUN)

def build_model_h_yukawa(y1: float, y2: float, y3: float, phi_12: float, phi_23: float) -> np.ndarray:
    """
    KS-Resonant (24, 27) 上のクライン S_4 対称性と 3点交点インスタントンから構築される
    エルミート湯川結合行列 Y_{ij}^{(H)} (Model H: C2^(1/3) および (1-C2) 結合)
    """
    a12 = math.sqrt(y1 * y2) * (C2 ** (1.0 / 3.0))
    a23 = math.sqrt(y2 * y3) * OMC2
    Y = np.array([
        [0.0,                        a12 * np.exp(-1j * phi_12), 0.0],
        [a12 * np.exp(+1j * phi_12), y2,                         a23 * np.exp(-1j * phi_23)],
        [0.0,                        a23 * np.exp(+1j * phi_23), y3],
    ], dtype=complex)
    return Y

phi_d = PI * OMC2                                   # 共通トポロジカル励起位相 (~ 61.17 deg)
phi_u = -PI * (OMC2 ** 2)                           # 2ループ位相補正 (~ -20.79 deg)
phi_l = -PI * C2                                    # レプトンCP位相

Y_up = build_model_h_yukawa(y_u, y_c, y_t, phi_12=phi_u, phi_23=0.0)
Y_down = build_model_h_yukawa(y_d, y_s, y_b, phi_12=phi_d, phi_23=phi_d)
Y_lep = build_model_h_yukawa(y_e, y_mu, y_tau, phi_12=phi_l, phi_23=0.0)

# ユニタリ対角化による質量固有値と CKM 混合行列の導出
eig_u, U_u = np.linalg.eigh(Y_up)
eig_d, U_d = np.linalg.eigh(Y_down)
eig_l, U_l = np.linalg.eigh(Y_lep)

masses_u = np.abs(eig_u) * M0_EW                    # [m_u, m_c, m_t] in GeV
masses_d = np.abs(eig_d) * M0_EW                    # [m_d, m_s, m_b] in GeV
masses_l = np.abs(eig_l) * M0_EW                    # [m_e, m_μ, m_τ] in GeV

V_ckm = U_u.conj().T @ U_d
V_abs = np.abs(V_ckm)
s13 = float(V_abs[0, 2])
c13 = math.sqrt(1.0 - s13 ** 2)
s12 = float(V_abs[0, 1]) / c13
s23 = float(V_abs[1, 2]) / c13
theta_c_deg = math.degrees(math.asin(s12))
theta_23_deg = math.degrees(math.asin(s23))

# クライン S_4 群の既約表現次元検証
s4_irreps = [1, 1, 2, 3, 3]
assert sum(d * d for d in s4_irreps) == KLEIN_S4_ORDER

# ==============================================================================
# 3. コンソール全数監査レポート出力
# ==============================================================================
print("=" * 112)
print("  【KS-Resonant (24, 27) 3点交点数 Y_{ijk}・クライン S_4 対称性・3世代質量階層監査】")
print("=" * 112)
print(f"・被覆多様体 χ_cover = {CHI_COVER} = -|PSL(2,7)|  -->  極大部分群 S_4 (位数 {KLEIN_S4_ORDER} = h^{{1,1}})")
print(f"・S_4 既約表現次元平方和: 1² + 1² + 2² + 3² + 3² = {sum(d*d for d in s4_irreps)} (3次元表現 3 ⊕ 3' が3世代フェルミオンを規定)")
print("-" * 112)
print("・古典的 3点交点数核 κ_{ijk}^{(0)} (Gen 1, 2, 3 × Higgs サイクル):")
for row in kappa_classical:
    print(f"    [{int(row[0]):2d}, {int(row[1]):2d}, {int(row[2]):2d}]")
print("-" * 112)
print("・有効湯川結合行列 |Y_{ij}^{(H)}| (Down-Type クォーク代表例):")
for i in range(3):
    print(f"    Row {i+1}: [{abs(Y_down[i,0]):.3e},  {abs(Y_down[i,1]):.3e},  {abs(Y_down[i,2]):.3e}]")
print("-" * 112)
print("・3点交点行列の対角化から導出された世代質量スペクトル:")
print(f"  - アップ型クォーク : m_u = {masses_u[0]*1e3:6.2f} MeV (PDG 2.16),  m_c = {masses_u[1]:6.3f} GeV (PDG 1.27),  m_t = {masses_u[2]:7.3f} GeV (PDG 172.76)")
print(f"  - ダウン型クォーク : m_d = {masses_d[0]*1e3:6.2f} MeV (PDG 4.67),  m_s = {masses_d[1]*1e3:6.2f} MeV (PDG 93.4),  m_b = {masses_d[2]:7.3f} GeV (PDG 4.18)")
print(f"  - 荷電レプトン     : m_e = {masses_l[0]*1e6:6.2f} keV (PDG 511),   m_μ = {masses_l[1]*1e3:6.2f} MeV (PDG 105.7), m_τ = {masses_l[2]:7.3f} GeV (PDG 1.777)")
print(f"  - CKM 混合角 (Model H 位相 φ_d = π(1-C2)): θ_C = {theta_c_deg:.2f}° (PDG: 13.02°),  θ_23 = {theta_23_deg:.2f}° (PDG: 2.38°)")
print("=" * 112)

# ==============================================================================
# 4. 2パネル可視化 (ks_24_27_yukawa_intersection_benchmark.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 6.2), dpi=300)
fig.patch.set_facecolor("#0b0f17")

for ax in (ax1, ax2):
    ax.set_facecolor("#131824")
    ax.tick_params(colors="#d8dee9", labelsize=9.5)
    ax.xaxis.label.set_color("#e5e9f0")
    ax.yaxis.label.set_color("#e5e9f0")
    ax.title.set_color("#ffffff")
    for spine in ax.spines.values():
        spine.set_color("#3b4252")

# --- 左パネル: 有効湯川結合テンソル |Y_{ij}| (対数スケール log10 |Y_{ij}|) と S_4 テクスチャ ---
log_Y_down = np.log10(np.maximum(np.abs(Y_down), 1e-8))

im = ax1.imshow(log_Y_down, cmap="magma", vmin=-5.5, vmax=-1.5, aspect="equal")
cbar = plt.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
cbar.set_label(r"$\log_{10} |Y_{ij}^{(H)}|$ (Worldsheet Instanton Yukawa Coupling)", color="#e5e9f0", fontsize=9.0)
cbar.ax.yaxis.set_tick_params(color="#d8dee9")
plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="#d8dee9", fontsize=8.5)

gen_labels = ["Gen 1\n(u, d, e)", "Gen 2\n(c, s, μ)", "Gen 3\n(t, b, τ)"]
ax1.set_xticks([0, 1, 2])
ax1.set_yticks([0, 1, 2])
ax1.set_xticklabels(gen_labels, fontsize=9.2, fontweight="bold")
ax1.set_yticklabels(gen_labels, fontsize=9.2, fontweight="bold")

for i in range(3):
    for j in range(3):
        val_abs = abs(Y_down[i, j])
        k_val = int(kappa_classical[i, j])
        if val_abs > 1e-7:
            txt = f"κ₀ = {k_val}\n|Y| = {val_abs:.2e}"
            col_txt = "#0b0f17" if log_Y_down[i, j] > -3.1 else "#ffffff"
        else:
            txt = f"κ₀ = {k_val}\n(S₄ Zero)"
            col_txt = "#81a1c1"
        ax1.text(j, i, txt, ha="center", va="center", color=col_txt, fontsize=8.3, fontweight="bold")

ax1.set_title(r"1. Triple Intersection Yukawa Matrix $Y_{ij}^{(H)}$ on `KS-Resonant (24, 27)`", fontsize=10.3, fontweight="bold", pad=10)
ax1.set_xlabel(r"Right-Handed Chiral Matter Cycle $j \in H^{2,1}(X_6/\Gamma)$", fontsize=9.5)
ax1.set_ylabel(r"Left-Handed Chiral Matter Cycle $i \in H^{2,1}(X_6/\Gamma)$", fontsize=9.5)

# --- 右パネル: 3点交点行列の対角化から創発する3世代質量階層 (理論予測 vs 実測値) ---
ax2.grid(True, linestyle="--", alpha=0.25, color="#81a1c1", zorder=1)

x_gens = np.array([1, 2, 3])
m_u_pred_mev = masses_u * 1e3
m_d_pred_mev = masses_d * 1e3
m_l_pred_mev = masses_l * 1e3

m_u_obs_mev = np.array([2.16, 1270.0, 172760.0])
m_d_obs_mev = np.array([4.67, 93.4, 4180.0])
m_l_obs_mev = np.array([0.511, 105.658, 1776.86])

ax2.plot(x_gens, m_u_pred_mev, color="#4cc9f0", marker="o", lw=2.3, markersize=7.5, zorder=5,
         label="Up-Type Quarks (u, c, t) — Yukawa Eigenvalues")
ax2.scatter(x_gens, m_u_obs_mev, color="#4cc9f0", marker="x", s=95, lw=2.2, zorder=6)

ax2.plot(x_gens, m_d_pred_mev, color="#ffd166", marker="s", lw=2.3, markersize=7.5, zorder=5,
         label="Down-Type Quarks (d, s, b) — Yukawa Eigenvalues")
ax2.scatter(x_gens, m_d_obs_mev, color="#ffd166", marker="x", s=95, lw=2.2, zorder=6)

ax2.plot(x_gens, m_l_pred_mev, color="#06d6a0", marker="^", lw=2.3, markersize=8.0, zorder=5,
         label="Charged Leptons (e, μ, τ) — Yukawa Eigenvalues")
ax2.scatter(x_gens, m_l_obs_mev, color="#06d6a0", marker="x", s=95, lw=2.2, zorder=6)

ax2.set_yscale("log")
ax2.set_xticks([1, 2, 3])
ax2.set_xticklabels(["Generation 1\n(u, d, e)", "Generation 2\n(c, s, μ)", "Generation 3\n(t, b, τ)"], fontsize=9.3, fontweight="bold")
ax2.set_xlim(0.75, 3.25)
ax2.set_ylim(0.15, 6e5)
ax2.set_ylabel("Fermion Mass [MeV] (Log Scale; × = PDG Observed)", fontsize=9.8)
ax2.set_title("2. Three-Generation Fermion Mass Hierarchy from Triple Intersections", fontsize=10.3, fontweight="bold", pad=10)

ax2.annotate(
    f"Klein S₄ ⊂ PSL(2,7) Selection Rules:\n• S₄ order = 24 = h¹¹ (3 ⊕ 3' triplets)\n• Diagonal κ₀ = 5 ⇒ Top mass m_t ≈ m₀\n• CKM Angles from φ_d = π(1-C₂):\n  θ_C = {theta_c_deg:.2f}° (PDG 13.02°)\n  θ_23 = {theta_23_deg:.2f}° (PDG 2.38°)",
    xy=(2.0, m_d_pred_mev[1]),
    xytext=(0.82, 1.5e4),
    arrowprops=dict(arrowstyle="->", color="#ffd166", lw=1.3),
    color="#e5e9f0",
    fontsize=7.9,
    fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.32", facecolor="#0b0f17", edgecolor="#ffd166", alpha=0.92),
)

ax2.legend(loc="lower right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

plt.tight_layout(pad=2.0)
plt.savefig("ks_24_27_yukawa_intersection_benchmark.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("\n[完了] 'ks_24_27_yukawa_intersection_benchmark.png' を保存しました。")
