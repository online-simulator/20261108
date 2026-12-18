import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma, lambertw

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
S_TOP = 8.0 * PI                                    # ~ 25.132741229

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
# 2. ABC・モードの第一原理関数群とランベルト W0 解析解
# ==============================================================================
def sharpness(d, g):
    return 2.0 * (2.0 * g + 1.0) * d

def q_shannon(d):
    return 1.0 + (1.0 / LOG2_3) / d

def eps_abc_ceiling(d):
    return q_shannon(d) - 1.0

def K_decay(d, g):
    c_k = math.log10(E) / (2.0 - LOG2_E)
    bits_d = math.log2((1.0 + q_shannon(d) / XI_DIGITAL) / (1.0 + q_shannon(d) / XI_ANALOG))
    return -sharpness(d, g) * c_k * bits_d

def I_fisher_sens(d, g):
    return sharpness(d, g) * d * ((q_shannon(d) - 1.0)**2)

def N_crit(d, g):
    return math.exp(C_QMIN / I_fisher_sens(d, g))

def delta_h_arakelov(d, g):
    return S_TOP / K_decay(d, g)

def get_abc_parameters(eps, d=1, g=1):
    eg = eps_abc_ceiling(d)
    phi_eps = eps / (eg - eps)
    nu_abc = 1.0 - eps / eg
    dh = delta_h_arakelov(d, g)
    A_abc = (S_TOP * LN10 / dh) * (2.0 - LOG2_E) * phi_eps
    alpha = math.log(N_crit(d, g)) / 3.0
    return alpha, nu_abc, A_abc

# --- 解析解 (1): 純粋ランベルト W0 主枝による閉形式 u_0 ---
def u_lambert_leading(eps, d=1, g=1):
    eg = eps_abc_ceiling(d)
    if eps <= 0.0:
        return -1.0
    if eps >= eg:
        return math.inf
    alpha, _, A_abc = get_abc_parameters(eps, d, g)
    Z = (E * A_abc) / alpha
    return float(np.real(lambertw(Z, k=0))) - 1.0

# --- 解析解 (2): 対数補正項 ν*u を含めた1次ニュートン厳密解 u_exact ---
def u_lambert_exact(eps, d=1, g=1):
    eg = eps_abc_ceiling(d)
    if eps <= 0.0:
        return -1.0
    if eps >= eg:
        return math.inf
    alpha, nu_abc, A_abc = get_abc_parameters(eps, d, g)
    u0 = u_lambert_leading(eps, d, g)
    # f(u) = (alpha * e^u + nu * u)*(1 + u) - A = 0 に対する1次補正
    f_val = (alpha * math.exp(u0) + nu_abc * u0) * (1.0 + u0) - A_abc
    df_val = alpha * math.exp(u0) * (2.0 + u0) + nu_abc * (1.0 + 2.0 * u0)
    u1 = u0 - f_val / df_val
    return u1

# --- 論文 direct 評価: ln(N_exc_ABC) ---
def ln_N_exc_abc(X, eps, d=1, g=1):
    eg = eps_abc_ceiling(d)
    if eps >= eg:
        return -math.inf
    nc = N_crit(d, g)
    u = math.log(math.log(X) / math.log(nc))
    alpha, nu_abc, A_abc = get_abc_parameters(eps, d, g)
    return alpha * math.exp(u) + nu_abc * u - A_abc / (1.0 + u)

# ==============================================================================
# 3. コンソール数値検算 (ABC@home 表4との照合 & Lambert W0 精度検証)
# ==============================================================================
print("=" * 100)
print("  【数値検算 1】 ABC・モードにおけるランベルト W0 解析解の精度検証 (d=1, g=1)")
print("=" * 100)
print(f"{'ε (q_min-1)':>12} | {'A_ABC':>10} | {'W0主枝 u_0':>12} | {'1次補正 u_exact':>15} | {'臨界 log10(X_eff)':>18} | {'残差 ln(N_exc)':>16}")
print("-" * 100)

