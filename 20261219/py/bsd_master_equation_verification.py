import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import quad

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と統一マスター方程式パラメータ (universe.md / master.md 準拠)
# ==============================================================================
PI = math.pi
GAMMA_1 = 14.134725141734693790

def _integrand(t: float) -> float:
    return math.log(t / (2.0 * PI)) / ((t * math.log(t)) ** 2)

integral_val, _ = quad(_integrand, GAMMA_1, np.inf)
L_INF = math.sqrt(2.0 * PI * integral_val)          # ~ 0.2391632423
D_CRIT = 1.0 / math.sqrt(L_INF)                     # ~ 2.04481 (下部臨界次元)
D_GAUSS = math.sqrt(2.0 * PI)                       # ~ 2.50663 (ガウス拡散極限)
D_BARRIER_3D = 3.0                                  # 3次元トポロジカル・掛谷障壁

def calc_bsd_master_invariants(N_E: float, r_an: int, I_E: float):
    """
    GL_2 (n = 2) 楕円曲線における有効次元 d_eff(E) と
    基本セル状態密度 N_sol(E) = exp(-ΔS) = (N_E * I_E)^(-4 * (1 + r_an)^2) の厳密評価
    """
    n_deg = 2.0
    W = n_deg * (1.0 + float(r_an))
    scale_factor = 1.0 + math.log(I_E) / math.log(N_E)
    d_eff = math.sqrt(max(0.0, (W * scale_factor) / L_INF))
    d_ideal = math.sqrt(W / L_INF)

    # 自己無撞着べき乗則 (master.md 第4.1節 / universe.md 定理3.2)
    log10_N_sol = -(W ** 2) * math.log10(N_E * I_E)
    log10_N_ideal = -(W ** 2) * math.log10(N_E)
    return d_eff, d_ideal, log10_N_sol, log10_N_ideal

# ==============================================================================
# 2. LMFDB 楕円曲線ベンチマークデータセット (重なりゼロ・引き出し線最適配置)
# ==============================================================================
# (ラベル, 導手 N_E, 解析的ランク r_an, Reg(E), |Sha(E)|, 表示色, 左図オフセット, 右図オフセット)
elliptic_curves = [
    ("11a1 (r=0, Sha=1)",     11.0,     0, 1.00000, 1, "#4cc9f0", (14, 18),    (-35, 16)),
    ("681b1 (r=0, Sha=9)",    681.0,    0, 1.00000, 9, "#06d6a0", (16, 28),    (18, 26)),
    ("1150b1 (r=0, Sha=4)",   1150.0,   0, 1.00000, 4, "#2ec4b6", (16, 8),     (-8, -84)),
    ("37a1 (Min r=1)",        37.0,     1, 0.05111, 1, "#ff6b6b", (14, -12),   (-122, -24)),
    ("43a1 (r=1)",            43.0,     1, 0.06282, 1, "#ff9f1c", (16, -8),    (-38, -42)),
    ("53a1 (r=1)",            53.0,     1, 0.08857, 1, "#ffd166", (22, -8),    (-18, -72)),
    ("197a1 (r=1)",           197.0,    1, 0.24498, 1, "#ffb703", (-110, 16),  (110, 12)),
    ("389a1 (Min r=2)",       389.0,    2, 0.15246, 1, "#d2a8ff", (-115, 12),  (122, 8)),
    ("5077a1 (Min r=3)",      5077.0,   3, 0.41714, 1, "#f72585", (-120, -14), (-145, 8)),
    ("234446a1 (Min r=4)",    234446.0, 4, 1.50430, 1, "#c77dff", (-130, -28), (-155, 16)),
]

results = []
for lbl, N_val, r_val, reg_val, sha_val, col, off1, off2 in elliptic_curves:
    I_val = reg_val * float(sha_val)
    d_eff, d_ideal, log10_N, log10_Ni = calc_bsd_master_invariants(N_val, r_val, I_val)
    results.append((lbl, N_val, r_val, I_val, d_eff, d_ideal, log10_N, log10_Ni, col, off1, off2))

# ==============================================================================
# 3. 2パネル可視化 (bsd_master_equation_verification.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.8), dpi=150)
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

# --- 左パネル: ランク別相分離と有効次元 d_eff(E) ---
N_grid = np.logspace(0.8, 6.0, 300)
for r_line, c_line, l_str in [
    (0, "#4cc9f0", r"Rank $r=0$ Ideal Baseline ($I=1$)"),
    (1, "#ffd166", r"Rank $r=1$ Typical Scaling"),
    (2, "#d2a8ff", r"Rank $r=2$ Ideal Baseline ($I=1$)"),
    (3, "#f72585", r"Rank $r=3$ Ideal Baseline ($I=1$)"),
    (4, "#c77dff", r"Rank $r=4$ Ideal Baseline ($I=1$)"),
]:
    if r_line == 1:
        y_line = np.sqrt(np.maximum(0.0, 2.0 * (1.0 + np.log(0.15 * np.log(N_grid)) / np.log(N_grid)) / L_INF))
    else:
        y_line = np.full_like(N_grid, math.sqrt(2.0 * (1.0 + r_line) / L_INF))
    ax1.plot(N_grid, y_line, linestyle="-.", color=c_line, lw=1.4, alpha=0.60, label=l_str)

