import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数・剛性定数・真空トンネル尺度の厳密計算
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
KAPPA_MAX = 4.0 * C_K * math.log2(xi_adelic(LOG2_E) / xi_adelic(2.0))  # ~ 4.99230707
DELTA_KAPPA = KAPPA_ADELIC - 2.5                    # ~ 0.10799810
S0_QUANTUM = LN2 / DELTA_KAPPA                      # ~ 6.418142
GAMMA_PROJ = 4.0 / S0_QUANTUM                       # 4D時空射影指数 γ_proj ~ 0.623233

def get_primes(limit: int):
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [p for p, is_p in enumerate(sieve) if is_p]

odd_primes = [p for p in get_primes(100000) if p > 2]
C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
LAMBDA_TUN = 2.0 * PI * (1.0 - C2)                  # ~ 2.135263
RATIO_S0_LTUN = S0_QUANTUM / LAMBDA_TUN             # ~ 3.005785 (≈ 3)

# ==============================================================================
# 2. ピタゴラス素数 p = 137 = 4^2 + 11^2 の全27ザギエ風車分割
#    重み μ_3d が大きい順 (x=11 -> x=1) に並べることで、重い粒子(ν=0)から軽い粒子(ν=5)へ対応
# ==============================================================================
p1 = 137
windmills = []
for x in range(1, int(math.sqrt(p1)) + 1):
    rem = p1 - x * x
    if rem % 4 == 0:
        yz = rem // 4
        for y in range(1, yz + 1):
            if yz % y == 0:
                z = yz // y
                mu_3d = (x ** 3) / math.sqrt(y * z)
                windmills.append((x, y, z, math.log(mu_3d)))

# 重い側 (x=11, ln_mu = +6.5005) を先頭にして降順ソート
windmills_desc = sorted(windmills, key=lambda item: item[3], reverse=True)
ln_mu_vals = np.array([w[3] for w in windmills_desc])
ln_mu_max = float(np.max(ln_mu_vals))
delta_from_max = ln_mu_max - ln_mu_vals

# 4次元時空射影インデックス ν_windmill(x) = (4 / S_0) * (ln_mu_max - ln_mu(x))
nu_windmill_vals = GAMMA_PROJ * delta_from_max

DELTA_LN_MU = float(np.max(delta_from_max))         # ~ 8.263719
PROJ_4D_SPAN = 4.0 * DELTA_LN_MU                    # ~ 33.054876
M_0 = 246.22e9 / math.sqrt(2.0)
EMP_TOTAL_SPAN = math.log(M_0 / 0.0010)             # ~ 32.7907
FIVE_S0_SPAN = 5.0 * S0_QUANTUM                     # ~ 32.0907
KMAX_S0_SPAN = KAPPA_MAX * S0_QUANTUM               # ~ 32.0413

print("=" * 98)
print("  【上下直接比較検証（重み降順 x=11 -> x=1）】 p=137 6プラトー vs 素粒子有理数グリッド ν_i^th")
print("=" * 98)
for x_core in [11, 9, 7, 5, 3, 1]:
    sub = [nu_windmill_vals[i] for i, w in enumerate(windmills_desc) if w[0] == x_core]
    print(f"  Plateau x = {x_core:2d} ({len(sub)} states) : ν_windmill = {sub[0]:.4f}")
print("=" * 98)

# ==============================================================================
# 3. 4パネル統合図版の描画 (左列: 上下同一横軸 [0, 5] 完全同期レイアウト)
# ==============================================================================
fig, axes = plt.subplots(2, 2, figsize=(16.6, 11.8), dpi=150)
fig.patch.set_facecolor("#0b0f17")
ax1, ax2, ax3, ax4 = axes.flatten()

for ax in (ax1, ax2, ax3, ax4):
    ax.set_facecolor("#131824")
    ax.tick_params(colors="#d8dee9", labelsize=9.2)
    ax.xaxis.label.set_color("#e5e9f0")
    ax.yaxis.label.set_color("#e5e9f0")
    ax.title.set_color("#ffffff")
    for spine in ax.spines.values():
        spine.set_color("#3b4252")
    ax.grid(True, linestyle="--", alpha=0.25, color="#81a1c1")