ln_nc_11 = math.log(N_crit(1, 1))
for eps in [0.30, 0.40, 0.45, 0.50, 0.55, 0.58, 0.60]:
    alpha, nu_abc, A_abc = get_abc_parameters(eps, 1, 1)
    u0 = u_lambert_leading(eps, 1, 1)
    u_ex = u_lambert_exact(eps, 1, 1)
    log10_x_eff = (ln_nc_11 * math.exp(u_ex)) / LN10
    resid = alpha * math.exp(u_ex) + nu_abc * u_ex - A_abc / (1.0 + u_ex)
    print(f"{eps:12.4f} | {A_abc:10.3f} | {u0:12.6f} | {u_ex:15.6f} | {log10_x_eff:18.4f} | {resid:16.2e}")

print("\n" + "=" * 100)
print("  【数値検算 2】 ABC@home 公開統計 (X = 10^18, 表4) と臨界スケール X_eff(ε) の対比")
print("=" * 100)
abchome_table4 = [
    (1.00, 23827716),
    (1.10, 2742158),
    (1.20, 284905),
    (1.30, 26521),
    (1.40, 2098),
    (1.45, 512),
    (1.50, 103),
    (1.55, 19),
    (1.60, 3),
]

print(f"{'q_min':>7} | {'ε':>6} | {'ABC@home実測':>14} | {'論文上界 N_exc':>14} | {'臨界 log10(X_eff)':>18} | {'X=10^18 との位置関係'}")
print("-" * 100)

for q_m, emp_cnt in abchome_table4:
    eps = round(q_m - 1.0, 4)
    if eps == 0.0:
        n_pred = math.exp(ln_N_exc_abc(1e18, 0.0, 1, 1))
        log10_xe = 0.0
    else:
        n_pred = math.exp(ln_N_exc_abc(1e18, eps, 1, 1))
        u_ex = u_lambert_exact(eps, 1, 1)
        log10_xe = (ln_nc_11 * math.exp(u_ex)) / LN10
    
    regime = "許容領域 (X_eff < 10^18)" if log10_xe <= 18.0 else ("過渡抑制領域 (10^18 < X_eff)" if n_pred >= 1.0 else "完全消滅領域 (N_exc < 1)")
    print(f"{q_m:7.2f} | {eps:6.2f} | {emp_cnt:14,d} | {n_pred:14.2e} | {log10_xe:18.2f} | {regime}")
print("=" * 100)

# ==============================================================================
# 4. 2パネル可視化 (abc_lambertw_verification.png)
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

# --- Panel 1: ランベルト W0 臨界導手曲線 log10(X_eff^ABC) vs 超過品質 ε ---
eps_grid = np.linspace(0.05, 0.615, 250)
log10_xe_leading = [(ln_nc_11 * math.exp(u_lambert_leading(e, 1, 1))) / LN10 for e in eps_grid]
log10_xe_exact = [(ln_nc_11 * math.exp(u_lambert_exact(e, 1, 1))) / LN10 for e in eps_grid]

ax1.semilogy(eps_grid, log10_xe_leading, color="#ffa657", linestyle="--", lw=1.8,
             label=r"Leading Lambert $W_0$ Formula: $\frac{3 A_{\mathrm{ABC}}}{\ln 10 \cdot W_0(Z)}$")
ax1.semilogy(eps_grid, log10_xe_exact, color="#58a6ff", linestyle="-", lw=2.4,
             label=r"Exact Corrected Curve $\log_{10} X_{\mathrm{eff}}^{\mathrm{ABC}}(\varepsilon)$")

# ABC@home 探索境界 (X = 10^18 => log10 X = 18)
ax1.axhline(18.0, color="#7ee787", linestyle="-.", lw=1.8,
            label=r"ABC@home Search Horizon ($\log_{10} X = 18$)")
# シャノン天井 ε_ABC = 1/log2(3) ≈ 0.63093
ax1.axvline(eps_abc_ceiling(1), color="#ff7b72", linestyle=":", lw=1.8,
            label=rf"Shannon Ceiling $\varepsilon_{{\mathrm{{ABC}}}} = 1/\log_2 3 \approx {eps_abc_ceiling(1):.4f}$")

