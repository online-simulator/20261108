import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 純粋第一原理定数とアデール情報剛性定数 κ_adelic の厳密計算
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

# 電弱基準スケール m_0 = v_EW / sqrt(2) [eV] (particle.md 準拠)
V_EW = 246.22e9
M_0 = V_EW / math.sqrt(2.0)                         # ~ 174.1038 GeV

# ==============================================================================
# 2. 全14有質量基本粒子データ (名称, 記号, 実測質量[eV], 理論有理数グリッド ν_th, 分数表記, セクター色)
#    (※無質量3粒子: γ, g, G は w=0, G_i=0 により m=0 ロック)
# ==============================================================================
particles = [
    ("Top (t)",       172.76e9,    0.0,       "0",     "#ff6b6b", "Electroweak / 3rd Gen"),
    ("Higgs (H)",     125.25e9,    1.0/20.0,  "1/20",  "#ffd166", "Boson Sector"),
    ("Z Boson",        91.1876e9,  1.0/10.0,  "1/10",  "#ffd166", "Boson Sector"),
    ("W Boson",        80.379e9,   1.0/8.0,   "1/8",   "#ffd166", "Boson Sector"),
    ("Bottom (b)",      4.18e9,    7.0/12.0,  "7/12",  "#ff9f1c", "3rd Gen Fermions"),
    ("Tau (τ)",         1.77686e9, 5.0/7.0,   "5/7",   "#ff9f1c", "3rd Gen Fermions"),
    ("Charm (c)",       1.27e9,    3.0/4.0,   "3/4",   "#4cc9f0", "2nd Gen Fermions"),
    ("Muon (μ)",      105.658e6,   7.0/6.0,   "7/6",   "#4cc9f0", "2nd Gen Fermions"),
    ("Strange (s)",    93.4e6,     7.0/6.0,   "7/6",   "#4cc9f0", "2nd Gen Fermions"),
    ("Down (d)",        4.67e6,    5.0/3.0,   "5/3",   "#06d6a0", "1st Gen Fermions"),
    ("Up (u)",          2.16e6,    7.0/4.0,   "7/4",   "#06d6a0", "1st Gen Fermions"),
    ("Electron (e)",    0.51100e6, 2.0,       "2",     "#06d6a0", "1st Gen Fermions"),
    ("Neutrino ν₃",     0.050,     4.5,       "9/2",   "#d2a8ff", "Seesaw Neutrinos"),
    ("Neutrino ν₂",     0.0086,    19.0/4.0,  "19/4",  "#d2a8ff", "Seesaw Neutrinos"),
    ("Neutrino ν₁",     0.0010,    5.0,       "5",     "#d2a8ff", "Seesaw Neutrinos"),
]

print("=" * 96)
print("  【アデール情報剛性定数 κ_adelic と全17素粒子質量スペクトル有理数グリッド検証】")
print("=" * 96)
print(f"・アデール情報剛性定数 κ_adelic = {KAPPA_ADELIC:.8f} (アナログ次元比 10/4 = 2.50000000)")
print(f"・デジタル量子化剛性差 Δκ       = {DELTA_KAPPA:.8f} | 基本トンネル作用量子 S_0 = {S0_QUANTUM:.6f}")
print(f"・無質量セクター (γ, g, G)      : 巻き付き数 w = 0 (G_i = 0) により厳密 m = 0 ロック")
print("-" * 96)
print(f"{'粒子名':<15} | {'実測質量':>13} | {'実測指数 ν_emp':>14} | {'理論グリッド ν_th':>17} | {'理論予測質量':>14}")
print("-" * 96)

def format_mass(m_ev: float) -> str:
    if m_ev >= 1e9:
        return f"{m_ev/1e9:7.3f} GeV"
    elif m_ev >= 1e6:
        return f"{m_ev/1e6:7.3f} MeV"
    elif m_ev >= 1e3:
        return f"{m_ev/1e3:7.2f} keV"
    else:
        return f"{m_ev*1e3:7.2f} meV"

for name, m_obs, nu_th, frac_str, _, _ in particles:
    nu_emp = math.log(M_0 / m_obs) / S0_QUANTUM
    m_pred = M_0 * math.exp(-nu_th * S0_QUANTUM)
    print(f"{name:<15} | {format_mass(m_obs):>13} | {nu_emp:14.4f} | {frac_str:>8} ({nu_th:6.4f}) | {format_mass(m_pred):>14}")
print("=" * 96)

# ==============================================================================
# 3. 2パネル統合可視化 (adelic_stiffness_mass_spectrum.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.0, 6.6), dpi=150)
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

# --- 左パネル: 対数質量スペクトル vs 理論有理数グリッド ν_th ---
nu_line = np.linspace(-0.15, 5.25, 300)
m_curve_gev = (M_0 * np.exp(-nu_line * S0_QUANTUM)) / 1e9

ax1.plot(
    nu_line,
    m_curve_gev,
    "--",
    color="#ffffff",
    lw=2.0,
    alpha=0.80,
    label=rf"Master Law $m(\nu) = m_0 \exp(-\nu \cdot \ln 2 / \Delta\kappa)$ ($\mathcal{{S}}_0 = {S0_QUANTUM:.3f}$)",
)

