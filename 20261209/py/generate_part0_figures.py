import os
import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange, Rational
from scipy.integrate import quad

os.makedirs("img", exist_ok=True)
plt.style.use("dark_background")
plt.rcParams["axes.edgecolor"] = "#555555"
plt.rcParams["grid.color"] = "#333333"

def save_fig(fig, basename):
    svg_path = os.path.join("img", f"{basename}.svg")
    png_path = os.path.join("img", f"{basename}.png")
    fig.savefig(svg_path, format="svg", bbox_inches="tight")
    fig.savefig(png_path, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {svg_path} & {png_path}")

def s_pq(p, q):
    d = p - q
    return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)
s_saddle_inv = 1.0 / s_saddle
C2_exact = 0.6601618158468695
two_C2_exact = 2.0 * C2_exact

N_max = 200000
primes_all = list(primerange(3, N_max + 40))
prime_set = set(primes_all)

# ==============================================================================
# 図0-1: 複素写像 s_pq の双曲線軌道群
# ==============================================================================
fig, ax = plt.subplots(figsize=(7.5, 6.5))
x_vals = np.linspace(1.0, 6.0, 400)
d_curves = (2, 4, 6, 8, 10)
cols_hyp = ("gold", "greenyellow", "limegreen", "deepskyblue", "royalblue")

ax.plot(x_vals, x_vals / np.sqrt(2.0), color="orangered", linestyle="-", linewidth=1.3, label="y_inf(2) = x / sqrt(2)")
for d, col in zip(d_curves, cols_hyp):
    y_vals = np.sqrt(np.maximum(0.0, x_vals**2 - 1.0)) * np.sqrt(d) / 2.0
    lbl = f"p-q={d} -> x^2 - {4/d:.2g}y^2 = 1" if d in (2, 4, 6) else f"p-q={d}"
    ax.plot(x_vals, y_vals, color=col, linewidth=1.6, label=lbl)

ax.scatter((s_saddle.real,), (s_saddle.imag,), color="red", s=110, zorder=10, label="s_saddle_point (7,3)")
ax.set_title("s_pq = (p+q)/(p-q) + i*sqrt(p*q/(p-q)) -> Hyperbola", fontsize=11)
ax.set_xlabel("x = real(s_pq)")
ax.set_ylabel("y = imag(s_pq)")
ax.set_xlim(1.0, 6.0)
ax.set_ylim(0.0, 10.0)
ax.grid(True, alpha=0.4)
ax.legend(loc="upper left", fontsize=8.5)
save_fig(fig, "s_pq_hyperbola")

# ==============================================================================
# 図0-2: 反転写像 1/s_pq のレムニスケート軌道
# ==============================================================================
fig, ax = plt.subplots(figsize=(7.5, 6.5))
u_line = np.linspace(0.0, 1.0, 300)
ax.plot(u_line, -u_line / np.sqrt(2.0), color="orangered", linewidth=1.3, label="v_zero(2) = -u / sqrt(2)")

for d, col in zip(d_curves, cols_hyp):
    inv_pts = 1.0 / (x_vals + 1j * (np.sqrt(np.maximum(0.0, x_vals**2 - 1.0)) * np.sqrt(d) / 2.0))
    ax.plot(inv_pts.real, inv_pts.imag, color=col, linewidth=1.6, label=f"p-q={d} Lemniscate")

ax.scatter((s_saddle_inv.real,), (s_saddle_inv.imag,), color="red", s=110, zorder=10, label="1 / s_saddle_point")
ax.set_title("Lemniscate: (u^2 + v^2)^2 = u^2 - 4*v^2 / (p-q)", fontsize=11)
ax.set_xlabel("u = real(1/s_pq)")
ax.set_ylabel("v = imag(1/s_pq)")
ax.set_xlim(0.0, 1.0)
ax.set_ylim(-0.8, 0.02)
ax.grid(True, alpha=0.4)
ax.legend(loc="lower left", fontsize=8.5)
save_fig(fig, "lemniscate_inv")