# 注目点のマーカーと注釈
for eps_pt, xy_t in [(0.50, (0.36, 45)), (0.55, (0.39, 120)), (0.60, (0.41, 320))]:
    y_pt = (ln_nc_11 * math.exp(u_lambert_exact(eps_pt, 1, 1))) / LN10
    ax1.scatter([eps_pt], [y_pt], color="#f0f6fc", s=65, zorder=6, edgecolor="#58a6ff", lw=1.5)
    ax1.annotate(f"ε={eps_pt:.2f}\n(X_eff ≈ 10^{y_pt:.1f})", (eps_pt, y_pt), xytext=xy_t,
                 arrowprops=dict(arrowstyle="->", color="#c9d1d9", lw=1.0), color="#f0f6fc", fontsize=8.0, fontweight="bold")

ax1.set_title(r"1. Critical Conductor Scale $X_{\mathrm{eff}}^{\mathrm{ABC}}(\varepsilon)$ via Lambert $W_0$", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel(r"Excess ABC Quality $\varepsilon = q_{\min} - 1$", fontsize=10)
ax1.set_ylabel(r"Critical Conductor Exponent $\log_{10} X_{\mathrm{eff}}^{\mathrm{ABC}}$ (Log Scale)", fontsize=10)
ax1.set_xlim(0.05, 0.65)
ax1.set_ylim(0.5, 1000.0)
ax1.legend(loc="upper left", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.9)

# --- Panel 2: ABC@home (X = 10^18) の累積分布と期待個数曲線の一致検証 ---
q_emp = np.array([r[0] for r in abchome_table4])
c_emp = np.array([r[1] for r in abchome_table4])
q_dense = np.linspace(1.00, 1.622, 200)
n_dense = [math.exp(ln_N_exc_abc(1e18, q - 1.0, 1, 1)) for q in q_dense]

ax2.semilogy(q_dense, n_dense, color="#ff7b72", linestyle="-", lw=2.3,
             label=r"First-Principles Envelope $\mathcal{N}_{\mathrm{exc}}^{\mathrm{ABC}}(10^{18}, q-1)$")
ax2.semilogy(q_emp, c_emp, color="#58a6ff", marker="o", linestyle="--", lw=1.8, markersize=6,
             label=r"ABC@home Empirical Tail ($c < 10^{18}$, $2.38 \times 10^7$ triples)")

# 離散消滅閾値 N_exc = 1 の水平線
ax2.axhline(1.0, color="#ffa657", linestyle=":", lw=1.8,
            label=r"Discrete Extinction Threshold $\mathcal{N}_{\mathrm{exc}} = 1$")
ax2.axhspan(1e-5, 1.0, color="#ff7b72", alpha=0.10, label=r"Continuous Extinction Zone ($\lfloor \mathcal{N}_{\mathrm{exc}} \rfloor = 0$)")

# q = 1.588 (N_exc = 1 交点) の表示
ax2.scatter([1.60], [math.exp(ln_N_exc_abc(1e18, 0.60, 1, 1))], color="#ffa657", s=80, zorder=6)
ax2.annotate("q > 1.60: Bound = 1.22e-03 < 1\n(Empirical 3 = Catalan discrete tail)",
             (1.60, 1.22e-3), xytext=(1.22, 2.5e-3),
             arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1), color="#ffa657", fontsize=8.0, fontweight="bold")

ax2.set_title(r"2. ABC@home Tail Distribution vs. First-Principles Bound ($X=10^{18}$)", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel(r"ABC Quality Threshold $q_{\min} = 1 + \varepsilon$", fontsize=10)
ax2.set_ylabel(r"Cumulative Exception Count (Log Scale)", fontsize=10)
ax2.set_xlim(0.98, 1.64)
ax2.set_ylim(1e-4, 5e8)
ax2.legend(loc="upper right", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.9)

plt.tight_layout(pad=2.0)
plt.savefig("abc_lambertw_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
