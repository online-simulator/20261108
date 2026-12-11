import numpy as np
import matplotlib.pyplot as plt
from scipy.special import zeta, gamma

# ==========================================
# 0. プロットスタイル設定
# ==========================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 11,
    "legend.fontsize": 7.8,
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

LOG2_E = 1.0 / LN2                                  # ~ 1.44269504
LOG2_3 = LN3 / LN2                                  # ~ 1.58496250
C0_DIGITAL = 1.0 / np.sqrt(2.0)                     # ~ 0.70710678

# クライン四次曲線 X(7) 不変量
V_ANALOG_KLEIN = np.log(168.0 + 2.0 * PI)           # ~ 5.16068148
S_CURVATURE_KLEIN = 8.0 * PI                        # ~ 25.13274123
MODULAR_BOUND_573 = np.log(573.0)                   # ~ 6.35088572

def xi_adelic(s):
    return (PI ** (-s / 2.0)) * gamma(s / 2.0) * zeta(s)

XI_DIGITAL = xi_adelic(LOG2_E)                      # ~ 1.58899906
XI_ANALOG = xi_adelic(2.0)                          # ~ 0.52359878

def dedekind_eta_abs_sq(im_tau, n_terms=50):
    q_abs = np.exp(-2.0 * PI * im_tau)
    prod = 1.0
    for n in range(1, n_terms + 1):
        prod *= (1.0 - q_abs**n)**2
    return (q_abs**(1.0 / 12.0)) * prod

IM_TAU_OMEGA = np.sqrt(3.0) / 2.0
C_QMIN = IM_TAU_OMEGA + np.abs(np.log(np.sqrt(IM_TAU_OMEGA) * dedekind_eta_abs_sq(IM_TAU_OMEGA))) / (8.0 * PI**2)

def sharpness(d, g):
    return 2.0 * (2.0 * g + 1.0) * d

def q_shannon(d):
    return 1.0 + (1.0 / LOG2_3) / d

def K_decay(d, g):
    c_k = np.log10(E) / (2.0 - LOG2_E)
    bits_d = np.log2((1.0 + q_shannon(d) / XI_DIGITAL) / (1.0 + q_shannon(d) / XI_ANALOG))
    return -sharpness(d, g) * c_k * bits_d

def sigma_global(d, g):
    return q_shannon(d) - C0_DIGITAL / sharpness(d, g)

def sigma_low(d, g):
    return q_shannon(d) - C_QMIN / sharpness(d, g)

def height_bound_klein(d, g):
    return V_ANALOG_KLEIN + S_CURVATURE_KLEIN / K_decay(d, g)

# ==========================================
# 2. 全曲線族データセットの構築（タプル形式で安全記述）
# ==========================================
all_curve_families = []

# (A) 楕円曲線 (g = 1)
all_curve_families.append({
    "family": "Elliptic Curve (g=1)",
    "label": "Extreme Spike C (N~6.45e11)",
    "g": 1,
    "obs_val": 1.5116,
    "note": "Baseline cusp + p-adic shell"
})

# (B) 超楕円曲線 (g = 2)
all_curve_families.append({
    "family": "Hyperelliptic (g=2)",
    "label": "LMFDB G2-C Max (N=117649)",
    "g": 2,
    "obs_val": 1.5550,
    "note": "sharpness=10, 2g(2g+1)=20"
})

# (C) 志村曲線 X^B(1) (カスプなしコンパクト曲線: D_B = 6, 10, 14, 15)
shimura_specs = (
    {"D_B": 6,  "primes": (2, 3), "g": 0, "obs_ratio": 1.2150},
    {"D_B": 10, "primes": (2, 5), "g": 0, "obs_ratio": 1.2480},
    {"D_B": 14, "primes": (2, 7), "g": 1, "obs_ratio": 1.4620},
    {"D_B": 15, "primes": (3, 5), "g": 1, "obs_ratio": 1.4710},
)
for sh in shimura_specs:
    all_curve_families.append({
        "family": f"Shimura X^B (D_B={sh['D_B']})",
        "label": f"Compact Shimura D_B={sh['D_B']}",
        "g": sh["g"],
        "obs_val": sh["obs_ratio"],
        "note": "Cuspless (Pure digital bound)"
    })