shared_guides = [
    (0.0, "#ff6b6b", ":"),
    (2.0, "#06d6a0", "--"),
    (4.5, "#d2a8ff", "--"),
    (5.0, "#ff7b72", "--"),
]

# --- Panel 1 (左上): 有理数グリッド ν_i^th ∈ [0, 5] ---
grid_items = [
    ("Top (t)",      0.0,      "0",    "Anchor",     "#ff6b6b"),
    ("Higgs (H)",    1/20,     "1/20", "X(10)×2",    "#ffd166"),
    ("Z Boson",      1/10,     "1/10", "X(10)",      "#ffd166"),
    ("W Boson",      1/8,      "1/8",  "Leech 24/3", "#ffd166"),
    ("Bottom (b)",   7/12,     "7/12", "X(7)/12",    "#ff9f1c"),
    ("Tau (τ)",      5/7,      "5/7",  "Bulk 5/X(7)","#ff9f1c"),
    ("Charm (c)",    3/4,      "3/4",  "3D/4D",      "#4cc9f0"),
    ("Muon/Str",     7/6,      "7/6",  "X(7)/6",     "#4cc9f0"),
    ("Down (d)",     5/3,      "5/3",  "5D/3D",      "#06d6a0"),
    ("Up (u)",       7/4,      "7/4",  "X(7)/4D",    "#06d6a0"),
    ("Electron (e)", 2.0,      "2",    "2w (w=1)",   "#06d6a0"),
    ("Neutrino ν₃",  4.5,      "9/2",  "Seesaw w=1/2","#d2a8ff"),
    ("Neutrino ν₂",  19/4,     "19/4", "5 - 1/4",    "#d2a8ff"),
    ("Neutrino ν₁",  5.0,      "5",    "κ_max < 5",  "#d2a8ff"),
]

ax1.axvspan(0.0, 2.0, color="#06d6a0", alpha=0.12, label=r"Charged Sector $w=1$: $\nu \in [0, 2]$ (Double Chiral Wall)")
ax1.axvspan(2.0, 4.5, color="#ff6b6b", alpha=0.10, label=r"Forbidden Seesaw Jump Gap $(2, 9/2)$ ($\times \Lambda_{\mathrm{tun}} \approx 2.135$)")
ax1.axvspan(4.5, 5.0, color="#d2a8ff", alpha=0.14, label=r"Majorana Neutrino Sector $w=1/2$: $\nu \in [9/2, 5]$")
for gx, gcol, gls in shared_guides:
    ax1.axvline(gx, color=gcol, linestyle=gls, lw=1.5, alpha=0.75)

y_idx = np.linspace(1.0, 14.0, len(grid_items))[::-1]
for yv, (pname, nu_v, fstr, grp, col) in zip(y_idx, grid_items):
    ax1.scatter([nu_v], [yv], color=col, s=80, zorder=6, edgecolor="#ffffff", linewidth=0.9)
    ax1.hlines(yv, 0.0, nu_v, color=col, alpha=0.35, lw=1.2)
    offset_x = 0.08 if nu_v < 4.4 else -0.10
    ha_align = "left" if nu_v < 4.4 else "right"
    ax1.text(nu_v + offset_x, yv, f"{pname}: {fstr} [{grp}]", va="center", ha=ha_align, color=col, fontsize=7.8, fontweight="bold")

ax1.text(
    2.25, 12.6,
    f"3-Fold Phase Lock:\nS₀ / Λ_tun = {RATIO_S0_LTUN:.4f} ≈ 3\n(S₀ ≈ 6π(1-C₂) ≈ 2π)",
    color="#e5e9f0", fontsize=8.3, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#ffd166", alpha=0.92)
)

ax1.set_title("1. Standard Model Rational Grid ν_i^th ∈ [0, 5] (Aligned X-Axis)", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Rational / Half-Integer Quantization Index $\nu_i^{\mathrm{th}}$", fontsize=9.8)
ax1.set_yticks([])
ax1.set_xlim(-0.25, 5.45)
ax1.set_ylim(0.3, 15.0)
ax1.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.5)