# ==============================================================================
# 図0-3: フラクタル状態密度 DOS_fractal(r)
# ==============================================================================
fig, ax = plt.subplots(figsize=(7.5, 6.5))
r_arr = np.linspace(0.1, 0.3, 300)
number_D = 1.0 / (r_arr**2)
rho_primes = two_C2_exact / (np.log(r_arr)**2)
dos_fractal = number_D * rho_primes

ax.plot(r_arr, number_D, color="red", linewidth=2.0, label="number_D = 1 / r^2")
ax.plot(r_arr, rho_primes, color="yellow", linewidth=2.0, label="rho_primes = 2*C_2 / (log r)^2")
ax.plot(r_arr, dos_fractal, color="lime", linewidth=2.2, label="DOS_fractal = number_D * rho_primes")
ax.set_title("Density of States: DOS -> ∞ as r -> 0", fontsize=11)
ax.set_xlabel("r = sqrt(u^2 + v^2)")
ax.set_ylabel("density")
ax.set_xlim(0.1, 0.3)
ax.set_ylim(0.0, 100.0)
ax.grid(True, alpha=0.4)
ax.legend(loc="upper right", fontsize=9)
save_fig(fig, "dos_fractal")

# ==============================================================================
# 図0-4: モジュラー不変量 |D| と X(10), X(7)
# ==============================================================================
fig, ax = plt.subplots(figsize=(7.5, 6.5))
min_pairs = ((2, 5, 3), (4, 7, 3), (6, 11, 5), (8, 11, 3), (10, 13, 3))
d_min_x = [item[0] for item in min_pairs]
d_min_y = [(4.0 / 3.0) * (item[1] * item[2]) / item[0] for item in min_pairs]

ax.axhline(10.0, color="red", linewidth=2.0, label="X(10) of modular curve -> twin primes (|D|=10)")
ax.axhline(7.0, color="yellow", linewidth=2.0, label="X(7) of Kleinian quartic -> cousin primes (|D|=7)")
ax.plot(d_min_x, d_min_y, color="lime", marker="v", markersize=8, linewidth=2.0, label="|D_min| = (4/3)*p*q/(p-q)")
ax.set_title("|D| = (4/3) * p*q / (p-q) -> Modular Curve Levels", fontsize=11)
ax.set_xlabel("p - q")
ax.set_ylabel("|D|")
ax.set_xlim(1.8, 10.5)
ax.set_ylim(4.0, 14.0)
ax.grid(True, alpha=0.4)
ax.legend(loc="upper right", fontsize=8.5)
save_fig(fig, "modular_invariant_D")

# ==============================================================================
# 図0-5: モジュラー結晶重みスイッチ階層
# ==============================================================================
fig, ax = plt.subplots(figsize=(8.5, 6.0))
d_even = np.arange(2, 212, 2)
primes_small = list(primerange(3, 2500))

ratios_trans, cn_unified_vals, c2_trunc_vals = [], [], []
for d in d_even:
    N_lim = max(3, d - 1)
    p_sub = [p for p in primes_small if p <= N_lim]
    c2_trunc_vals.append(np.prod([1.0 - 1.0 / ((p - 1.0)**2) for p in p_sub]))
    ratios_trans.append(np.prod([(p - 1.0) / (p - 2.0) for p in p_sub if d % p == 0]))
    cn_unified_vals.append(np.prod([(1.0 + 1.0 / (p - 1.0)) if (d % p == 0) else (1.0 - 1.0 / ((p - 1.0)**2)) for p in p_sub]))