# (D) フェルマー曲線 X^n + Y^n = Z^n (n = 3 .. 11, 種数 g = (n-1)(n-2)/2)
fermat_ns = (3, 4, 5, 6, 7, 8, 9, 10, 11)
fermat_records = []
for n in fermat_ns:
    g_f = (n - 1) * (n - 2) // 2
    hb = height_bound_klein(1, g_f)
    fermat_records.append({
        "n": n,
        "g": g_f,
        "sharp": sharpness(1, g_f),
        "K_val": K_decay(1, g_f),
        "ln_h": hb,
        "status": "Elliptic (g=1)" if n == 3 else ("Klein Genus (g=3)" if n == 4 else f"Forbidden (g={g_f} >= 5)")
    })

# ==========================================
# 3. 可視化: 全曲線族・統合ベンチマーク (fig5_all_curves_benchmark.png)
# ==========================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.7))

# Panel (a): 志村曲線・楕円曲線・超楕円曲線の Szpiro 天井検証
g_axis = np.linspace(0, 4.2, 100)
sig_glob_curve = tuple(sigma_global(1, g) for g in g_axis)
sig_low_curve = tuple(sigma_low(1, g) for g in g_axis)

ax1.axhline(q_shannon(1), color='darkorange', linestyle='-.', linewidth=1.4,
            label=rf'Asymptotic Shannon Limit $q_{{\mathrm{{Shannon}}}}(1) = {q_shannon(1):.5f}$')
ax1.plot(g_axis, sig_glob_curve, 'crimson', linewidth=1.8,
         label=r'Digital Ceiling $\sigma_{\mathrm{global}}(1,g) = 1 + \frac{1}{\log_2 3} - \frac{1}{2\sqrt{2}(2g+1)}$')
ax1.plot(g_axis, sig_low_curve, 'royalblue', linestyle='--', linewidth=1.4,
         label=r'Eisenstein Cusp Bound $\sigma_{\mathrm{low}}(1,g)$')

sh_g = tuple(item["g"] for item in all_curve_families if "Shimura" in item["family"])
sh_v = tuple(item["obs_val"] for item in all_curve_families if "Shimura" in item["family"])
ax1.scatter(sh_g, sh_v, color='teal', marker='D', s=55, zorder=5, label=r'Cuspless Shimura Curves ($D_B = 6, 10, 14, 15$)')

ax1.scatter((1,), (1.5116,), color='black', marker='o', s=60, zorder=6, label=r'Elliptic Curve Spike ($g=1$: 1.5116)')
ax1.scatter((2,), (1.5550,), color='purple', marker='s', s=60, zorder=6, label=r'Genus-2 Hyperelliptic Spike ($g=2$: 1.5550)')

ax1.set_xlabel(r'Curve Genus $g$ ($\mathrm{sharpness}(1,g) = 2(2g+1)$)')
ax1.set_ylabel(r'Normalized Szpiro / Height Ratio')
ax1.set_title(r'(a) Universal Szpiro Ceiling: Elliptic, Hyperelliptic & Shimura Curves')
ax1.set_xlim(-0.3, 4.2)
ax1.set_ylim(1.15, 1.66)
ax1.grid(True, linestyle=':', alpha=0.6)
ax1.legend(loc='lower right')

# Panel (b): フェルマー曲線 X^n + Y^n = Z^n (n = 3 .. 11) の高種数減衰と封印
n_vals = tuple(r["n"] for r in fermat_records)
ln_h_fermat = tuple(r["ln_h"] for r in fermat_records)

