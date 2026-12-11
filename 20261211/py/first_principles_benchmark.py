import numpy as np
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma

# ==========================================
# 0. 論文用プロットスタイル設定
# ==========================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 11,
    "legend.fontsize": 8.0,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "axes.linewidth": 0.9,
    "lines.linewidth": 1.6,
    "figure.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05
})

# ==========================================
# 1. 純粋第一原理定数
# ==========================================
PI = np.pi
E = np.e
LN2 = np.log(2.0)
LN3 = np.log(3.0)

LOG2_E = 1.0 / LN2                                  # ~ 1.4426950408889634
LOG2_3 = LN3 / LN2                                  # ~ 1.584962500721156
C0_DIGITAL = 1.0 / np.sqrt(2.0)                     # ~ 0.7071067811865475
EULER_GAMMA = 0.5772156649015329                    # Euler-Mascheroni constant

# クライン四次曲線 X(7) の第一原理幾何学不変量
G_KLEIN = 3
SYMMETRY_KLEIN = 84.0 * (G_KLEIN - 1)               # 168
CHI_KLEIN = 2.0 * (1.0 - G_KLEIN)                   # -4
V_ANALOG_KLEIN = np.log(SYMMETRY_KLEIN + 2.0 * PI)  # ln(168 + 2*pi) ~ 5.160681478
S_CURVATURE_KLEIN = 2.0 * PI * np.abs(CHI_KLEIN)    # 8*pi ~ 25.132741229
MODULAR_BOUND_573 = np.log(573.0)                   # ~ 6.350885717

def xi_adelic(s):
    return (PI ** (-s / 2.0)) * gamma(s / 2.0) * zeta(s)

XI_DIGITAL = xi_adelic(LOG2_E)                      # ~ 1.5889990565733654
XI_ANALOG = xi_adelic(2.0)                          # pi / 6 ~ 0.5235987755982988

DS0 = np.log2(1.0 + 1.0 / XI_DIGITAL) - np.log2(1.0 + 1.0 / XI_ANALOG)
ZPE = -DS0 * LN2                                    # ~ 0.5799376928361855
DELTA_ZPE = ZPE - EULER_GAMMA                       # ~ 0.0027220279346526 > 0

def dedekind_eta_abs_sq(im_tau, n_terms=50):
    q_abs = np.exp(-2.0 * PI * im_tau)
    prod = 1.0
    for n in range(1, n_terms + 1):
        prod *= (1.0 - q_abs**n)**2
    return (q_abs**(1.0 / 12.0)) * prod

IM_TAU_OMEGA = np.sqrt(3.0) / 2.0
ETA_SQ_OMEGA = dedekind_eta_abs_sq(IM_TAU_OMEGA)
C_QMIN = IM_TAU_OMEGA + np.abs(np.log(np.sqrt(IM_TAU_OMEGA) * ETA_SQ_OMEGA)) / (8.0 * PI**2)

# ==========================================
# 2. 統一第一原理関数群（符号修正済み）
# ==========================================
def sharpness(d, g):
    return 2.0 * (2.0 * g + 1.0) * d

def q_shannon(d):
    return 1.0 + (1.0 / LOG2_3) / d

def K_decay(d, g):
    """source: 6 準拠：先頭のマイナス符号により正の減衰率 K(1,1) = 4.778185... を返す"""
    c_k = np.log10(E) / (2.0 - LOG2_E)
    bits_d = np.log2((1.0 + q_shannon(d) / XI_DIGITAL) / (1.0 + q_shannon(d) / XI_ANALOG))
    return -sharpness(d, g) * c_k * bits_d

def I_fisher_sens(d, g):
    return sharpness(d, g) * d * ((q_shannon(d) - 1.0)**2)

def N_crit(d, g):
    return np.exp(C_QMIN / I_fisher_sens(d, g))

def eps_global(d, g):
    return (q_shannon(d) - 1.0) - C0_DIGITAL / sharpness(d, g)

def s_of_X(X, d=1, g=1):
    nc = N_crit(d, g)
    ratio = np.maximum(np.log(X) / np.log(nc), 1.0)
    return 2.0 - (2.0 - LOG2_E) / (1.0 + np.log(ratio))