# --- Panel 3 (左下): 重いコア x=11 (ν=0) から軽いコア x=1 (ν=5.15) への正順射影 ---
idx_w = np.arange(len(windmills_desc))
ax3.axvspan(0.0, 2.0, color="#06d6a0", alpha=0.10)
ax3.axvspan(2.0, 4.5, color="#ff6b6b", alpha=0.08)
ax3.axvspan(4.5, 5.0, color="#d2a8ff", alpha=0.12)
for gx, gcol, gls in shared_guides:
    ax3.axvline(gx, color=gcol, linestyle=gls, lw=1.5, alpha=0.75)

ax3.plot(
    nu_windmill_vals, idx_w, "-o", color="#ffa657", markersize=6.2, lw=1.8, zorder=6,
    label=r"4D-Projected Windmill Index $\nu_{\mathrm{windmill}}(x) = \gamma_{\mathrm{proj}}(\ln\mu_{3d,\max} - \ln\mu_{3d}(x))$"
)

# 6つのプラトーごとの直接対応ラベル (重なりゼロ・段差配置)
plateau_annotations = [
    (0.000,  1.0,  "x=11 (3 states): ν = 0.00\n→ Top / EW Bosons (0 .. 0.13)",     (0.35,  0.2),  "#ff6b6b"),
    (0.766,  4.5,  "x=9 (4 states): ν = 0.77\n→ b (0.58), τ (0.71), c (0.75)",    (1.15,  4.0),  "#ff9f1c"),
    (1.376,  8.5,  "x=7 (4 states): ν = 1.38\n→ μ/s (1.17) .. d (1.67)",          (1.75,  8.5),  "#4cc9f0"),
    (2.081, 13.5,  "x=5 (6 states): ν = 2.08 ≈ 2\n→ Charged Floor: Electron (e)",  (2.40, 13.5),  "#06d6a0"),
    (3.077, 19.5,  "x=3 (6 states): ν = 3.08\n→ Seesaw Jump Barrier (w: 1→1/2)",  (0.35, 20.0),  "#ffd166"),
    (5.150, 24.5,  "x=1 (4 states): ν = 5.15 ≈ 5\n→ Lightest Neutrino ν₁ (5.11)",  (1.55, 24.5),  "#d2a8ff"),
]
for px, py, ptxt, pxy_text, pcol in plateau_annotations:
    ax3.scatter([px], [py], color=pcol, s=85, zorder=7, edgecolor="#ffffff", linewidth=1.0)
    ax3.annotate(
        ptxt, xy=(px, py), xytext=pxy_text,
        arrowprops=dict(arrowstyle="->", color=pcol, lw=1.1),
        color=pcol, fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#0b0f17", edgecolor=pcol, alpha=0.90)
    )