ax.plot(d_even, c2_trunc_vals, color="red", linewidth=1.5, label="C2(N), N = max(3, p-q-1)")
ax.plot(d_even, ratios_trans, color="orange", marker="^", markersize=3.5, linewidth=1.2, label="ratio_transmission(N) -> Cn/C2 >= 1")
ax.plot(d_even, cn_unified_vals, color="lime", marker="v", markersize=3.5, linewidth=1.2, label="Cn_unified(N)")
ax.set_title("Hardy-Littlewood => Polignac Conjecture from Modular Space with Crystal", fontsize=11)
ax.set_xlabel("p - q")
ax.set_ylabel("Weight / Ratio")
ax.set_ylim(0.0, 4.0)
ax.grid(True, alpha=0.4)
ax.legend(loc="upper left", fontsize=8.5)
save_fig(fig, "modular_crystal_weights")

# ==============================================================================
# 図0-6: N=10 正則アイゼンシュタイン基底と 2*C_2 収束
# ==============================================================================
S_10 = float(Rational(15, 8))
S_outside_10 = np.prod([1.0 - 1.0 / ((p - 1.0)**2) for p in primes_all if p != 5])
two_C2_derived = S_10 * S_outside_10

twin_q_all = np.array([q for q in primes_all if (q + 2) in prime_set and q <= N_max])
X_grid_c2 = np.logspace(2.5, 5.3, 45)
pi_2_actual = np.array([np.sum(twin_q_all <= x) for x in X_grid_c2])
C_eff_asymp = pi_2_actual / (X_grid_c2 / (np.log(X_grid_c2)**2))
li2_vals = np.array([quad(lambda t: 1.0 / (np.log(t)**2), 3.0, x)[0] for x in X_grid_c2])
C_eff_dos = pi_2_actual / li2_vals

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
ax1.semilogx(X_grid_c2, C_eff_dos, label="DOS Integral Ratio: π_2(X) / ∫ dt/(log t)^2", color="lime", marker="o", markersize=3.5, linewidth=1.8)
ax1.semilogx(X_grid_c2, C_eff_asymp, label="Asymptotic Ratio: π_2(X) / (X/(log X)^2)", color="cyan", linestyle="-.", linewidth=1.5)
ax1.axhline(two_C2_derived, color="red", linestyle="--", linewidth=2, label=f"Eisenstein Basis Derived 2*C_2 = {two_C2_derived:.5f}")
ax1.set_title("Convergence of Empirical Twin Prime Constant to Derived 2*C_2")
ax1.set_xlabel("Prime Scale X (log scale)")
ax1.set_ylabel("Effective Constant Value")
ax1.set_ylim(1.1, 1.8)
ax1.grid(True, which="both", alpha=0.3)
ax1.legend(fontsize=8.5)

p_subset = [p for p in primes_all[:800] if p != 5]
partial_products = np.cumprod([1.0 - 1.0 / ((p - 1.0)**2) for p in p_subset]) * S_10
ax2.plot(p_subset, partial_products, label="S_10 × Π_{p <= P, p!=2,5} (1 - 1/(p-1)^2)", color="orange", linewidth=2)
ax2.axhline(two_C2_exact, color="red", linestyle="--", linewidth=1.8, label=f"Exact 2*C_2 = {two_C2_exact:.6f}")
ax2.set_xscale("log")
ax2.set_title("Euler Product Convergence from Level 10 Basis (S_10 = 15/8)")
ax2.set_xlabel("Prime P in Euler Product (log scale)")
ax2.set_ylabel("Accumulated Constant Value")
ax2.grid(True, which="both", alpha=0.3)
ax2.legend(fontsize=8.5)
plt.tight_layout()
save_fig(fig, "eisenstein_basis_C2_convergence")
print("図0-1 〜 図0-6 の生成が完了しました！")


import os
import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange
from scipy.integrate import quad

os.makedirs("img", exist_ok=True)
plt.style.use("dark_background")
plt.rcParams["axes.edgecolor"] = "#555555"
plt.rcParams["grid.color"] = "#333333"

