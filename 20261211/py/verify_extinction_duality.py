import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma

# ==============================================================================
# 1. 純粋第一原理定数の厳密定義 (Beal_Pillai.md 準拠)
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LN3 = math.log(3.0)
LN10 = math.log(10.0)

LOG2_E = 1.0 / LN2                                  # ~ 1.4426950408889634
LOG2_3 = LN3 / LN2                                  # ~ 1.584962500721156
C0_DIGITAL = 1.0 / math.sqrt(2.0)                   # ~ 0.7071067811865475
EULER_GAMMA = 0.5772156649015329                    # Euler-Mascheroni constant

# クライン四次曲線 X(7) 不変量
V_KLEIN = math.log(168.0 + 2.0 * PI)                # ~ 5.160681478
S_TOP = 8.0 * PI                                    # ~ 25.132741229
H_MOD_573 = math.log(573.0)                         # ~ 6.350885717

def xi_adelic(s):
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

XI_DIGITAL = xi_adelic(LOG2_E)                      # ~ 1.5889990565733654
XI_ANALOG = xi_adelic(2.0)                          # ~ 0.5235987755982988

def dedekind_eta_abs_sq(im_tau, n_terms=50):
    q_abs = math.exp(-2.0 * PI * im_tau)
    prod = 1.0
    for n in range(1, n_terms + 1):
        prod *= (1.0 - q_abs**n)**2
    return (q_abs**(1.0 / 12.0)) * prod

IM_TAU_OMEGA = math.sqrt(3.0) / 2.0
C_QMIN = IM_TAU_OMEGA + abs(math.log(math.sqrt(IM_TAU_OMEGA) * dedekind_eta_abs_sq(IM_TAU_OMEGA))) / (8.0 * PI**2)

# ==============================================================================
# 2. 基本関数と導出した解析公式（閉形式）の定義
# ==============================================================================
def sharpness(d, g):
    return 2.0 * (2.0 * g + 1.0) * d

def q_shannon(d):
    return 1.0 + (1.0 / LOG2_3) / d

def K_decay(d, g):
    c_k = math.log10(E) / (2.0 - LOG2_E)
    bits_d = math.log2((1.0 + q_shannon(d) / XI_DIGITAL) / (1.0 + q_shannon(d) / XI_ANALOG))
    return -sharpness(d, g) * c_k * bits_d

def I_fisher_sens(d, g):
    return sharpness(d, g) * d * ((q_shannon(d) - 1.0)**2)

def N_crit(d, g):
    return math.exp(C_QMIN / I_fisher_sens(d, g))

def eps_global(d, g):
    return (q_shannon(d) - 1.0) - C0_DIGITAL / sharpness(d, g)

def delta_h_arakelov(d, g):
    return S_TOP / K_decay(d, g)

def g_crit_analytic(d, ln_h_mod=H_MOD_573):
    K_d0 = K_decay(d, 0)
    target_gap = ln_h_mod - V_KLEIN
    return 0.5 * ((S_TOP / (K_d0 * target_gap)) - 1.0)

def u_eff_analytic(eps, d=1, g=1):
    eg = eps_global(d, g)
    if eps >= eg:
        return 0.0
    phi_eps = eps / (eg - eps)
    nu = (2.0 * g + 1.0) * d * (1.0 - eps / eg)
    dh = delta_h_arakelov(d, g)
    A = (S_TOP * LN10 / dh) * (2.0 - LOG2_E) * phi_eps
    return 0.5 * (-1.0 + math.sqrt(1.0 + 4.0 * A / nu))

def log10_X_eff(eps, d=1, g=1):
    u = u_eff_analytic(eps, d, g)
    ln_nc = math.log(N_crit(d, g))
    return (ln_nc * math.exp(u)) / LN10

# ==============================================================================
# 3. 検算結果の2パネル可視化（厳密値・注釈最適化版）
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.8, 5.4), dpi=150)
fig.patch.set_facecolor("#0d1117")
for ax in (ax1, ax2):
    ax.set_facecolor("#161b22")
    ax.tick_params(colors="#c9d1d9", labelsize=9)
    ax.xaxis.label.set_color("#c9d1d9")
    ax.yaxis.label.set_color("#c9d1d9")
    ax.title.set_color("#f0f6fc")
    for spine in ax.spines.values():
        spine.set_color("#30363d")
    ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

# --- Panel 1: 臨界種数 g_crit(d) の解析曲線と整数封印境界 ---
d_grid = np.linspace(1.0, 6.0, 200)
gc_curve = [g_crit_analytic(d) for d in d_grid]

ax1.plot(d_grid, gc_curve, color="#58a6ff", lw=2.4,
         label=r"Analytic Curve $g_{\mathrm{crit}}(d) = \frac{1}{2}\left(\frac{8\pi}{K(d,0)\ln(573/h_{\min})} - 1\right)$")
d_ints = [1, 2, 3, 4, 5, 6]
gc_ints = [g_crit_analytic(d) for d in d_ints]
g_seals = [math.ceil(g) for g in gc_ints]

