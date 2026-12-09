import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange
from scipy.integrate import quad

# ==============================================================================
# 1. ゴールドバッハ双対パラメータと対称な2つの楕円点鞍点 (ρ, -ρ_bar)
# ==============================================================================
def s_pq_goldbach_norm(p, q):
    """
    正規化されたゴールドバッハ複素写像: X = (p-q)/(p+q), Y = 2*sqrt(pq)/(p+q)
    順序付きペア (p, q) と (q, p) により上半円全体 (X ∈ [-1, 1], Y > 0) を張る
    """
    S = p + q
    return complex((p - q) / S, 2.0 * np.sqrt(p * q) / S)

# 対称な2つのユニバーサル鞍点: モジュラー楕円点 ρ = e^(iπ/3) と e^(2iπ/3)
rho_saddle_right = complex(0.5, np.sqrt(3.0) / 2.0)
rho_saddle_left = complex(-0.5, np.sqrt(3.0) / 2.0)

# ==============================================================================
# 2. モジュラー結晶重みスイッチによるゴールドバッハ特異級数 2*C_GB(2N)
# ==============================================================================
def calc_goldbach_singular_series(two_N, primes_odd):
    N = two_N // 2
    prod = 1.0
    for p in primes_odd:
        if N % p == 0:
            prod *= (1.0 + 1.0 / (p - 1.0))
        else:
            prod *= (1.0 - 1.0 / ((p - 1.0) ** 2))
    return 2.0 * prod

MAX_2N = 100000
primes_all = list(primerange(3, MAX_2N))
prime_set = set(primes_all)
primes_for_prod = list(primerange(3, 50000))

# ==============================================================================
# 3. 左図用データ: 上半円全体 X^2 + Y^2 = 1 (Y > 0) 上の順序付きペア軌道
# ==============================================================================
sample_2N_list = (100, 1000, 10000)
circle_points = {}

for two_N in sample_2N_list:
    pts = []
    # 順序付きペア (p, q) をすべて収集 (q <= two_N - 3)
    for q in primes_all:
        if q > two_N - 3:
            break
        p = two_N - q
        if p in prime_set:
            pts.append(s_pq_goldbach_norm(p, q))
    circle_points[two_N] = np.array(pts)

# ==============================================================================
# 4. 右図用データ: 順序付きゴールドバッハ分割数 R_2(2N) vs 結晶重み理論値 2*C_GB(2N)
# ==============================================================================
even_range = np.arange(40000, 40062, 2)
empirical_ordered_ratios = []
theoretical_2C_GB = []

for two_N in even_range:
    # 順序付きゴールドバッハ分割数 R_2(2N) (p + q = 2N を満たすすべての奇素数ペア数)
    r2_count = sum(1 for q in primes_all if q <= two_N - 3 and (two_N - q) in prime_set)
    
    # DOS積分による基準スケール: ∫_3^{2N} dt / (log t)^2
    dos_integral, _ = quad(lambda t: 1.0 / (np.log(t) ** 2), 3.0, float(two_N))
    
    empirical_ordered_ratios.append(r2_count / dos_integral)
    theoretical_2C_GB.append(calc_goldbach_singular_series(two_N, primes_for_prod))

# ==============================================================================
# 5. 結果のプロット
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# 左図: 上半円全体 (0 <= θ <= π) のコンパクト軌道と対称鞍点
theta = np.linspace(0, np.pi, 400)
ax1.plot(np.cos(theta), np.sin(theta), color='gray', linestyle='--', linewidth=1.5, label='Upper Semicircle X^2 + Y^2 = 1')

colors_circle = ('cyan', 'lime', 'orange')
sizes_circle = (35, 18, 8)
for two_N, col, sz in zip(sample_2N_list, colors_circle, sizes_circle):
    pts = circle_points[two_N]
    ax1.scatter(pts.real, pts.imag, color=col, s=sz, alpha=0.8, label=f'2N = {two_N} ({len(pts)} ordered pairs)')

# 対称な2つの楕円点鞍点と対称中心 (0, 1) をプロット
ax1.scatter((rho_saddle_right.real, rho_saddle_left.real),
            (rho_saddle_right.imag, rho_saddle_left.imag),
            color='red', s=140, marker='*', zorder=10, label='Elliptic Saddles ±0.5 + i√3/2')
ax1.scatter((0.0,), (1.0,), color='magenta', s=90, marker='D', zorder=10, label='Symmetric Center (p=q=N)')

ax1.set_title('Goldbach Ordered Pairs: Symmetric Orbit on Upper Semicircle')
ax1.set_xlabel('Real Part X = (p - q) / 2N')
ax1.set_ylabel('Imaginary Part Y = 2√(pq) / 2N')
ax1.set_xlim(-1.08, 1.08)
ax1.set_ylim(0.0, 1.15)
ax1.set_aspect('equal')
ax1.grid(True, alpha=0.3)
ax1.legend(loc='lower center', fontsize=8.5)

# 右図: 順序付き分割数 R_2(2N) と結晶重み理論値 2*C_GB(2N) の完全一致
ax2.plot(even_range, theoretical_2C_GB, color='red', linestyle='--', marker='s', markersize=5, linewidth=1.8, label='Modular Crystal Weight Theory 2*C_GB(2N)')
ax2.plot(even_range, empirical_ordered_ratios, color='lime', linestyle='-', marker='o', markersize=5, linewidth=1.8, label='Empirical Ordered Ratio R_2(2N) / ∫ dt/(log t)^2')

mult30_targets = (40020, 40050)
for mult30 in mult30_targets:
    ax2.axvline(mult30, color='gold', linestyle=':', alpha=0.8)
    ax2.text(mult30 + 0.5, 3.65, f'2N={mult30}\n(30k peak)', color='goldenrod', fontsize=8.5, fontweight='bold')

ax2.set_title('Goldbach Singular Series: Ordered R_2(2N) vs Crystal Weight')
ax2.set_xlabel('Even Integer 2N (40000 to 40060)')
ax2.set_ylabel('Normalized Goldbach Density')
ax2.grid(True, alpha=0.3)
ax2.legend(loc='upper right', fontsize=9)

plt.tight_layout()
plt.show()
