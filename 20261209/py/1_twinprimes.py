import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange

# 1. 複素写像 s_pq の定義と、最小いとこ素数 (7, 3) からのユニバーサル鞍点導出
def s_pq(p, q):
    d = p - q
    return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)  # 2.5 + 2.29128784747792j
s_saddle_inv = 1.0 / s_saddle
u_saddle = s_saddle_inv.real      # ~0.2173913
sigma_saddle = 1.0 - u_saddle     # ~0.7826087
C_twin = 2.0 * 0.6601618158468695 # 双子素数のハーディ・リトルウッド定数 (2 * C_2)

# 2. 素数と双子素数 (p = q + 2) の生成
N_max = 200000
primes = list(primerange(3, N_max + 3))
prime_set = set(primes)
twin_primes_q = [q for q in primes if (q + 2) in prime_set and q <= N_max]

# 各双子素数ペアに対する原点からの距離 r = 1 / |s_pq(q+2, q)|
r_values = np.array([1.0 / abs(s_pq(q + 2, q)) for q in twin_primes_q])

# 3. 連続DOSの積分（主要項 M(R)）と真の個数 N_true(R) の比較
# s_pq(q+2, q) ~ q + i*(q/sqrt(2)) => |s_pq| ~ sqrt(1.5) * q
# よって r ~ 1 / (sqrt(1.5) * q) <=> X_equiv ~ 1 / (sqrt(1.5) * R)
R_grid = np.logspace(-5.3, -1.2, 60)
N_true_list = []
M_expected_list = []
Error_abs_list = []
Saddle_bound_list = []

r0 = 1.0 / abs(s_pq(5, 3))  # 最小双子素数 (5, 3) の初期点 r0 ~ 0.20628

for R in R_grid:
    n_true = np.sum((r_values >= R) & (r_values <= r0))
    X_equiv = 1.0 / (np.sqrt(1.5) * R)
    m_exp = C_twin * X_equiv / (np.log(X_equiv)**2) if X_equiv > 3 else 0
    
    err = abs(n_true - m_exp)
    bound = 1.5 * ((R / r0) ** (-sigma_saddle))
    
    N_true_list.append(n_true)
    M_expected_list.append(m_exp)
    Error_abs_list.append(err)
    Saddle_bound_list.append(bound)

# 4. モジュラー曲線 X(10) に対応する重み2の保型形式のフーリエ係数計算
def eta_product_coeffs_exact(divisors, limit):
    coeffs = np.zeros(limit + 1, dtype=np.float64)
    coeffs[0] = 1.0
    for d in divisors:
        for m in range(1, limit // d + 1):
            step = d * m
            # 後ろから更新することで (1 - q^step) を厳密に掛ける
            for k in range(limit, step - 1, -1):
                coeffs[k] -= coeffs[k - step]
    return coeffs

limit_n = 10000
# モジュラー曲線 X(10) レベル10: η(τ)η(2τ)η(5τ)η(10τ)
a_f = eta_product_coeffs_exact([1, 2, 5, 10], limit_n)

# 重み k=2 の正規化係数: λ_f(n) = a_f(n) / sqrt(n)
n_idx = np.arange(1, limit_n + 1)
lambda_f = np.zeros(limit_n + 1)
lambda_f[1:] = a_f[1:] / np.sqrt(n_idx)

# 双子素数 (差 2) に対応する正規化シフト畳み込み和: Σ_{n <= X} λ_f(n) * λ_f(n+2)
X_shift = np.arange(1, limit_n - 2)
norm_shift_sum = np.cumsum([lambda_f[n] * lambda_f[n + 2] for n in X_shift])

# ラマヌジャン + 鞍点バウンド: O(X^(0.5 + u_saddle)) = O(X^0.717)
ramanujan_saddle_bound = 2.0 * (X_shift ** (0.5 + u_saddle))

# 5. 結果のプロット（いとこ素数版と全く同じレイアウト・配色で統一）
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

# 左図: 双子素数の主要項 M(R), 鞍点バウンド, 実測誤差 |E(R)|
ax1.loglog(R_grid, M_expected_list, label='Twin Main Term M(R) ~ R^(-1)', color='cyan', linewidth=2)
ax1.loglog(R_grid, Saddle_bound_list, label=f'Saddle Bound ~ R^(-{sigma_saddle:.3f})', color='red', linestyle='--', linewidth=2)
ax1.loglog(R_grid, Error_abs_list, label='Actual Error |E(R)| = |N_true - M(R)|', color='lime', marker='o', markersize=3, alpha=0.8)
ax1.invert_xaxis()
ax1.set_title('Twin Primes (p-q=2): Error |E(R)| vs Saddle Bound')
ax1.set_xlabel('Threshold Distance R (log scale, R -> 0 to right)')
ax1.set_ylabel('Count / Magnitude (log scale)')
ax1.grid(True, which="both", ls="-", alpha=0.3)
ax1.legend()

# 右図: モジュラー曲線 X(10) 保型形式のシフト畳み込み和 (差 2)
ax2.plot(X_shift, np.abs(norm_shift_sum), label='|Shifted Sum (d=2)| |Σ λ_f(n)λ_f(n+2)|', color='orange', linewidth=1.2)
ax2.plot(X_shift, ramanujan_saddle_bound, label=f'Ramanujan + Saddle Bound ~ X^{0.5 + u_saddle:.3f}', color='red', linestyle='--', linewidth=2)
ax2.set_title('Modular X(10) Form Shifted Sum (Exact)')
ax2.set_xlabel('Prime Scale X')
ax2.set_ylabel('Normalized Magnitude')
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.show()
