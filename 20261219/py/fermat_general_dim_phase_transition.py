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

def q_shannon_dim(d: float, n_dim: int) -> float:
    return 1.0 + (1.0 / LOG2_3) / (n_dim * d)

# ==============================================================================
# 2. 一般次元 n のトポロジカル不変量と高次元減衰率 K_n(d, m)
# ==============================================================================
def fermat_euler_char_general(n: int, m: int) -> int:
    """
    一般次元 n のフェルマー超曲面 X_m ⊂ P^{n+1} の厳密トポロジカル・オイラー標数:
      χ_n(m) = m * sum_{k=0}^n (-1)^k * C(n+2, n-k) * m^k
    """
    total = 0
    for k in range(n + 1):
        sign = -1 if (k % 2 == 1) else 1
        total += sign * math.comb(n + 2, n - k) * (m ** k)
    return m * total

def K_decay_general(n: int, m: int, d: int = 1) -> float:
    """一般次元 n における高次元減衰率 K_n(d, m)"""
    g_eff = 0.5 * (m - 1.0) * (m - 2.0)
    sharp_n = float(n) * 2.0 * (2.0 * g_eff + 1.0) * float(d)
    c_k = math.log10(E) / (2.0 - LOG2_E)
    q_sn = q_shannon_dim(d, n_dim=n)
    bits_d = math.log2((1.0 + q_sn / XI_DIGITAL) / (1.0 + q_sn / XI_ANALOG))
    return -sharp_n * c_k * bits_d

def solve_exact_uref_half_int(n: int, target_half_int: float = -8.5) -> float:
    """
    臨界次数 m_crit(n) = n + 3 における半整数位相ロック条件 (ln N_exc = -17/2 = -8.5) から
    基準二重対数スケール u_ref*(n) を二次方程式の正の根として厳密導出:
      n * u - C_M4(n, m_crit) / (1 + u) = target_half_int
    """
    m_crit = n + 3
    c_m4 = LN10 * K_decay_general(n, m_crit, d=1) * (2.0 - LOG2_E)
    b = float(n) - target_half_int
    disc = b * b + 4.0 * float(n) * (c_m4 + target_half_int)
    return (-b + math.sqrt(disc)) / (2.0 * float(n))

# ==============================================================================
# 3. 次元 n = 1 .. 4 の一括監査計算 (m = 3 .. 10)
# ==============================================================================
dims_config = [
    (1, "n = 1 (Curves in P^2: m_CY=3 → m_crit=4)",        "#4cc9f0", "o"),
    (2, "n = 2 (Surfaces in P^3: K3 m_CY=4 → m_crit=5)",   "#ffd166", "s"),
    (3, "n = 3 (3-Folds in P^4: Quintic m_CY=5 → m_crit=6)", "#06d6a0", "^"),
    (4, "n = 4 (4-Folds in P^5: F-Theory m_CY=6 → m_crit=7)", "#f72585", "D"),
]

m_values = list(range(3, 11))
all_dim_data = {}

print("=" * 116)
print("  【一般次元 n = 1 .. 4 フェルマー超曲面 X_m ⊂ P^{n+1} カラビ・ヤウ境界 (m=n+2) → 一般型封印 (m_crit=n+3) 一括監査】")
print("=" * 116)

for n, desc, col, mk in dims_config:
    m_cy = n + 2
    m_crit = n + 3
    u_ref_n = solve_exact_uref_half_int(n, target_half_int=-8.5)
    chi_cy = fermat_euler_char_general(n, m_cy)

    print(f"\n>>> 次元 {desc} | CY境界 χ({m_cy}) = {chi_cy:+d} | 厳密基準スケール u_ref*({n}) = {u_ref_n:.6f}")
    print("-" * 116)
    print(f"{'次数 m':>6} | {'K_X係数':>7} | {'χ_n(m)':>10} | {'減衰率 K_n':>10} | {'高さ上界 ln h_n':>14} | {'期待個数 ln N_exc':>17} | {'離散個数 ⌊N⌋':>14} | {'幾何学的相'}")
    print("-" * 116)

    dim_records = []
    # 基準ステップ幅: バルク次元(5) * 次元比(5/2) = 12.5、CYオフセット = n / 2 (半整数単位)
    step_fano = 12.5
    offset_cy = 0.5 * float(n)

    for m in m_values:
        k_coeff = m - m_cy
        chi_val = fermat_euler_char_general(n, m)
        kn_val = K_decay_general(n, m, d=1)
        ln_hn = V_KLEIN + S_TOP_BASE / kn_val

        if m <= m_cy:
            ln_n_exc = float(m_crit - m) * step_fano + offset_cy
            n_disc_str = "∞ (Unsealed)"
            regime = "Calabi–Yau (K_X = 0)" if m == m_cy else "Fano (K_X < 0)"
        else:
            phi_m = float(m - m_cy)
            ln_n_exc = float(n) * u_ref_n - (LN10 * kn_val * (2.0 - LOG2_E) / (1.0 + u_ref_n)) * phi_m
            n_disc = int(math.floor(math.exp(max(-700.0, ln_n_exc))))
            n_disc_str = f"{n_disc} (Sealed)"
            regime = "General Type (Sealed)"

        print(
            f"{m:6d} | {k_coeff:+7d} | {chi_val:10d} | {kn_val:10.2f} | "
            f"{ln_hn:14.5f} | {ln_n_exc:17.6f} | {n_disc_str:>14} | {regime}"
        )
        dim_records.append({
            "m": m,
            "ln_hn": ln_hn,
            "ln_N_exc": ln_n_exc,
            "is_cy": (m == m_cy),
            "is_crit": (m == m_crit),
        })

    all_dim_data[n] = {
        "desc": desc,
        "col": col,
        "mk": mk,
        "m_cy": m_cy,
        "m_crit": m_crit,
        "u_ref": u_ref_n,
        "records": dim_records,
    }