def N_exc_bound(X, eps, d=1, g=1, mode="szpiro"):
    """
    mode="szpiro": 楕円曲線用（デジタル天井 eps_global）
    mode="abc":    ABC三つ組用（シャノン天井 q_shannon(d)-1 及びバルク体積スケーリング）
    """
    eg = eps_global(d, g) if mode == "szpiro" else (q_shannon(d) - 1.0)
    if eps >= eg:
        return 0.0
    nc = N_crit(d, g)
    k_dg = K_decay(d, g)
    
    # バルク体積項
    if mode == "abc":
        # c < X における三つ組の基本探索体積 (X^(1/3) オーダーのチャネル容量)
        vol_term = (X**(1.0 / 3.0)) * ((np.log(X) / np.log(nc))**(1.0 - eps / eg))
    else:
        vol_term = (np.log(X) / np.log(nc))**((2.0 * g + 1.0) * d * (1.0 - eps / eg))
        
    phi_eps = eps / (eg - eps)
    s_val = s_of_X(X, d, g)
    return vol_term * (10.0**(-k_dg * (2.0 - s_val) * phi_eps))

# ==========================================
# 3. 補題1 & 補題2: チャネル直交化 & カタラン境界
# ==========================================
def get_primes(n):
    primes, cand = [], 2
    while len(primes) < n:
        if all(cand % p != 0 for p in primes):
            primes.append(cand)
        cand += 1
    return np.array(primes, dtype=float)

PRIMES_100 = get_primes(100)

def C_matveev_log10(k):
    return np.log10(1.4) + (k + 3.0) * np.log10(30.0) + 4.5 * np.log10(k)

def C_orth(k, C_baker=24.34):
    log2_p = np.log2(PRIMES_100[:k])
    return C_baker * (k / np.sum(1.0 / log2_p)) * np.log(k + 1.0)

# ==========================================
# 4. ビール予想 & ピライ予想: オリジナル第一原理関数
# ==========================================
def beal_height_first_principles(g, d=1):
    return V_ANALOG_KLEIN + S_CURVATURE_KLEIN / K_decay(d, g)

def prime_factors_unique(n):
    n = int(abs(n))
    factors, d, temp = [], 2, n
    while d * d <= temp:
        if temp % d == 0:
            factors.append(d)
            while temp % d == 0:
                temp //= d
        d += 1
    if temp > 1:
        factors.append(temp)
    return factors

def delta_noise_pillai(n):
    if n <= 1:
        return 0.0
    ps = prime_factors_unique(n)
    return np.log(float(n)) * np.prod([1.0 + 1.0 / p for p in ps])

def pillai_height_opt_first_principles(k, g, d=1):
    k_noise = K_decay(d, g) * np.exp(-delta_noise_pillai(k) / sharpness(d, g))
    return V_ANALOG_KLEIN + S_CURVATURE_KLEIN / k_noise - LN2

def pillai_height_min_floor(k):
    return np.log((4.0**3) * float(k))

# ==========================================
# 5. ベンチマークデータ
# ==========================================
abchome_empirical = [
    {"q_min": 1.00, "count": 23827716},
    {"q_min": 1.10, "count": 2742158},
    {"q_min": 1.20, "count": 284905},
    {"q_min": 1.30, "count": 26521},
    {"q_min": 1.40, "count": 2098},
    {"q_min": 1.45, "count": 512},
    {"q_min": 1.50, "count": 103},
    {"q_min": 1.55, "count": 19},
    {"q_min": 1.60, "count": 3},
]

lmfdb_number_field_records = [
    {"field": "Q (d=1)", "d": 1, "label": "Extreme Spike C (N~6.45e11)", "sigma_obs": 1.5116, "offset": (6, -12)},
    {"field": "Q(sqrt(5)) (d=2)", "d": 2, "label": "LMFDB 2.2.5.1-31.1-a1", "sigma_obs": 1.2485, "offset": (6, 4)},
    {"field": "Q(i) (d=2)", "d": 2, "label": "LMFDB 2.0.4.1-65.2-a1", "sigma_obs": 1.2310, "offset": (6, -14)},
    {"field": "Q(zeta_7)+ (d=3)", "d": 3, "label": "LMFDB 3.3.49.1-27.1-a1", "sigma_obs": 1.1682, "offset": (6, -10)},
]