def save_fig(fig, basename):
    svg_path = os.path.join("img", f"{basename}.svg")
    png_path = os.path.join("img", f"{basename}.png")
    fig.savefig(svg_path, format="svg", bbox_inches="tight")
    fig.savefig(png_path, format="png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {svg_path} & {png_path}")

def s_pq(p, q):
    d = p - q
    return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)
u_saddle = (1.0 / s_saddle).real
sigma_saddle = 1.0 - u_saddle
two_C2_exact = 2.0 * 0.6601618158468695

N_max = 200000
primes_all = list(primerange(3, N_max + 40))
prime_set = set(primes_all)
twin_q_all = np.array([q for q in primes_all if (q + 2) in prime_set and q <= N_max])

# ==============================================================================
# 図0-7: 双子素数誤差評価 & シフト畳み込み和
# ==============================================================================
r_vals_twin = np.array([1.0 / abs(s_pq(q + 2, q)) for q in twin_q_all])
R_grid_tc = np.logspace(-5.3, -1.2, 55)
r0_twin = 1.0 / abs(s_pq(5, 3))

M_exp_tc, Err_abs_tc, Bound_tc = [], [], []
for R in R_grid_tc:
    n_true = np.sum((r_vals_twin >= R) & (r_vals_twin <= r0_twin))
    X_eq = 1.0 / (np.sqrt(1.5) * R)
    m_exp = two_C2_exact * X_eq / (np.log(X_eq)**2) if X_eq > 3 else 0
    M_exp_tc.append(m_exp)
    Err_abs_tc.append(abs(n_true - m_exp))
    Bound_tc.append(1.5 * ((R / r0_twin)**(-sigma_saddle)))

def eta_product_coeffs_exact(divisors, limit):
    coeffs = np.zeros(limit + 1, dtype=np.float64)
    coeffs[0] = 1.0
    for d in divisors:
        for m in range(1, limit // d + 1):
            step = d * m
            for k in range(limit, step - 1, -1):
                coeffs[k] -= coeffs[k - step]
    return coeffs

limit_n = 5000
a_f_10 = eta_product_coeffs_exact((1, 2, 5, 10), limit_n)
lambda_f_10 = np.zeros(limit_n + 1)
lambda_f_10[1:] = a_f_10[1:] / np.sqrt(np.arange(1, limit_n + 1))
X_shift = np.arange(1, limit_n - 2)
norm_shift_sum = np.cumsum([lambda_f_10[n] * lambda_f_10[n + 2] for n in X_shift])
ram_bound = 2.0 * (X_shift**(0.5 + u_saddle))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))
ax1.loglog(R_grid_tc, M_exp_tc, label="Main Term M(R) ~ R^(-1)", color="cyan", linewidth=2)
ax1.loglog(R_grid_tc, Bound_tc, label=f"Universal Saddle Bound ~ R^(-{sigma_saddle:.3f})", color="red", linestyle="--", linewidth=2)
ax1.loglog(R_grid_tc, Err_abs_tc, label="Actual Error |E(R)|", color="lime", marker="o", markersize=3, alpha=0.85)
ax1.invert_xaxis()
ax1.set_title("Twin Primes (p-q=2): Error |E(R)| vs Saddle Bound")
ax1.set_xlabel("Threshold Distance R (log scale, R -> 0 to right)")
ax1.set_ylabel("Count / Magnitude (log scale)")
ax1.grid(True, which="both", alpha=0.3)
ax1.legend(fontsize=8.5)

ax2.plot(X_shift, np.abs(norm_shift_sum), label="|Shifted Sum (d=2)| |Σ λ_f(n)λ_f(n+2)|", color="orange", linewidth=1.2)
ax2.plot(X_shift, ram_bound, label=f"Ramanujan + Saddle Bound ~ X^{0.5 + u_saddle:.3f}", color="red", linestyle="--", linewidth=2)
ax2.set_title("Modular X(10) Form Shifted Sum (Parity Breaking)")
ax2.set_xlabel("Prime Scale X")
ax2.set_ylabel("Normalized Magnitude")
ax2.grid(True, alpha=0.3)
ax2.legend(fontsize=8.5)
plt.tight_layout()
save_fig(fig, "twin_cousin_saddle_verification")