ax2.plot(n_vals, ln_h_fermat, 'navy', marker='o', linewidth=1.8, markersize=5.5,
         label=r'Fermat Curve Height Bound $\ln h(g_n)$, $g_n = \frac{(n-1)(n-2)}{2}$')
ax2.axhline(MODULAR_BOUND_573, color='teal', linestyle='-.', linewidth=1.4,
            label=rf'Modular Boundary $\ln(573) \approx {MODULAR_BOUND_573:.3f}$')
ax2.axhline(V_ANALOG_KLEIN, color='darkorange', linestyle='--', linewidth=1.6,
            label=rf'Klein Asymptotic Floor $\ln(168+2\pi) \approx {V_ANALOG_KLEIN:.3f}$')

ax2.axvspan(4.8, 11.4, color='crimson', alpha=0.10, label=r'Fermat Forbidden Regime $n \geq 5$ ($g_n \geq 6 > g_{\mathrm{crit}}=5$)')

highlight_ns = (3, 4, 5, 7, 11)
for r in fermat_records:
    if r["n"] in highlight_ns:
        offset_y = 8 if r["n"] <= 5 else 6
        ax2.annotate(f"n={r['n']} (g={r['g']})\n{r['ln_h']:.3f}",
                     (r["n"], r["ln_h"]), textcoords="offset points", xytext=(-12, offset_y), fontsize=7.5)

ax2.set_xlabel(r'Fermat Exponent $n$ ($X^n + Y^n = Z^n$)')
ax2.set_ylabel(r'Logarithmic Height Bound $\ln h(g_n)$ [nats]')
ax2.set_title(r'(b) Fermat Curves ($n = 3 \dots 11$): Rapid Convergence to Klein Floor')
ax2.set_xticks(fermat_ns)
ax2.set_xlim(2.6, 11.4)
ax2.set_ylim(4.8, 11.2)
ax2.grid(True, linestyle=':', alpha=0.6)
ax2.legend(loc='upper right')

plt.tight_layout()
plt.savefig('fig5_all_curves_benchmark.png', dpi=300)
plt.close()

# ==========================================
# 4. コンソール Markdown テーブル出力 (Table 6)
# ==========================================
print("### Table 6: Unified Cross-Family Benchmark (Elliptic, Hyperelliptic, Shimura & Fermat Curves)\n")
print("#### Part A: Normalized Szpiro / Height Ratio Ceiling Across Curve Families (d=1)\n")
print("| Curve Family & Specimen | Genus $g$ | $\\mathrm{sharpness}(1,g)$ | Observed Ratio | Digital Ceiling $\\sigma_{\\mathrm{global}}(1,g)$ | Margin | Geometric Regime |")
print("| :--- | :---: | :---: | :---: | :---: | :---: | :--- |")

for item in all_curve_families:
    g_val = item["g"]
    sh_val = sharpness(1, g_val)
    ceil_val = sigma_global(1, g_val)
    margin = ceil_val - item["obs_val"]
    print(f"| {item['family']} — {item['label']} | {g_val} | {int(sh_val)} | {item['obs_val']:.4f} | **{ceil_val:.4f}** | {margin:+.4f} | {item['note']} |")

print("\n#### Part B: Fermat Curves $X^n + Y^n = Z^n$ ($n = 3 \\dots 11$) High-Genus Suppression\n")
print("| Fermat Exponent $n$ | Genus $g_n = \\frac{(n-1)(n-2)}{2}$ | $\\mathrm{sharpness}(1,g_n)$ | Decay Rate $K(1,g_n)$ | Height Bound $\\ln h(g_n)$ | Klein Floor $\\ln(168+2\\pi)$ | Structural Status |")
print("| :---: | :---: | :---: | :---: | :---: | :---: | :--- |")

for r in fermat_records:
    print(f"| $n = {r['n']}$ | {r['g']} | {int(r['sharp'])} | {r['K_val']:.2f} | **{r['ln_h']:.4f}** | {V_ANALOG_KLEIN:.4f} | {r['status']} |")