# ==========================================
# 6. 図版生成 (fig1, fig2, fig3, fig4)
# ==========================================
# --- Figure 1 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
k_vals = np.arange(2, 26)
ax1.plot(k_vals, C_matveev_log10(k_vals), 'k--', label=r'Classical Matveev $\log_{10} C_{\mathrm{Mat}}(k) \sim k\log_{10} 30$')
ax1.plot(k_vals, np.log10([C_orth(k) for k in k_vals]), 'b-o', markersize=4, label=r'Adelic Orthogonal $\log_{10} C_{\mathrm{orth}}(k) \sim \mathcal{O}(k\ln^2 k)$')
ax1.fill_between(k_vals, np.log10([C_orth(k) for k in k_vals]), C_matveev_log10(k_vals), color='steelblue', alpha=0.15)
ax1.set_xlabel(r'Number of Distinct Prime Factors $k = \omega(abc)$')
ax1.set_ylabel(r'$\log_{10}(\text{Coupling Constant})$')
ax1.set_title(r'(a) Suppression of Exponential Explosion via Channel Orthogonality')
ax1.grid(True, linestyle=':', alpha=0.6)
ax1.legend(loc='upper left')

b_vals = np.arange(3, 21)
q_cat_1 = [1.0 + (1.0 - np.log(np.abs(2.0 - b)) / np.log(2.0 + b)) * (1.0 / LOG2_3) for b in b_vals]
q_cat_2 = [1.0 + (1.0 - np.log(np.abs(8.0 - b**2)) / np.log(8.0 + b**2)) * (1.0 / LOG2_3) for b in b_vals]
ax2.axhline(q_shannon(1), color='crimson', linewidth=1.8, label=rf'Shannon Ceiling $q_{{\mathrm{{Shannon}}}}(1) = {q_shannon(1):.5f}$')
ax2.plot(b_vals, q_cat_1, 'darkorange', marker='^', markersize=4.5, label=r'Catalan/Linear Bound $q_{\mathrm{Dioph}}(2,b,2+b)$')
ax2.plot(b_vals, q_cat_2, 'seagreen', marker='v', markersize=4.5, label=r'Power Lattice Bound $q_{\mathrm{Dioph}}(2^3,b^2,8+b^2)$')
ax2.scatter([3.1, 3.6, 4.1], [1.62991, 1.62599, 1.62349], color='navy', zorder=5, s=45, label='Known ABC Records (Reyssat, de Weger, Nitaj)')
ax2.set_xlabel(r'Lattice Parameter $b$ (Catalan Boundary at $b=3$: $|3^2 - 2^3| = 1$)')
ax2.set_ylabel(r'ABC Quality $q = \ln c / \ln \mathrm{rad}(abc)$')
ax2.set_title(r'(b) Worst-Case Locking at Catalan Boundary & Baker-Fisher Decay')
ax2.set_ylim(0.98, 1.68)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend(loc='upper right')
plt.tight_layout()
plt.savefig('fig1_orthogonality_abc_szpiro.png', dpi=300)
plt.close()

# --- Figure 2: Szpiro Ceiling & Beal Conjecture (image_eYyIam.png Exact Layout) ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.8))

# Panel (a): Szpiro Ratio Ceiling Across Conductor Regimes
sig_low = q_shannon(1) - C_QMIN / 6.0
sig_glob = 1.0 + eps_global(1, 1)
ax1.axhline(sig_glob, color='crimson', linewidth=1.8, label=rf'High-N Digital Ceiling $\sigma_{{\mathrm{{global}}}} = {sig_glob:.5f}$')
ax1.axhline(sig_low, color='royalblue', linestyle='--', linewidth=1.5, label=rf'Low-N Eisenstein Bound $\sigma_{{\mathrm{{low}}}} = {sig_low:.5f}$')
ax1.scatter([3.37, 10.12, 11.34, 11.81], [1.4839, 1.4987, 1.5063, 1.5116], color='black', zorder=5, s=45, label='Empirical Record Elliptic Curves')
ax1.fill_between([1, 14], sig_low, sig_glob, color='gold', alpha=0.18, label=r'High-Conductor $p$-adic Log-Shell Band')
ax1.set_xlabel(r'Conductor Scale $\log_{10} N$')
ax1.set_ylabel(r'Normalized Szpiro Ratio $\sigma_E$')
ax1.set_title(r'(a) Szpiro Ratio Ceiling Across Conductor Regimes')
ax1.set_ylim(1.46, 1.53)
ax1.grid(True, linestyle=':', alpha=0.6)
ax1.legend(loc='lower right')

# Panel (b): Beal Conjecture (x-axis: degree d = 1..15, genus g = 0..15, 4 red modular lines)
d_range = np.arange(1, 16)

