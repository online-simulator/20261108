import os
import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange
from scipy.integrate import quad

os.makedirs("img", exist_ok=True)
plt.style.use("dark_background")
plt.rcParams["axes.edgecolor"] = "#555555"
plt.rcParams["grid.color"] = "#333333"

# ==============================================================================
# 1. モジュラー結晶重みスイッチによるゴールドバッハ特異級数 2*C_GB(2N)
# ==============================================================================
def calc_goldbach_singular(two_N, ps_odd):
    N = two_N // 2
    prod = 1.0
    for p in ps_odd:
        if N % p == 0:
            prod *= (1.0 + 1.0 / (p - 1.0))
        else:
            prod *= (1.0 - 1.0 / ((p - 1.0) ** 2))
    return 2.0 * prod

# 楕円点鞍点指数 σ_GB = 0.75 (ρ_± = ±0.5 + i*sqrt(3)/2)
sigma_GB = 0.75

# ==============================================================================
# 2. 素数生成と対数スケールグリッド上での誤差評価 (2N = 100 〜 200,000)
# ==============================================================================
MAX_2N = 200000
primes_all = list(primerange(3, MAX_2N))
prime_set = set(primes_all)
ps_for_prod = list(primerange(3, 40000))

# 対数スケールで均等に偶数 2N をサンプリング
raw_grid = np.logspace(2.0, np.log10(MAX_2N), 65)
even_grid = np.unique(np.round(raw_grid / 2.0) * 2).astype(int)
even_grid = even_grid[even_grid >= 100]

M_GB_list = []
R2_actual_list = []
Err_GB_list = []
Elliptic_bound_list = []
Ratio_err_main_list = []

for two_N in even_grid:
    # 1) 実際の順序付き分割数 R_2(2N)
    r2_cnt = sum(1 for q in primes_all if q <= two_N - 3 and (two_N - q) in prime_set)
    
    # 2) 主要項 M_GB(2N) = 2*C_GB(2N) * ∫_3^{2N} dt / (log t)^2
    c_gb = calc_goldbach_singular(two_N, ps_for_prod)
    dos_int, _ = quad(lambda t: 1.0 / (np.log(t) ** 2), 3.0, float(two_N))
    m_gb = c_gb * dos_int
    
    # 3) 絶対誤差 |E_GB(2N)| = |R_2(2N) - M_GB(2N)|
    err_gb = abs(r2_cnt - m_gb)
    
    # 4) 楕円点鞍点バウンド O((2N)^0.75) (初期スケール正規化)
    bound_gb = 0.25 * (float(two_N) ** sigma_GB)
    
    R2_actual_list.append(r2_cnt)
    M_GB_list.append(m_gb)
    Err_GB_list.append(err_gb)
    Elliptic_bound_list.append(bound_gb)
    Ratio_err_main_list.append(err_gb / m_gb)

# ==============================================================================
# 3. 結果のプロット（左図: 絶対誤差 vs 楕円点バウンド、右図: 相対誤差の 0 収束）
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# 左図: 両対数プロットでの主要項・楕円点鞍点バウンド・実測誤差の比較
ax1.loglog(even_grid, M_GB_list, color="cyan", linewidth=2.0, label="Main Term M_GB(2N) ~ 2N / (log 2N)^2")
ax1.loglog(even_grid, Elliptic_bound_list, color="red", linestyle="--", linewidth=2.2, label="Elliptic Saddle Bound ~ (2N)^0.75")
ax1.loglog(even_grid, Err_GB_list, color="lime", marker="o", markersize=3.5, linewidth=1.3, alpha=0.85, label="Actual Error |E_GB(2N)| = |R_2(2N) - M_GB(2N)|")

ax1.set_title("Goldbach Conjecture: Error |E_GB(2N)| vs Elliptic Saddle Bound")
ax1.set_xlabel("Even Integer 2N (log scale)")
ax1.set_ylabel("Count / Error Magnitude (log scale)")
ax1.grid(True, which="both", alpha=0.3)
ax1.legend(loc="upper left", fontsize=8.5)

# 右図: 相対誤差比 |E_GB(2N)| / M_GB(2N) の 0 への収束と理論包絡線 O((2N)^-0.25 (log 2N)^2)
theo_rel_envelope = 0.25 * (even_grid ** (sigma_GB - 1.0)) * (np.log(even_grid) ** 2) / (2.0 * 0.66016)

ax2.loglog(even_grid, theo_rel_envelope, color="red", linestyle="--", linewidth=2.0, label="Saddle Ratio Envelope ~ (2N)^(-0.25) (log 2N)^2")
ax2.loglog(even_grid, Ratio_err_main_list, color="orange", marker="s", markersize=3.5, linewidth=1.3, alpha=0.85, label="Relative Error |E_GB(2N)| / M_GB(2N) -> 0")

ax2.set_title("Convergence of Relative Error |E_GB(2N)| / M_GB(2N) -> 0")
ax2.set_xlabel("Even Integer 2N (log scale)")
ax2.set_ylabel("Relative Error Ratio (log scale)")
ax2.grid(True, which="both", alpha=0.3)
ax2.legend(loc="upper right", fontsize=8.5)

plt.tight_layout()
fig.savefig("img/goldbach_error_saddle_verification.svg", format="svg", bbox_inches="tight")
fig.savefig("img/goldbach_error_saddle_verification.png", format="png", dpi=200, bbox_inches="tight")
plt.show()
print("Saved: img/goldbach_error_saddle_verification.svg & .png")