ax3.set_title("3. Direct Vertical Alignment: Zagier Windmill (x=11 → x=1) Projected onto [0, 5]", fontsize=10.8, fontweight="bold", pad=10)
ax3.set_xlabel(r"4D-Projected Windmill Index $\nu_{\mathrm{windmill}}(x) = (4 / \mathcal{S}_0)\,(\ln\mu_{3d,\max} - \ln\mu_{3d}(x))$", fontsize=9.6)
ax3.set_ylabel("Sorted Windmill Index (Heavy x=11 → Light x=1, 27 states)", fontsize=9.6)
ax3.set_xlim(-0.25, 5.45)
ax3.set_ylim(-1.2, 28.0)
ax3.legend(loc="lower right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.5)

# --- Panel 2 (右上): w=1 から w=1/2 への不連続ジャンプと κ_max < 5 天井 ---
nu_cont = np.linspace(0.0, 5.2, 300)
action_line = nu_cont * S0_QUANTUM
ax2.plot(nu_cont, action_line, "--", color="#ffffff", lw=1.8, alpha=0.85, label=r"Total Action $\Delta S_{\mathrm{eff}} = \nu \cdot \mathcal{S}_0$")

emp_particles = [
    ("t", 0.0, 172.76e9, "#ff6b6b"),
    ("H", 1/20, 125.25e9, "#ffd166"),
    ("Z", 1/10, 91.188e9, "#ffd166"),
    ("W", 1/8, 80.379e9, "#ffd166"),
    ("b", 7/12, 4.18e9, "#ff9f1c"),
    ("τ", 5/7, 1.777e9, "#ff9f1c"),
    ("c", 3/4, 1.27e9, "#4cc9f0"),
    ("μ", 7/6, 105.658e6, "#4cc9f0"),
    ("d", 5/3, 4.67e6, "#06d6a0"),
    ("u", 7/4, 2.16e6, "#06d6a0"),
    ("e", 2.0, 0.511e6, "#06d6a0"),
    ("ν₃", 4.5, 0.050, "#d2a8ff"),
    ("ν₂", 19/4, 0.0086, "#d2a8ff"),
    ("ν₁", 5.0, 0.0010, "#d2a8ff"),
]
for sym, n_th, m_ev, col in emp_particles:
    act_emp = math.log(M_0 / m_ev)
    ax2.scatter([n_th], [act_emp], color=col, s=75, zorder=7, edgecolor="#ffffff", linewidth=0.9)

ax2.annotate(
    f"Topological Winding Jump\nw=1 (Dirac) → w=1/2 (Majorana)\n× Λ_tun ≈ 2.135  (2 → 9/2)",
    xy=(4.5, 4.5 * S0_QUANTUM), xytext=(2.05, 25.5),
    arrowprops=dict(arrowstyle="->", color="#d2a8ff", lw=1.6, ls="--"),
    color="#d2a8ff", fontsize=8.2, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.32", facecolor="#0b0f17", edgecolor="#d2a8ff", alpha=0.92)
)
ax2.axhline(FIVE_S0_SPAN, color="#ff7b72", linestyle=":", lw=1.5, label=rf"Holographic Floor $5\mathcal{{S}}_0 = {FIVE_S0_SPAN:.2f}$ ($\kappa_{{\max}} < 5$)")
ax2.set_title("2. Action Scaling & Seesaw Topological Jump (w=1 → w=1/2)", fontsize=10.8, fontweight="bold", pad=10)
ax2.set_xlabel(r"Theoretical Rational / Half-Integer Grid Index $\nu_i^{\mathrm{th}}$", fontsize=9.8)
ax2.set_ylabel(r"Logarithmic Mass Action $\ln(m_0 / m_i)$ [nats]", fontsize=9.8)
ax2.set_xlim(-0.2, 5.3)
ax2.set_ylim(-1.5, 36.0)
ax2.legend(loc="upper left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=8.0)

# --- Panel 4 (右下): 4次元時空射影 (4 × Δln μ_3d) と 5·S_0・実測全スパンの一致 ---
labels_bar = [
    "4D Windmill Span\n4 × Δln(μ_3d)\n(D_4D = 11 - 7 = 4)",
    "Empirical SM Span\nln(m₀ / m_ν₁)\n(174.1 GeV → 1 meV)",
    "5-Quantum Grid\n5 · S₀\n(ν_max = 5 Floor)",
    "d→0 Stiffness Bound\nκ_max · S₀\n(κ_max = 4.9923 < 5)",
]
vals_bar = [PROJ_4D_SPAN, EMP_TOTAL_SPAN, FIVE_S0_SPAN, KMAX_S0_SPAN]
cols_bar = ["#4cc9f0", "#d2a8ff", "#06d6a0", "#ff7b72"]

bars = ax4.bar(labels_bar, vals_bar, width=0.52, color=cols_bar, alpha=0.85, edgecolor="#ffffff", linewidth=1.1)
for b, val in zip(bars, vals_bar):
    ax4.text(b.get_x() + b.get_width() / 2.0, val + 0.6, f"{val:.3f}", ha="center", va="bottom", color="#ffffff", fontsize=9.2, fontweight="bold")

ax4.axhline(EMP_TOTAL_SPAN, color="#d2a8ff", linestyle=":", lw=1.4, alpha=0.8)
ax4.set_title("4. 4D Spacetime Projection Closure: 4 × Δln(μ_3d) ≈ 5·S₀ ≈ ln(m₀/m_ν₁)", fontsize=10.8, fontweight="bold", pad=10)
ax4.set_ylabel("Total Logarithmic Action Span [nats]", fontsize=9.8)
ax4.set_ylim(0, 38.5)

plt.tight_layout(pad=2.0)
plt.savefig("rational_grid_windmill_synthesis.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved successfully: rational_grid_windmill_synthesis.png")