# 4本の赤基準線（文献由来の高さ閾値）+ 1本のオレンジ漸近下限線
ref_lines = [
    (np.log(209040.0), 'crimson', '-', r'$\ln(209040)$ [arXiv:0906.1934]'),
    (np.log(24626.0),  'firebrick', '--', r'$\ln(24626)$ [arXiv:2503.14510]'),
    (np.log(2283.0),   'indianred', '-.', r'$\ln(2283)$'),
    (np.log(573.0),    'red', ':', r'$\ln(573)$ (Modular threshold)'),
    (V_ANALOG_KLEIN,   'darkorange', '-', r'$>\ln(168+2\pi) \approx 5.161$ ($d \to \infty$)')
]

for y_val, col, ls, lbl in ref_lines:
    ax2.axhline(y_val, color=col, linestyle=ls, linewidth=1.3, label=lbl)

# 種数 g = 0 .. 15 の16本の曲線（image_eYyIam.png と同様の黄→緑→青のカラーマップとマーカー）
cmap = plt.cm.jet_r(np.linspace(0.15, 0.95, 16))
markers = ['x', 'o', '^', 'v', 's', 'D', 'x', 'o', '^', 'v', 's', 'D', 'x', 'o', '^', 'v']

for g in range(16):
    y_vals = [beal_height_first_principles(g, d=d_val) for d_val in d_range]
    if g == 5:
        lbl_g = r'$g_{\mathrm{critical}} = 5$'
        lw, ms, z_ord = 1.9, 5.0, 4
    elif g in [0, 1, 2, 3, 4, 10, 15]:
        lbl_g = rf'$g = {g}$'
        lw, ms, z_ord = 1.1, 3.5, 2
    else:
        lbl_g = "_nolegend_"
        lw, ms, z_ord = 0.9, 3.0, 2

    ax2.plot(d_range, y_vals, color=cmap[g], marker=markers[g], markersize=ms,
             markerfacecolor='none', linewidth=lw, zorder=z_ord, label=lbl_g)

ax2.set_xlabel(r'Number Field Extension Degree $d$')
ax2.set_ylabel(r'Height Bound Equations [nats]')
ax2.set_title(r'(b) Beal Conjecture: $A^x+B^y=C^z$ ($x,y,z \geq 3 \Rightarrow N_{\mathrm{sol}}=0$ at $g \geq 5$)')
ax2.set_xlim(0.5, 15.5)
ax2.set_ylim(4.8, 23.0)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend(loc='upper right', ncol=2, fontsize=6.8, frameon=True)

plt.tight_layout()
plt.savefig('fig2_high_conductor_beal.png', dpi=300)
plt.close()

# --- Figure 3 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
k_range = np.arange(2, 106)
genera_all = [0, 1, 2, 3, 4, 5, 6]
colors_all = ['crimson', 'orangered', 'orange', 'gold', 'limegreen', 'dodgerblue', 'navy']

for g, col in zip(genera_all, colors_all):
    ax1.plot(k_range, [pillai_height_opt_first_principles(k, g) for k in k_range], color=col, linewidth=1.3, label=rf'$g = {g}$')

ax1.set_xlabel(r'Target Difference $k = A^x - B^y$ ($x, y \geq 3$)')
ax1.set_ylabel(r'Optimal Height Upper Bound $\ln h_{\mathrm{opt}}(g,k)$ [nats]')
ax1.set_title(r'(a) Pillai Conjecture: Smooth-Number Spikes ($g=0$) vs. Suppression')
ax1.grid(True, linestyle=':', alpha=0.6)
ax1.legend(loc='upper left', ncol=2)

genera_zoom = [1, 2, 3, 4, 5, 6]
colors_zoom = ['orangered', 'orange', 'gold', 'limegreen', 'dodgerblue', 'navy']

for g, col in zip(genera_zoom, colors_zoom):
    lw = 1.9 if g in [3, 4] else 1.2
    ax2.plot(k_range, [pillai_height_opt_first_principles(k, g) for k in k_range], color=col, linewidth=lw, label=rf'$g = {g}$')