ax1.axhspan(1.2, D_CRIT, color="#ff6b6b", alpha=0.14, label=rf"Localized Phase ($d < d_{{\mathrm{{crit}}}} \approx {D_CRIT:.3f}$)")
ax1.axhspan(D_CRIT, D_BARRIER_3D, color="#06d6a0", alpha=0.10, label=r"Diffusive Phase ($d_{\mathrm{crit}} < d < 3.0$)")
ax1.axhspan(D_BARRIER_3D, 7.6, color="#4cc9f0", alpha=0.10, label=r"Topological / Higher-Rank & $|\mathrm{Sha}|$ Barrier ($d > 3.0$)")

ax1.axhline(D_CRIT, color="#ff6b6b", linestyle="--", lw=1.8)
ax1.axhline(D_GAUSS, color="#e377c2", linestyle=":", lw=1.4)
ax1.axhline(D_BARRIER_3D, color="#4cc9f0", linestyle="--", lw=1.8)

for lbl, N_val, r_val, I_val, d_eff, d_ideal, log10_N, log10_Ni, col, off1, _ in results:
    ax1.scatter([N_val], [d_eff], color=col, s=90, zorder=7, edgecolor="#ffffff", linewidth=1.0)
    ax1.annotate(
        f"{lbl}\n(d={d_eff:.2f})",
        xy=(N_val, d_eff),
        xytext=off1,
        textcoords="offset points",
        color=col,
        fontsize=7.6,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#0b0f17", edgecolor=col, alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=col, alpha=0.85, lw=1.1),
    )

ax1.set_xscale("log")
ax1.set_xlim(5.5, 1.5e6)
ax1.set_ylim(1.35, 7.55)
ax1.set_title("1. BSD Rank & |Sha(E)| Phase Separation on Effective Dimension d_eff(E)", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Elliptic Curve Conductor $N_E$ (Log Scale)", fontsize=10)
ax1.set_ylabel(r"Effective Dimension $d_{\mathrm{eff}}(E)$", fontsize=10)
ax1.legend(loc="upper left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.4, ncol=2)

# --- 右パネル: セル状態密度 log10 N_sol(E) = -W^2 log10(N_E * I(E)) の自己無撞着べき乗則 ---
d_axis = np.linspace(1.2, 6.8, 300)
C_ref = 500.0
for r_c, ls_c in [(0, "--"), (1, "-"), (2, ":"), (3, "-."), (4, "--")]:
    W_c = 2.0 * (1.0 + r_c)
    ax2.plot(d_axis, -W_c * L_INF * (d_axis ** 2) * math.log10(C_ref), color="#81a1c1", linestyle=ls_c, lw=1.2, alpha=0.42)

ax2.axvline(D_CRIT, color="#ff6b6b", linestyle="--", lw=1.8, label=rf"$d_{{\mathrm{{crit}}}} \approx {D_CRIT:.3f}$ (37a1 Min Reg)")
ax2.axvline(D_BARRIER_3D, color="#4cc9f0", linestyle="--", lw=1.8, label=r"3D / Kakeya Barrier ($d = 3.0$)")
ax2.axvspan(1.2, D_CRIT, color="#ff6b6b", alpha=0.12)
ax2.axvspan(D_CRIT, D_BARRIER_3D, color="#06d6a0", alpha=0.08)
ax2.axvspan(D_BARRIER_3D, 6.8, color="#4cc9f0", alpha=0.08)

for lbl, N_val, r_val, I_val, d_eff, d_ideal, log10_N, log10_Ni, col, _, off2 in results:
    ax2.scatter([d_ideal], [log10_Ni], color=col, alpha=0.40, s=45, edgecolor="#ffffff", zorder=5)
    ax2.scatter([d_eff], [log10_N], color=col, marker="*", s=145, edgecolor="#ffffff", linewidth=0.9, zorder=8)
    ax2.annotate(
        "",
        xy=(d_eff, log10_N),
        xytext=(d_ideal, log10_Ni),
        arrowprops=dict(arrowstyle="->", color=col, lw=1.3, ls="--", alpha=0.70),
    )
    ax2.annotate(
        f"{lbl}\n(d={d_eff:.2f})",
        xy=(d_eff, log10_N),
        xytext=off2,
        textcoords="offset points",
        color=col,
        fontsize=7.6,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#0b0f17", edgecolor=col, alpha=0.88),
        arrowprops=dict(arrowstyle="->", color=col, alpha=0.85, lw=1.1),
    )

ax2.scatter([], [], color="#d8dee9", alpha=0.45, s=45, edgecolor="#ffffff", label=r"Ideal Base ($I(E) = 1.0$)")
ax2.scatter([], [], color="#ffd166", marker="*", s=140, edgecolor="#ffffff", label=r"Actual BSD Curve ($I(E) = \mathrm{Reg}\cdot|\mathrm{Sha}|$)")

ax2.set_title(r"2. Self-Consistent Cell Density $\log_{10} N_{\mathrm{sol}}(E) = -4(1+r)^2 \log_{10}(N_E I(E))$", fontsize=10.6, fontweight="bold", pad=10)
ax2.set_xlabel(r"Effective Dimension $d_{\mathrm{eff}}(E)$", fontsize=10)
ax2.set_ylabel(r"Log Adelic Cell State Density $\log_{10} N_{\mathrm{sol}}(E)$", fontsize=10)
ax2.set_xlim(1.30, 6.75)
ax2.set_ylim(-590, 55)
ax2.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

plt.tight_layout(pad=2.0)
plt.savefig("bsd_master_equation_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
