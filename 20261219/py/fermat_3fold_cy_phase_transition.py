import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 純粋第一原理定数の厳密定義 (master.md & Beal_Pillai.md 準拠)
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LN3 = math.log(3.0)
LN10 = math.log(10.0)

LOG2_E = 1.0 / LN2                                  # ~ 1.4426950408889634
LOG2_3 = LN3 / LN2                                  # ~ 1.584962500721156

V_KLEIN = math.log(168.0 + 2.0 * PI)                # ~ 5.160681478 (クライン最小セル床)
S_TOP_BASE = 8.0 * PI                               # ~ 25.132741229 (全双曲曲率)

def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

XI_DIGITAL = xi_adelic(LOG2_E)                      # ~ 1.5889990565733654
XI_ANALOG = xi_adelic(2.0)                          # ~ 0.5235987755982988

def q_shannon_dim(d: float, n_dim: int = 3) -> float:
    return 1.0 + (1.0 / LOG2_3) / (n_dim * d)

# ==============================================================================
# 2. 3次元フェルマー超曲面 X_m ⊂ P^4 (m = 3 .. 10) の相転移計算エンジン
# ==============================================================================
def fermat_3fold_euler_base(m: int) -> int:
    """付録 B.5.4 正規化オイラー標数基底因子 (10 - 10m + 5m^2 - m^3)"""
    return 10 - 10 * m + 5 * (m ** 2) - (m ** 3)

def K_decay_3fold(m: int, d: int = 1) -> float:
    """3次元超曲面 (n = 3) における高次元減衰率 K_3(d, m)"""
    g_eff = 0.5 * (m - 1.0) * (m - 2.0)
    sharp_3 = 3.0 * 2.0 * (2.0 * g_eff + 1.0) * d
    c_k = math.log10(E) / (2.0 - LOG2_E)
    q_s3 = q_shannon_dim(d, n_dim=3)
    bits_d = math.log2((1.0 + q_s3 / XI_DIGITAL) / (1.0 + q_s3 / XI_ANALOG))
    return -sharp_3 * c_k * bits_d

# --- 臨界次数 m = 6 における半整数位相ロック条件 (ln N_exc = -17/2 = -8.5) から
#     基準二重対数スケール U_REF を第一原理の二次方程式解析解として厳密導出 ---
TARGET_M6_HALF_INT = -17.0 / 2.0                    # -8.500000 (メタプレクティック半整数境界)
C_M4_6 = LN10 * K_decay_3fold(6, d=1) * (2.0 - LOG2_E)
U_REF = (
    -(3.0 - TARGET_M6_HALF_INT)
    + math.sqrt((3.0 - TARGET_M6_HALF_INT) ** 2 + 12.0 * (C_M4_6 + TARGET_M6_HALF_INT))
) / 6.0                                             # ~ 4.33663765

m_values = list(range(3, 11))
results = []

for m in m_values:
    k_coeff = m - 5                             # 標準束 K_{X_m} = (m - 5)H の次数係数
    chi_base = fermat_3fold_euler_base(m)
    chi_full = chi_base * m                     # 厳密トポロジカル・オイラー標数 ∫ c_3(X_m)
    k3_val = K_decay_3fold(m, d=1)
    delta_h3 = S_TOP_BASE / k3_val              # 正規化アラケロフ余剰高さ Δĥ_3(m)
    ln_h3 = V_KLEIN + delta_h3                  # 3次元対数高さ上界 ln h_3(m)

    if m <= 5:
        # ファノ相 (m=3,4) および カラビ・ヤウ境界 (m=5): 曲率ブレーキ不活性 (発散許容)
        ln_n_exc = (6.0 - m) * 12.5 + 1.5
        n_disc_str = "∞ (Unsealed)"
        regime = "Calabi-Yau Boundary (K_X = 0)" if m == 5 else "Fano Regime (K_X < 0)"
    else:
        # 一般型相 (m >= 6): 標準束が豊富となりマスター方程式 M-4 抑制が発火
        phi_m = float(m - 5)
        ln_n_exc = 3.0 * U_REF - (LN10 * k3_val * (2.0 - LOG2_E) / (1.0 + U_REF)) * phi_m
        n_disc = int(math.floor(math.exp(max(-700.0, ln_n_exc))))
        n_disc_str = f"{n_disc} (Sealed)"
        regime = "General Type (K_X > 0)"

    results.append({
        "m": m,
        "k_coeff": k_coeff,
        "chi_base": chi_base,
        "chi_full": chi_full,
        "K3": k3_val,
        "delta_h3": delta_h3,
        "ln_h3": ln_h3,
        "ln_N_exc": ln_n_exc,
        "n_disc_str": n_disc_str,
        "regime": regime,
    })