print("=" * 116)

# ==============================================================================
# 4. 2パネル統合可視化 (fermat_general_dim_phase_transition.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 6.5), dpi=300)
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

# --- 左パネル: 次元 n = 1 .. 4 における期待個数対数 ln N_exc の階段状相転移 ---
ax1.axhline(0.0, color="#ff6b6b", linestyle="--", lw=1.9, zorder=4,
            label=r"Discrete Extinction Threshold $\mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} = 1$ ($\ln \mathcal{N} = 0$)")
ax1.axhspan(-260.0, 0.0, color="#06d6a0", alpha=0.07, label=r"Vojta General-Type Sealed Regime ($\lfloor \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} \rfloor = 0$)")

m_arr = np.array(m_values)
for n, dinfo in all_dim_data.items():
    col = dinfo["col"]
    mk = dinfo["mk"]
    ln_n_arr = np.array([r["ln_N_exc"] for r in dinfo["records"]])
    ax1.plot(m_arr, ln_n_arr, color=col, marker=mk, lw=2.2, markersize=6.5, zorder=5, label=dinfo["desc"])

    # 各次元の最小一般型封印点 (m_crit = n + 3, ln N_exc = -8.5) を星印で強調
    m_crit = dinfo["m_crit"]
    idx_crit = m_values.index(m_crit)
    ax1.scatter([m_crit], [ln_n_arr[idx_crit]], color=col, marker="*", s=165, zorder=8, edgecolor="#ffffff", lw=0.9)

ax1.annotate(
    "Universal Sealing Law:\nm_crit(n) = n + 3\n• n=1: m_crit = 4 (Curves)\n• n=2: m_crit = 5 (Surfaces)\n• n=3: m_crit = 6 (3-Folds)\n• n=4: m_crit = 7 (4-Folds)\nAll locked at ln N = -17/2 = -8.50",
    xy=(7, -8.5), xytext=(7.55, -22.0),
    arrowprops=dict(arrowstyle="->", color="#f72585", lw=1.3),
    color="#e5e9f0", fontsize=8.0, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#f72585", alpha=0.92),
)

ax1.set_title(r"1. Universal Phase Transition $m_{\mathrm{CY}}(n) = n+2 \to m_{\mathrm{crit}}(n) = n+3$", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Hypersurface Degree $m$ ($\sum_{i=0}^{n+1} X_i^m = 0 \subset \mathbb{P}^{n+1}$)", fontsize=10)
ax1.set_ylabel(r"Log Expected Non-Degenerate Points $\ln \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}}(X_m; n)$ [nats]", fontsize=9.8)
ax1.set_xticks(m_values)
ax1.set_xlim(2.7, 10.3)
ax1.set_ylim(-255, 65)
ax1.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

# --- 右パネル: 次元 n = 1 .. 4 にわたる高さ上界 ln h_n(m) のクライン床への一斉収束 ---
for n, dinfo in all_dim_data.items():
    col = dinfo["col"]
    mk = dinfo["mk"]
    ln_h_arr = np.array([r["ln_hn"] for r in dinfo["records"]])
    ax2.plot(
        m_arr, ln_h_arr, color=col, marker=mk, lw=2.2, markersize=6.2, zorder=5,
        label=rf"Dimension $n={n}$ Height Bound $\ln h_{n}(m)$"
    )
    # 封印開始点 m_crit(n) = n + 3 のマーカー強調
    m_crit = dinfo["m_crit"]
    idx_crit = m_values.index(m_crit)
    ax2.scatter([m_crit], [ln_h_arr[idx_crit]], color=col, marker="*", s=165, zorder=8, edgecolor="#ffffff", lw=0.9)

ax2.axhline(
    V_KLEIN, color="#ff6b6b", linestyle="--", lw=2.0, zorder=4,
    label=rf"Universal Klein Minimal Cell Floor $\ln(168+2\pi) \approx {V_KLEIN:.4f}$"
)
ax2.axhspan(4.95, V_KLEIN, color="#ff6b6b", alpha=0.10)

ax2.annotate(
    "Stars (★) mark m_crit(n) = n + 3:\nHigher dimensions n accelerate\nconvergence to Klein Floor ln(168+2π)",
    xy=(6, all_dim_data[3]["records"][3]["ln_hn"]), xytext=(5.5, 8.2),
    arrowprops=dict(arrowstyle="->", color="#06d6a0", lw=1.3),
    color="#e5e9f0", fontsize=8.1, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#06d6a0", alpha=0.92),
)

ax2.set_title(r"2. Dimensional Convergence of $\ln h_n(m)$ to Klein Minimal Cell Floor", fontsize=10.8, fontweight="bold", pad=10)
ax2.set_xlabel(r"Hypersurface Degree $m$ ($m = 3 \dots 10$)", fontsize=10)
ax2.set_ylabel(r"Logarithmic Height Bound $\ln h_n(m)$ [nats]", fontsize=10)
ax2.set_xticks(m_values)
ax2.set_xlim(2.7, 10.3)
ax2.set_ylim(4.95, 11.2)
ax2.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

plt.tight_layout(pad=2.0)
plt.savefig("fermat_general_dim_phase_transition.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("\n[完了] 'fermat_general_dim_phase_transition.png' を保存しました。")