# ==============================================================================
# 図0-8: ポリニャック予想の統一収束検証
# ==============================================================================
def calc_Cn_unified_2C(d, p_lim=50000):
    ps = list(primerange(3, p_lim + 1))
    prod = np.prod([(1.0 + 1.0 / (p - 1.0)) if (d % p == 0) else (1.0 - 1.0 / ((p - 1.0)**2)) for p in ps])
    return 2.0 * prod

d_list = (2, 4, 6, 10, 12, 30)
cols_pol = ("cyan", "lime", "gold", "magenta", "orange", "deepskyblue")
X_grid_pol = np.logspace(2.8, 5.3, 40)
li2_pol = np.array([quad(lambda t: 1.0 / (np.log(t)**2), 3.0, x)[0] for x in X_grid_pol])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
Cn_dict = {}
for d, col in zip(d_list, cols_pol):
    cn_val = calc_Cn_unified_2C(d)
    Cn_dict[d] = cn_val
    pairs_q = np.array([q for q in primes_all if (q + d) in prime_set and q <= N_max])
    pi_d = np.array([np.sum(pairs_q <= x) for x in X_grid_pol])
    ax1.semilogx(X_grid_pol, pi_d / li2_pol, label=f"d={d} (Theory: {cn_val:.3f})", color=col, marker="o", markersize=2.5, linewidth=1.5)
    ax1.axhline(cn_val, color=col, linestyle="--", alpha=0.6, linewidth=1.2)
    
    scale_f = np.sqrt(4.0 / (d**2) + 1.0 / d)
    R_g = 1.0 / (X_grid_pol * scale_f)
    err_a = np.abs(pi_d - cn_val * li2_pol)
    ax2.loglog(R_g, err_a, label=f"|E_{d}(R)| (d={d})", color=col, marker=".", markersize=4, alpha=0.85, linewidth=1.2)

R_ref = np.logspace(-5.5, -2.5, 50)
saddle_univ = 2.5 * ((R_ref / R_ref[-1])**(-sigma_saddle))
main_ref = Cn_dict[2] * (1.0 / (R_ref * np.sqrt(1.5))) / (np.log(1.0 / R_ref)**2)

ax2.loglog(R_ref, main_ref, color="white", linestyle="-", linewidth=2, label="Min Main Term M_2(R) ~ R^(-1)")
ax2.loglog(R_ref, saddle_univ, color="red", linestyle="--", linewidth=2.5, label=f"Universal Saddle Bound ~ R^(-{sigma_saddle:.3f})")
ax2.invert_xaxis()

ax1.set_title("Unified Convergence of Polignac Constants (d = 2, 4, 6, 10, 12, 30)")
ax1.set_xlabel("Prime Scale X (log scale)")
ax1.set_ylabel("Empirical Ratio π_d(X) / ∫ dt/(log t)^2")
ax1.set_ylim(1.1, 3.8)
ax1.grid(True, which="both", alpha=0.3)
ax1.legend(loc="upper right", fontsize=8.5)

ax2.set_title("Universal Saddle Point Bound vs Actual Errors |E_d(R)|")
ax2.set_xlabel("Threshold Distance R (log scale, R -> 0 to right)")
ax2.set_ylabel("Error Magnitude |E_d(R)| (log scale)")
ax2.grid(True, which="both", alpha=0.3)
ax2.legend(loc="upper left", fontsize=8.5)
plt.tight_layout()
save_fig(fig, "polignac_unified_convergence")

# ==============================================================================
# 図0-9: 順序付きゴールドバッハ双対検証
# ==============================================================================
def s_pq_goldbach_norm(p, q):
    S = p + q
    return complex((p - q) / S, 2.0 * np.sqrt(p * q) / S)

