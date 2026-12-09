import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange
from scipy.integrate import quad

# ==============================================================================
# 1. ファイル5のモジュラー局所重みスイッチ (Cn_unified) の定義
# ==============================================================================
def calc_Cn_unified(d, p_limit=100000):
    """
    差 d (偶数) に対する統一ハーディ・リトルウッド定数 (2 * C_d) の計算
    p | d の奇素数では結晶重み 1 + 1/(p-1)、それ以外ではカスプ重み 1 - 1/(p-1)^2 を適用
    """
    primes = list(primerange(3, p_limit + 1))
    prod = 1.0
    for p in primes:
        if d % p == 0:
            # 結晶重み (Crystalline weight)
            w = 1.0 + 1.0 / (p - 1.0)
        else:
            # カスプ重み (Cusp weight)
            w = 1.0 - 1.0 / ((p - 1.0) ** 2)
        prod *= w
    # 偶奇性因子 (p=2 の寄与 = 2) を掛けて 2 * C_d を返す
    return 2.0 * prod

# 最小いとこ素数 (7, 3) からのユニバーサル鞍点パラメータ
s_saddle = complex(2.5, np.sqrt(21.0) / 2.0)
u_saddle = (1.0 / s_saddle).real      # ~0.2173913
sigma_saddle = 1.0 - u_saddle         # ~0.7826087

# ==============================================================================
# 2. 素数データの生成と各差 d = [2, 4, 6, 10, 12, 30] での収束検証
# ==============================================================================
N_max = 1000000
primes = list(primerange(3, N_max + 35))
prime_set = set(primes)

d_list = [2, 4, 6, 10, 12, 30]
colors = ['cyan', 'lime', 'gold', 'magenta', 'orange', 'deepskyblue']

# 理論値の表示
print("=" * 80)
print("【モジュラー結晶重みスイッチによるポリニャック定数 (2*C_d = 2*Cn_unified)】")
print("=" * 80)
Cn_dict = {}
for d in d_list:
    cn_val = calc_Cn_unified(d, p_limit=200000)
    Cn_dict[d] = cn_val
    ratio = cn_val / Cn_dict[2]
    print(f"  差 d = {d:2d} : 2*C_d = {cn_val:.6f}  (双子素数比 ratio_transmission = {ratio:.4f})")
print("-" * 80)

# DOS積分 (対数積分 ∫_3^X dt / (log t)^2) の事前計算
X_grid = np.logspace(2.8, 6.0, 45)
li2_vals = np.array([quad(lambda t: 1.0 / (np.log(t) ** 2), 3.0, x)[0] for x in X_grid])

# ==============================================================================
# 3. 結果のプロット（左図: 定数収束、右図: ユニバーサル鞍点バウンドとの誤差比較）
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

for d, col in zip(d_list, colors):
    # 差 d を持つ素数ペア (q+d, q) の抽出
    pairs_q = np.array([q for q in primes if (q + d) in prime_set and q <= N_max])
    pi_d_actual = np.array([np.sum(pairs_q <= x) for x in X_grid])
    
    # 実測個数 / DOS積分値 -> 理論値 2*C_d への収束を確認
    empirical_const = pi_d_actual / li2_vals
    
    ax1.semilogx(X_grid, empirical_const, label=f'd={d} (Theory: {Cn_dict[d]:.3f})', color=col, marker='o', markersize=2.5, linewidth=1.5)
    ax1.axhline(Cn_dict[d], color=col, linestyle='--', alpha=0.6, linewidth=1.2)
    
    # 右図用: レムニスケート距離 R と実測誤差 |E_d(R)| の計算
    # s_pq(q+d, q) = (2q+d)/d + i*sqrt(q(q+d)/d) ~ 2q/d + i*q/sqrt(d)
    # |s_pq| ~ q * sqrt(4/d^2 + 1/d) => r ~ 1 / (q * sqrt(4/d^2 + 1/d))
    scale_factor = np.sqrt(4.0 / (d**2) + 1.0 / d)
    R_grid = 1.0 / (X_grid * scale_factor)
    
    expected_count = Cn_dict[d] * li2_vals
    err_abs = np.abs(pi_d_actual - expected_count)
    
    ax2.loglog(R_grid, err_abs, label=f'|E_{d}(R)| (d={d})', color=col, marker='.', markersize=4, alpha=0.85, linewidth=1.2)

# 右図にユニバーサル鞍点バウンド R^(-sigma_saddle) と双子素数主要項を描画
R_ref = np.logspace(-6.2, -2.5, 50)
saddle_universal_bound = 2.5 * ((R_ref / R_ref[-1]) ** (-sigma_saddle))
main_term_ref = Cn_dict[2] * (1.0 / (R_ref * np.sqrt(1.5))) / (np.log(1.0 / R_ref)**2)

ax2.loglog(R_ref, main_term_ref, color='white', linestyle='-', linewidth=2, label='Min Main Term M_2(R) ~ R^(-1)')
ax2.loglog(R_ref, saddle_universal_bound, color='red', linestyle='--', linewidth=2.5, label=f'Universal Saddle Bound ~ R^(-{sigma_saddle:.3f})')
ax2.invert_xaxis()

# 左図装飾
ax1.set_title('Unified Convergence of Polignac Constants (d = 2, 4, 6, 10, 12, 30)')
ax1.set_xlabel('Prime Scale X (log scale)')
ax1.set_ylabel('Empirical Ratio π_d(X) / ∫ dt/(log t)^2')
ax1.set_ylim(1.1, 3.8)
ax1.grid(True, which="both", ls="-", alpha=0.3)
ax1.legend(loc='upper right', fontsize=9)

# 右図装飾
ax2.set_title('Universal Saddle Point Bound vs Actual Errors |E_d(R)|')
ax2.set_xlabel('Threshold Distance R (log scale, R -> 0 to right)')
ax2.set_ylabel('Error Magnitude |E_d(R)| (log scale)')
ax2.grid(True, which="both", ls="-", alpha=0.3)
ax2.legend(loc='upper left', fontsize=9)

plt.tight_layout()
plt.show()