ax1.scatter(d_ints, gc_ints, color="#ffa657", s=60, zorder=5,
            label=r"Exact Roots $g_{\mathrm{crit}}(d)$ at Integer Degrees")
ax1.step(d_ints, g_seals, where="mid", color="#7ee787", linestyle="--", lw=1.8,
         label=r"Integer Sealing Threshold $g_{\mathrm{seal}} = \lceil g_{\mathrm{crit}}(d) \rceil$")
ax1.fill_between(d_ints, g_seals, 8.0, step="mid", color="#7ee787", alpha=0.10,
                 label=r"Forbidden Regime ($\ln h(d,g) < \ln 573$)")

ax1.annotate(f"d=1: g_crit = {gc_ints[0]:.2f}\n(Sealed at g >= 7)",
             (1, gc_ints[0]), xytext=(1.5, 6.25),
             arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1),
             color="#ffa657", fontsize=8.4, fontweight="bold")
ax1.annotate(f"d=3: g_crit = {gc_ints[2]:.2f}\n(Sealed at g >= 2)",
             (3, gc_ints[2]), xytext=(3.4, 2.85),
             arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1),
             color="#ffa657", fontsize=8.4, fontweight="bold")

ax1.set_title("1. Analytic Critical Genus g_crit(d) vs. Degree d", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Number Field Extension Degree d", fontsize=10)
ax1.set_ylabel("Critical Genus g_crit(d)", fontsize=10)
ax1.set_xlim(0.8, 6.2)
ax1.set_ylim(-0.2, 7.5)
ax1.legend(loc="upper right", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=8.0)

# --- Panel 2: 二重対数二次方程式の解 u_eff(ε) と期待個数曲線 ln(N_exc_raw) ---
dh_11 = delta_h_arakelov(1, 1)
u_grid = np.linspace(0.0, 62.0, 400)
eps_cases = [
    (0.35, "#58a6ff", "-", "ε = 0.35 (σ_E > 1.35)"),
    (0.45, "#ffa657", "--", "ε = 0.45 (σ_E > 1.45)"),
    (0.50, "#7ee787", "-.", "ε = 0.50 (σ_E > 1.50)"),
]

for eps_v, col, ls, lbl in eps_cases:
    eg = eps_global(1, 1)
    phi = eps_v / (eg - eps_v)
    nu = 3.0 * (1.0 - eps_v / eg)
    A = (S_TOP * LN10 / dh_11) * (2.0 - LOG2_E) * phi
    ln_n_curve = nu * u_grid - A / (1.0 + u_grid)
    ax2.plot(u_grid, ln_n_curve, color=col, linestyle=ls, lw=2.2, label=lbl)

    u_r = u_eff_analytic(eps_v, 1, 1)
    ax2.scatter([u_r], [0.0], color=col, s=80, zorder=6, edgecolor="#0d1117", lw=1.0)

ax2.axhline(0.0, color="#ff7b72", linestyle="--", lw=1.8,
            label=r"Extinction Threshold $\ln \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} = 0$ ($\mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}} = 1$)")
ax2.axhspan(-120, 0.0, color="#ff7b72", alpha=0.10,
            label=r"Sub-Threshold Extinction Zone ($u < u_{\mathrm{eff}}(\varepsilon)$)")

# 厳密計算値を用いた動的注釈 (u_eff(0.45) = 10.40, u_eff(0.50) = 54.87)
u_45 = u_eff_analytic(0.45, 1, 1)
log10_x45 = log10_X_eff(0.45, 1, 1)
ax2.annotate(f"u_eff(0.45) = {u_45:.2f}\n(X_eff ≈ 10^{log10_x45:.0f})",
             (u_45, 0.0), xytext=(14.5, -42),
             arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1),
             color="#ffa657", fontsize=8.3, fontweight="bold")

u_50 = u_eff_analytic(0.50, 1, 1)
log10_x50 = log10_X_eff(0.50, 1, 1)
ax2.annotate(f"u_eff(0.50) = {u_50:.2f}\n(X_eff ≈ 10^{log10_x50:.2e})",
             (u_50, 0.0), xytext=(33.0, -78),
             arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.1),
             color="#7ee787", fontsize=8.3, fontweight="bold")

ax2.set_title("2. Double-Log Quadratic Roots u_eff(ε) & Extinction Zone", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel(r"Double-Log Conductor Scale $u = \ln(\ln X / \ln N_{\mathrm{crit}})$", fontsize=10)
ax2.set_ylabel(r"Log Expected Exception Count $\ln \mathcal{N}_{\mathrm{exc}}^{\mathrm{raw}}$ [nats]", fontsize=10)
ax2.set_xlim(0.0, 62.0)
ax2.set_ylim(-115, 75)
ax2.legend(loc="upper left", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.9)

plt.tight_layout(pad=2.0)
plt.savefig("extinction_duality_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