rho_right = complex(0.5, np.sqrt(3.0) / 2.0)
rho_left = complex(-0.5, np.sqrt(3.0) / 2.0)

def calc_goldbach_singular(two_N, ps_odd):
    N = two_N // 2
    prod = np.prod([(1.0 + 1.0 / (p - 1.0)) if (N % p == 0) else (1.0 - 1.0 / ((p - 1.0)**2)) for p in ps_odd])
    return 2.0 * prod

sample_2N = (100, 1000, 10000)
circle_pts = {}
for two_N in sample_2N:
    pts = [s_pq_goldbach_norm(two_N - q, q) for q in primes_all if q <= two_N - 3 and (two_N - q) in prime_set]
    circle_pts[two_N] = np.array(pts)

even_rng = np.arange(40000, 40062, 2)
ps_for_gb = list(primerange(3, 30000))
emp_ord, theo_gb = [], []

for two_N in even_rng:
    r2_cnt = sum(1 for q in primes_all if q <= two_N - 3 and (two_N - q) in prime_set)
    dos_int, _ = quad(lambda t: 1.0 / (np.log(t)**2), 3.0, float(two_N))
    emp_ord.append(r2_cnt / dos_int)
    theo_gb.append(calc_goldbach_singular(two_N, ps_for_gb))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
theta = np.linspace(0, np.pi, 400)
ax1.plot(np.cos(theta), np.sin(theta), color="gray", linestyle="--", linewidth=1.5, label="Upper Semicircle X^2 + Y^2 = 1")

for two_N, col, sz in zip(sample_2N, ("cyan", "lime", "orange"), (35, 18, 8)):
    pts = circle_pts[two_N]
    ax1.scatter(pts.real, pts.imag, color=col, s=sz, alpha=0.8, label=f"2N = {two_N} ({len(pts)} ordered pairs)")

ax1.scatter((rho_right.real, rho_left.real), (rho_right.imag, rho_left.imag), color="red", s=140, marker="*", zorder=10, label="Elliptic Saddles ±0.5 + i√3/2")
ax1.scatter((0.0,), (1.0,), color="magenta", s=90, marker="D", zorder=10, label="Symmetric Center (p=q=N)")
ax1.set_title("Goldbach Ordered Pairs: Symmetric Orbit on Upper Semicircle")
ax1.set_xlabel("Real Part X = (p - q) / 2N")
ax1.set_ylabel("Imaginary Part Y = 2√(pq) / 2N")
ax1.set_xlim(-1.08, 1.08)
ax1.set_ylim(0.0, 1.15)
ax1.set_aspect("equal")
ax1.grid(True, alpha=0.3)
ax1.legend(loc="lower center", fontsize=8.5)

ax2.plot(even_rng, theo_gb, color="red", linestyle="--", marker="s", markersize=5, linewidth=1.8, label="Modular Crystal Weight Theory 2*C_GB(2N)")
ax2.plot(even_rng, emp_ord, color="lime", linestyle="-", marker="o", markersize=5, linewidth=1.8, label="Empirical Ordered Ratio R_2(2N) / ∫ dt/(log t)^2")

for mult30 in (40020, 40050):
    ax2.axvline(mult30, color="gold", linestyle=":", alpha=0.8)
    ax2.text(mult30 + 0.5, 3.65, f"2N={mult30}\n(30k peak)", color="gold", fontsize=8.5, fontweight="bold")

ax2.set_title("Goldbach Singular Series: Ordered R_2(2N) vs Crystal Weight")
ax2.set_xlabel("Even Integer 2N (40000 to 40060)")
ax2.set_ylabel("Normalized Goldbach Density")
ax2.grid(True, alpha=0.3)
ax2.legend(loc="upper right", fontsize=8.5)
plt.tight_layout()
save_fig(fig, "goldbach_ordered_dual_verification")
print("図0-7 〜 図0-9 の生成が完了しました！")