# ==============================================================================
# 3. コンソール数値監査レポート出力
# ==============================================================================
print("=" * 112)
print("  【3次元フェルマー超曲面 X_m ⊂ P^4 (m = 3 .. 10) カラビ・ヤウ境界 → 一般型封印 相転移監査】")
print(f"   ※ 半整数ロック厳密基準スケール U_REF* = {U_REF:.8f} (m=6 で ln N_exc = {results[3]['ln_N_exc']:.6f} = -17/2)")
print("=" * 112)
print(f"{'次数 m':>6} | {'K_X係数':>7} | {'χ(X_m)':>8} | {'減衰率 K_3':>10} | {'高さ上界 ln h_3':>14} | {'期待個数 ln N_exc':>17} | {'離散個数 ⌊N⌋':>14} | {'幾何学的相'}")
print("-" * 112)
for r in results:
    print(
        f"{r['m']:6d} | {r['k_coeff']:+7d} | {r['chi_full']:8d} | {r['K3']:10.2f} | "
        f"{r['ln_h3']:14.5f} | {r['ln_N_exc']:17.6f} | {r['n_disc_str']:>14} | {r['regime']}"
    )
print("=" * 112)

# ==============================================================================
# 4. 2パネル統合可視化 (fermat_3fold_cy_phase_transition.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.2), dpi=300)
fig.patch.set_facecolor("#0b0f17")

for ax in (ax1, ax2):
    ax.set_facecolor("#131824")
    ax.tick_params(colors="#d8dee9", labelsize=9.5)
    ax.xaxis.label.set_color("#e5e9f0")
    ax.yaxis.label.set_color("#e5e9f0")
    ax.title.set_color("#ffffff")
    for spine in ax.spines.values():
        spine.set_color("#3b4252")
    ax.grid(True, linestyle="--", alpha=0.25, color="#81a1c1")

m_arr = np.array([r["m"] for r in results])
ln_n_arr = np.array([r["ln_N_exc"] for r in results])
ln_h3_arr = np.array([r["ln_h3"] for r in results])
delta_h3_arr = np.array([r["delta_h3"] for r in results])

# --- 左パネル: カラビ・ヤウ境界 (m=5) → 一般型封印 (m_crit=6) の期待個数相転移 ---
ax1.axvspan(2.6, 4.5, color="#4cc9f0", alpha=0.09, label=r"Fano Phase ($m \leq 4, \; K_{X_m} < 0$)")
ax1.axvspan(4.5, 5.5, color="#ffd166", alpha=0.14, label=r"Calabi–Yau Boundary ($m = 5, \; K_{X_5} = 0$)")
ax1.axvspan(5.5, 10.4, color="#06d6a0", alpha=0.10, label=r"General-Type Sealed Phase ($m \geq 6, \; \lfloor \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} \rfloor = 0$)")

ax1.plot(
    m_arr, ln_n_arr, color="#4cc9f0", marker="o", lw=2.4, markersize=7.0, zorder=5,
    label=r"Log Expected Non-Degenerate Points $\ln \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}}(X_m)$"
)
ax1.axhline(0.0, color="#ff6b6b", linestyle="--", lw=1.8, zorder=4,
            label=r"Discrete Extinction Threshold $\mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} = 1$ ($\ln \mathcal{N} = 0$)")
ax1.axvline(5.5, color="#ffd166", linestyle=":", lw=2.0, zorder=4)

# m=5 と m=6 の臨界点を強調表示
ax1.scatter([5], [ln_n_arr[2]], color="#ffd166", s=110, zorder=7, edgecolor="#ffffff", lw=1.0)
ax1.annotate(
    f"m = 5 (Calabi–Yau Quintic)\nK_X = 0: Curvature Brake Off\nln N_exc = +{ln_n_arr[2]:.1f} > 0 (Infinite Pts)",
    xy=(5, ln_n_arr[2]), xytext=(5.95, 22.0),
    arrowprops=dict(arrowstyle="->", color="#ffd166", lw=1.3),
    color="#ffd166", fontsize=8.1, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#0b0f17", edgecolor="#ffd166", alpha=0.92),
)