floor_min = [pillai_height_min_floor(k) for k in k_range]
ax2.plot(k_range, floor_min, color='blue', linewidth=2.2, label=r'Minimal Floor $\ln(4^3 k)$ ($g_{\mathrm{crit}} = 3 \parallel 4$)')
ax2.fill_between(k_range, 0, floor_min, color='blue', alpha=0.07, label=r'Forbidden Region ($N_{\mathrm{sol}} = 0$)')
ax2.set_xlabel(r'Target Difference $k = A^x - B^y$ ($x, y \geq 3$)')
ax2.set_ylabel(r'$\ln h_{\mathrm{opt}}(g,k)$ [nats] (Zoomed: $0\text{--}20$)')
ax2.set_title(r'(b) Zoomed Crossing with $\ln(4^3 k)$ at $g_{\mathrm{crit}} = 3 \parallel 4$')
ax2.set_ylim(0, 20)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend(loc='upper right', ncol=2)

plt.tight_layout()
plt.savefig('fig3_pillai_conjecture.png', dpi=300)
plt.close()

# --- Figure 4 ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
q_bins = np.array([r["q_min"] for r in abchome_empirical])
counts_emp = np.array([r["count"] for r in abchome_empirical])
bounds_pred = [N_exc_bound(1e18, q - 1.0, d=1, g=1, mode="abc") for q in q_bins]

ax1.semilogy(q_bins, counts_emp, 'ko-', linewidth=1.8, markersize=5, label=r'ABC@home Empirical ($c < 10^{18}$, $2.38\times 10^7$ triples)')
ax1.semilogy(q_bins, bounds_pred, 'r--s', linewidth=1.6, markersize=5, label=r'First-Principles Bound $\mathcal{N}_{\mathrm{exc}}(10^{18}, q-1)$')
ax1.set_xlabel(r'ABC Quality Threshold $q_{\min} = 1 + \varepsilon$')
ax1.set_ylabel(r'Cumulative Exception Count (Log Scale)')
ax1.set_title(r'(a) Blind Statistical Benchmark vs. ABC@home Tail Distribution')
ax1.grid(True, which='both', linestyle=':', alpha=0.6)
ax1.legend(loc='upper right')

d_vals = np.array([1, 2, 3, 4])
sig_glob_d = [1.0 + eps_global(d, 1) for d in d_vals]
sig_shannon_d = [q_shannon(d) for d in d_vals]

ax2.plot(d_vals, sig_shannon_d, 'darkorange', linestyle='-.', marker='^', label=r'Degree-$d$ Shannon Limit $q_{\mathrm{Shannon}}(d) = 1 + \frac{1}{d\log_2 3}$')
ax2.plot(d_vals, sig_glob_d, 'crimson', linestyle='-', marker='o', linewidth=1.8, label=r'Degree-$d$ Digital Ceiling $1 + \varepsilon_{\mathrm{global}}(d,1)$')

obs_d = [r["d"] for r in lmfdb_number_field_records]
obs_sig = [r["sigma_obs"] for r in lmfdb_number_field_records]
ax2.scatter(obs_d, obs_sig, color='navy', zorder=5, s=50, label='LMFDB Number-Field Records ($d=1, 2, 3$)')
for r in lmfdb_number_field_records:
    ax2.annotate(f"{r['field']} ({r['sigma_obs']:.4f})", (r["d"], r["sigma_obs"]),
                 textcoords="offset points", xytext=r["offset"], fontsize=7.5)

ax2.set_xlabel(r'Number Field Extension Degree $d = [K : \mathbb{Q}]$')
ax2.set_ylabel(r'Normalized Szpiro Ratio $\sigma_{E/K}$')
ax2.set_title(r'(b) Blind Extrapolation to Quadratic & Cubic Fields ($d = 2, 3$)')
ax2.set_xticks([1, 2, 3, 4])
ax2.set_ylim(1.05, 1.68)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend(loc='upper right')

plt.tight_layout()
plt.savefig('fig4_blind_benchmarks_abchome_degree.png', dpi=300)
plt.close()