# 垂直グリッド境界（ν = 0, 1, 2, 4.5, 5）
for v_grid, g_lbl, g_col in [
    (0.0, "ν = 0 (EW Anchor)", "#ff6b6b"),
    (2.0, "ν = 2 (Charged Floor: e)", "#06d6a0"),
    (4.5, "ν = 9/2 (Seesaw Jump: ν₃)", "#d2a8ff"),
    (5.0, "ν = 5 (Bulk 5D Limit: ν₁)", "#d2a8ff"),
]:
    ax1.axvline(v_grid, color=g_col, linestyle=":", lw=1.3, alpha=0.65)

plotted_sectors = set()
label_offsets = {
    "Top (t)":      (0.18,  1.35),
    "Higgs (H)":    (0.38,  1.05),
    "Z Boson":      (0.55,  0.75),
    "W Boson":      (0.70,  0.50),
    "Bottom (b)":   (-0.58, 1.30),
    "Tau (τ)":      (0.15,  1.15),
    "Charm (c)":    (0.18,  0.70),
    "Muon (μ)":     (-0.62, 1.35),
    "Strange (s)":  (0.16,  0.65),
    "Down (d)":     (-0.60, 1.30),
    "Up (u)":       (0.15,  1.15),
    "Electron (e)": (0.16,  0.75),
    "Neutrino ν₃":  (-0.85, 1.45),
    "Neutrino ν₂":  (-0.85, 0.95),
    "Neutrino ν₁":  (-0.82, 0.55),
}

for name, m_obs, nu_th, frac_str, col, sec in particles:
    m_gev = m_obs / 1e9
    lbl = sec if sec not in plotted_sectors else None
    plotted_sectors.add(sec)
    ax1.scatter([nu_th], [m_gev], color=col, s=75, zorder=6, edgecolor="#ffffff", linewidth=1.0, label=lbl)

    dx, y_mul = label_offsets.get(name, (0.12, 1.0))
    ax1.annotate(
        f"{name} [{frac_str}]",
        xy=(nu_th, m_gev),
        xytext=(nu_th + dx, m_gev * y_mul),
        color=col,
        fontsize=8.0,
        fontweight="bold",
        arrowprops=dict(arrowstyle="-", color=col, alpha=0.5, lw=0.8),
    )

ax1.set_yscale("log")
ax1.set_title("1. Standard Model 14 Massive Particles on Adelic Stiffness Grid", fontsize=11.0, fontweight="bold", pad=10)
ax1.set_xlabel(r"Theoretical Rational / Half-Integer Grid Index $\nu_i^{\mathrm{th}}$ ($\Delta\kappa = \kappa_{\mathrm{adelic}} - 10/4$)", fontsize=9.8)
ax1.set_ylabel("Particle Mass $m_i$ [GeV] (14 Orders of Magnitude)", fontsize=10)
ax1.set_xlim(-0.25, 5.35)
ax1.set_ylim(2e-13, 1e3)
ax1.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

# --- 右パネル: 実測階層指数 ν_emp vs 理論グリッド ν_th の水平比較 ---
y_pos = np.arange(len(particles))[::-1]
nu_emps = [math.log(M_0 / p[1]) / S0_QUANTUM for p in particles]
nu_ths = [p[2] for p in particles]
names = [f"{p[0]}  ({p[3]})" for p in particles]
cols = [p[4] for p in particles]

ax2.barh(y_pos, nu_emps, height=0.58, color=cols, alpha=0.80, edgecolor="#ffffff", linewidth=0.6, label=r"Empirical Index $\nu_i = \ln(m_0 / m_i) / \mathcal{S}_0$")
ax2.scatter(nu_ths, y_pos, color="#ffffff", marker="D", s=45, zorder=7, edgecolor="#0b0f17", linewidth=0.9, label=r"Theoretical Grid $\nu_i^{\mathrm{th}}$")

for y, n_emp, n_th, col in zip(y_pos, nu_emps, nu_ths, cols):
    ax2.text(max(n_emp, n_th) + 0.08, y, f"{n_emp:.3f}", va="center", ha="left", color=col, fontsize=8.0, fontweight="bold")

for v_line in [1.0, 2.0, 4.5, 5.0]:
    ax2.axvline(v_line, color="#81a1c1", linestyle=":", lw=1.1, alpha=0.55)

ax2.annotate(
    "Charged Fermion Wall: ν_e = 1.985 ≈ 2\nSeesaw Jump: ν_3 = 4.500 = 9/2\nBulk 5D Floor: ν_1 = 5.109 ≈ 5",
    xy=(2.0, 3.0),
    xytext=(2.55, 5.2),
    arrowprops=dict(arrowstyle="->", color="#06d6a0", lw=1.3),
    color="#e5e9f0",
    fontsize=8.2,
    fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#0b0f17", edgecolor="#06d6a0", alpha=0.92),
)

ax2.set_yticks(y_pos)
ax2.set_yticklabels(names, fontsize=8.5, fontweight="bold")
ax2.set_title("2. Quantization Index Alignment: Empirical vs. Theoretical Grid", fontsize=11.0, fontweight="bold", pad=10)
ax2.set_xlabel(r"Dimensionless Tunneling Action Index $\nu_i = \ln(m_0 / m_i) / (\ln 2 / \Delta\kappa)$", fontsize=9.8)
ax2.set_xlim(0.0, 5.75)
ax2.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=8.0)

plt.tight_layout(pad=2.0)
plt.savefig("adelic_stiffness_mass_spectrum.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