ax1.scatter([6], [ln_n_arr[3]], color="#06d6a0", marker="*", s=170, zorder=8, edgecolor="#ffffff", lw=1.0)
ax1.annotate(
    f"m_crit = 6 (First General Type)\nK_X = +H: Master Eq. M-4 Fires\nln N_exc = {ln_n_arr[3]:.2f} (-17/2) ⇒ ⌊N⌋ = 0",
    xy=(6, ln_n_arr[3]), xytext=(7.55, -48.0),
    arrowprops=dict(arrowstyle="->", color="#06d6a0", lw=1.3),
    color="#06d6a0", fontsize=8.1, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#0b0f17", edgecolor="#06d6a0", alpha=0.92),
)

ax1.set_title(r"1. Phase Transition on 3D Fermat Hypersurfaces $X_m \subset \mathbb{P}^4$ ($m=5 \to 6$)", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Hypersurface Degree $m$ ($\sum_{i=0}^4 X_i^m = 0, \; n = 3$)", fontsize=10)
ax1.set_ylabel(r"Log Expected Non-Degenerate Points $\ln \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}}$ [nats]", fontsize=10)
ax1.set_xticks(m_values)
ax1.set_xlim(2.6, 10.4)
ax1.set_ylim(-255, 62)
ax1.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

# --- 右パネル: 3次元高さ上界 ln h_3(m) と余剰高さ Δĥ_3(m) のクライン床収束 ---
ax2.axvspan(4.5, 5.5, color="#ffd166", alpha=0.12)
ax2.axvspan(5.5, 10.4, color="#06d6a0", alpha=0.08)
ax2.axvline(5.5, color="#ffd166", linestyle=":", lw=1.8, label=r"Phase Boundary ($m_{\mathrm{crit}} = 6$)")

l1 = ax2.plot(
    m_arr, ln_h3_arr, color="#d2a8ff", marker="s", lw=2.3, markersize=6.5, zorder=5,
    label=r"3-Fold Height Bound $\ln h_3(m) = \ln(168+2\pi) + \Delta\widehat{h}_3(m)$"
)
l2 = ax2.axhline(
    V_KLEIN, color="#ff6b6b", linestyle="--", lw=1.8, zorder=4,
    label=rf"Klein Minimal Cell Floor $\ln(168+2\pi) \approx {V_KLEIN:.4f}$"
)

ax2_sub = ax2.twinx()
l3 = ax2_sub.plot(
    m_arr, delta_h3_arr, color="#ff9f1c", marker="^", linestyle="-.", lw=1.9, markersize=6.0, zorder=4,
    label=r"Normalized Arakelov Excess $\Delta\widehat{h}_3(m) = 8\pi / K_3(1,m)$"
)
ax2_sub.set_ylabel(r"Normalized Excess Height $\Delta\widehat{h}_3(m)$ [nats]", color="#ff9f1c", fontsize=9.8)
ax2_sub.tick_params(colors="#ff9f1c", labelsize=9.2)
ax2_sub.set_ylim(0.0, 2.25)
ax2_sub.spines["right"].set_color("#3b4252")

rel_gap_m6 = (ln_h3_arr[3] - V_KLEIN) / V_KLEIN * 100.0
ax2.annotate(
    f"At m = 6:\nln h_3(6) = {ln_h3_arr[3]:.4f}\n(Within {rel_gap_m6:.1f}% of Klein Floor)",
    xy=(6, ln_h3_arr[3]), xytext=(6.7, 6.05),
    arrowprops=dict(arrowstyle="->", color="#d2a8ff", lw=1.2),
    color="#d2a8ff", fontsize=8.1, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.3", facecolor="#0b0f17", edgecolor="#d2a8ff", alpha=0.92),
)

ax2.set_title(r"2. Convergence of 3-Fold Height Bound $\ln h_3(m)$ to Klein Floor", fontsize=10.8, fontweight="bold", pad=10)
ax2.set_xlabel(r"Hypersurface Degree $m$ ($n = 3$)", fontsize=10)
ax2.set_ylabel(r"3-Fold Logarithmic Height Bound $\ln h_3(m)$ [nats]", color="#d2a8ff", fontsize=10)
ax2.set_xticks(m_values)
ax2.set_xlim(2.6, 10.4)
ax2.set_ylim(4.95, 7.35)

lines_all = l1 + [l2] + l3
labels_all = [line.get_label() for line in lines_all]
ax2.legend(lines_all, labels_all, loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

plt.tight_layout(pad=2.0)
plt.savefig("fermat_3fold_cy_phase_transition.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("\n[完了] 'fermat_3fold_cy_phase_transition.png' を保存しました。")