# ==========================================
# 7. コンソール Markdown テーブル一括出力
# ==========================================
print("### Table 1: Szpiro High-Conductor Exception Counts (X = 10^12, d=1, g=1)\n")
print("| Threshold $\\sigma_{\\mathrm{thresh}}$ | $\\varepsilon$ | Penalty $\\Phi(\\varepsilon)$ | Raw Bound | $\\lfloor \\mathcal{N}_{\\mathrm{exc}} \\rfloor$ | Empirical Status ($N \\le 10^{12}$) |")
print("| :--- | :---: | :---: | :---: | :---: | :--- |")
for eps in [0.2500, 0.3500, 0.4500, 0.5000, eps_global(1, 1)]:
    eg = eps_global(1, 1)
    phi = eps / (eg - eps) if eps < eg - 1e-12 else np.inf
    raw = N_exc_bound(1e12, eps, d=1, g=1, mode="szpiro")
    emp = "Few isolated cases" if eps <= 0.35 else ("Record curves (2-4)" if eps <= 0.50 else "0 (Strictly forbidden)")
    phi_str = f"{phi:.3f}" if np.isfinite(phi) else "∞"
    raw_str = f"{raw:.3e}" if raw > 0 else "0"
    floor_str = int(np.floor(raw)) if raw > 0 else 0
    print(f"| $\\sigma_E > {1+eps:.4f}$ | {eps:.4f} | {phi_str} | {raw_str} | **{floor_str}** | {emp} |")

print("\n### Table 2: Beal Conjecture First-Principles Height Decay (d=1, source: 10)\n")
print("| Genus $g$ | Upper Bound $\\ln h(g)$ | Modular Limit $\\ln(573)$ | Klein Asymptote $\\ln(168+2\\pi)$ | Status ($d=1$) |")
print("| :---: | :---: | :---: | :---: | :--- |")
for g in range(2, 9):
    hb = beal_height_first_principles(g, d=1)
    st = "Above Modular Limit" if hb >= MODULAR_BOUND_573 else "**Below $\\ln(573)$ (Suppressed)**"
    print(f"| $g = {g}$ | {hb:.4f} | {MODULAR_BOUND_573:.4f} | {V_ANALOG_KLEIN:.4f} | {st} |")

print("\n### Table 3: Pillai's Conjecture First-Principles Benchmark\n")
print("| $k$ | $\\delta_{\\mathrm{noise}}(k)$ | $\\ln h_{\\mathrm{opt}}(0,k)$ | $\\ln h_{\\mathrm{opt}}(3,k)$ | $\\ln h_{\\mathrm{opt}}(4,k)$ | Floor $\\ln(4^3 k)$ | Crossing Status |")
print("| :---: | :---: | :---: | :---: | :---: | :---: | :--- |")
bench_k = [1, 2, 6, 7, 19, 30, 60, 72, 84, 90, 96]
for k_val in bench_k:
    dn = delta_noise_pillai(k_val)
    h0 = pillai_height_opt_first_principles(k_val, 0)
    h3 = pillai_height_opt_first_principles(k_val, 3)
    h4 = pillai_height_opt_first_principles(k_val, 4)
    fl = pillai_height_min_floor(k_val)
    st = "**Forbidden at $g \\ge 4$**" if h4 < fl else ("**Forbidden at $g \\ge 3$**" if h3 < fl else "Allowed ($g \\le 4$)")
    print(f"| {k_val} | {dn:.3f} | {h0:.2f} | {h3:.3f} | {h4:.3f} | {fl:.3f} | {st} |")

print("\n### Table 4: Blind Benchmark A — ABC@home Cumulative Tail vs. Bound (X = 10^18)\n")
print("| Quality $q_{\\min}$ | $\\varepsilon = q_{\\min}-1$ | ABC@home Empirical Count | First-Principles Bound | Ratio (Bound / Empirical) |")
print("| :---: | :---: | :---: | :---: | :---: |")
for r in abchome_empirical:
    q_m = r["q_min"]
    cnt = r["count"]
    bnd = N_exc_bound(1e18, q_m - 1.0, d=1, g=1, mode="abc")
    ratio_str = f"{bnd / cnt:.2f}x"
    print(f"| $q > {q_m:.2f}$ | {q_m-1.0:.2f} | {cnt:,} | {bnd:.2e} | {ratio_str} |")

print("\n### Table 5: Blind Benchmark B — Extrapolation to Degree-d Number Fields (LMFDB)\n")
print("| Number Field $K$ | Degree $d$ | LMFDB Record Curve | Observed $\\sigma_{E/K}$ | Predicted Ceiling $1+\\varepsilon_{\\mathrm{global}}(d,1)$ | Margin |")
print("| :--- | :---: | :--- | :---: | :---: | :---: |")
for r in lmfdb_number_field_records:
    d_val = r["d"]
    ceil_d = 1.0 + eps_global(d_val, 1)
    margin = ceil_d - r["sigma_obs"]
    print(f"| {r['field']} | {d_val} | {r['label']} | {r['sigma_obs']:.4f} | **{ceil_d:.4f}** | {margin:+.4f} |")