import os
import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange

os.makedirs("img", exist_ok=True)
plt.style.use("dark_background")
plt.rcParams["axes.edgecolor"] = "#555555"
plt.rcParams["grid.color"] = "#333333"

def s_pq(p, q):
    d = p - q
    return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)
u_saddle = (1.0 / s_saddle).real
sigma_saddle = 1.0 - u_saddle
two_C2_exact = 2.0 * 0.6601618158468695

N_max = 200000
primes_all = list(primerange(3, N_max + 10))
prime_set = set(primes_all)

twin_q_all = np.array([q for q in primes_all if (q + 2) in prime_set and q <= N_max])
cousin_q_all = np.array([q for q in primes_all if (q + 4) in prime_set and q <= N_max])

def eta_product_coeffs_exact(divisors, limit):
    coeffs = np.zeros(limit + 1, dtype=np.float64)
    coeffs[0] = 1.0
    for d in divisors:
        for m in range(1, limit // d + 1):
            step = d * m
            for k in range(limit, step - 1, -1):
                coeffs[k] -= coeffs[k - step]
    return coeffs

limit_n = 5000
# 双子素数用: X(10) レベル10
a_f_10 = eta_product_coeffs_exact((1, 2, 5, 10), limit_n)
lambda_f_10 = np.zeros(limit_n + 1)
lambda_f_10[1:] = a_f_10[1:] / np.sqrt(np.arange(1, limit_n + 1))

# いとこ素数用: クライン X(7)×X(3) レベル21
a_f_21 = eta_product_coeffs_exact((1, 3, 7, 21), limit_n)
lambda_f_21 = np.zeros(limit_n + 1)
lambda_f_21[1:] = a_f_21[1:] / np.sqrt(np.arange(1, limit_n + 1))

# 2行×2列（上段：双子素数、下段：いとこ素数）のプロット
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# --- 上段: 双子素数 (p - q = 2, X(10)) ---
r_vals_twin = np.array([1.0 / abs(s_pq(q + 2, q)) for q in twin_q_all])
R_grid_tw = np.logspace(-5.3, -1.2, 55)
r0_tw = 1.0 / abs(s_pq(5, 3))
M_tw, Err_tw, Bnd_tw = [], [], []
for R in R_grid_tw:
    n_true = np.sum((r_vals_twin >= R) & (r_vals_twin <= r0_tw))
    X_eq = 1.0 / (np.sqrt(1.5) * R)
    m_exp = two_C2_exact * X_eq / (np.log(X_eq)**2) if X_eq > 3 else 0
    M_tw.append(m_exp)
    Err_tw.append(abs(n_true - m_exp))
    Bnd_tw.append(1.5 * ((R / r0_tw)**(-sigma_saddle)))

axes[0, 0].loglog(R_grid_tw, M_tw, label="Twin Main Term M(R) ~ R^(-1)", color="cyan", linewidth=2)
axes[0, 0].loglog(R_grid_tw, Bnd_tw, label=f"Saddle Bound ~ R^(-{sigma_saddle:.3f})", color="red", linestyle="--", linewidth=2)
axes[0, 0].loglog(R_grid_tw, Err_tw, label="Actual Error |E_2(R)|", color="lime", marker="o", markersize=3, alpha=0.85)
axes[0, 0].invert_xaxis()
axes[0, 0].set_title("Twin Primes (p-q=2): Error |E_2(R)| vs Saddle Bound")
axes[0, 0].set_xlabel("Threshold Distance R (R -> 0 to right)")
axes[0, 0].set_ylabel("Count / Magnitude")
axes[0, 0].grid(True, which="both", alpha=0.3)
axes[0, 0].legend(fontsize=8.5)

X_sh_tw = np.arange(1, limit_n - 2)
sum_tw = np.cumsum([lambda_f_10[n] * lambda_f_10[n + 2] for n in X_sh_tw])
axes[0, 1].plot(X_sh_tw, np.abs(sum_tw), label="|Shifted Sum (d=2)| |Σ λ_f(n)λ_f(n+2)|", color="orange", linewidth=1.2)
axes[0, 1].plot(X_sh_tw, 2.0 * (X_sh_tw**(0.5 + u_saddle)), label=f"Ramanujan + Saddle ~ X^{0.5 + u_saddle:.3f}", color="red", linestyle="--", linewidth=2)
axes[0, 1].set_title("Modular X(10) Form Shifted Sum (Parity Breaking)")
axes[0, 1].set_xlabel("Prime Scale X")
axes[0, 1].set_ylabel("Normalized Magnitude")
axes[0, 1].grid(True, alpha=0.3)
axes[0, 1].legend(fontsize=8.5)

# --- 下段: いとこ素数 (p - q = 4, X(7)×X(3)) ---
r_vals_cousin = np.array([1.0 / abs(s_pq(q + 4, q)) for q in cousin_q_all])
R_grid_co = np.logspace(-5.1, -1.0, 55)
r0_co = 1.0 / abs(s_pq(7, 3))
M_co, Err_co, Bnd_co = [], [], []
for R in R_grid_co:
    n_true = np.sum((r_vals_cousin >= R) & (r_vals_cousin <= r0_co))
    X_eq = np.sqrt(2.0) / R
    m_exp = two_C2_exact * X_eq / (np.log(X_eq)**2) if X_eq > 3 else 0
    M_co.append(m_exp)
    Err_co.append(abs(n_true - m_exp))
    Bnd_co.append(1.5 * ((R / r0_co)**(-sigma_saddle)))

axes[1, 0].loglog(R_grid_co, M_co, label="Cousin Main Term M(R) ~ R^(-1)", color="cyan", linewidth=2)
axes[1, 0].loglog(R_grid_co, Bnd_co, label=f"Saddle Bound ~ R^(-{sigma_saddle:.3f})", color="red", linestyle="--", linewidth=2)
axes[1, 0].loglog(R_grid_co, Err_co, label="Actual Error |E_4(R)|", color="lime", marker="o", markersize=3, alpha=0.85)
axes[1, 0].invert_xaxis()
axes[1, 0].set_title("Cousin Primes (p-q=4): Error |E_4(R)| vs Saddle Bound")
axes[1, 0].set_xlabel("Threshold Distance R (R -> 0 to right)")
axes[1, 0].set_ylabel("Count / Magnitude")
axes[1, 0].grid(True, which="both", alpha=0.3)
axes[1, 0].legend(fontsize=8.5)

X_sh_co = np.arange(1, limit_n - 4)
sum_co = np.cumsum([lambda_f_21[n] * lambda_f_21[n + 4] for n in X_sh_co])
axes[1, 1].plot(X_sh_co, np.abs(sum_co), label="|Shifted Sum (d=4)| |Σ λ_f(n)λ_f(n+4)|", color="orange", linewidth=1.2)
axes[1, 1].plot(X_sh_co, 2.0 * (X_sh_co**(0.5 + u_saddle)), label=f"Ramanujan + Saddle ~ X^{0.5 + u_saddle:.3f}", color="red", linestyle="--", linewidth=2)
axes[1, 1].set_title("Klein X(7)×X(3) Form Shifted Sum (Parity Breaking)")
axes[1, 1].set_xlabel("Prime Scale X")
axes[1, 1].set_ylabel("Normalized Magnitude")
axes[1, 1].grid(True, alpha=0.3)
axes[1, 1].legend(fontsize=8.5)

plt.tight_layout()
fig.savefig("img/twin_cousin_saddle_verification.svg", format="svg", bbox_inches="tight")
fig.savefig("img/twin_cousin_saddle_verification.png", format="png", dpi=200, bbox_inches="tight")
plt.close(fig)
print("図0-7（双子素数＋いとこ素数の4パネル版）を上書き保存しました！")
