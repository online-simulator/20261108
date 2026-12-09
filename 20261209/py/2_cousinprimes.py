import numpy as np
import matplotlib.pyplot as plt
from sympy import primerange

# 1. 最小いとこ素数 (7, 3) からの鞍点導出
def s_pq(p, q):
    d = p - q
    return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)  # 2.5 + 2.29128784747792j
s_saddle_inv = 1.0 / s_saddle
u_saddle = s_saddle_inv.real      # ~0.2173913
sigma_saddle = 1.0 - u_saddle     # ~0.7826087
C_cousin = 2.0 * 0.6601618158468695

# 2. 素数といとこ素数 (p = q + 4) の生成
N_max = 200000
primes = list(primerange(3, N_max + 5))
prime_set = set(primes)
cousin_primes_q = [q for q in primes if (q + 4) in prime_set and q <= N_max]

r_values = np.array([1.0 / abs(s_pq(q + 4, q)) for q in cousin_primes_q])

# 3. 連続DOSの積分（主要項 M(R)）と真の個数 N_true(R) の比較
R_grid = np.logspace(-5.1, -1.0, 60)
N_true_list = []
M_expected_list = []
Error_abs_list = []
Saddle_bound_list = []

r0 = 1.0 / abs(s_pq(7, 3))

for R in R_grid:
    n_true = np.sum((r_values >= R) & (r_values <= r0))
    X_equiv = np.sqrt(2.0) / R
    m_exp = C_cousin * X_equiv / (np.log(X_equiv)**2) if X_equiv > 3 else 0
    
    err = abs(n_true - m_exp)
    bound = 1.5 * ((R / r0) ** (-sigma_saddle))
    
    N_true_list.append(n_true)
    M_expected_list.append(m_exp)
    Error_abs_list.append(err)
    Saddle_bound_list.append(bound)

# 4. 正確なイータ積のフーリエ係数計算（後ろ向きループによる厳密な多項式展開）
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
# レベル10: [1, 2, 5, 10] または レベル21 (X(7)×X(3)): [1, 3, 7, 21]
a_f = eta_product_coeffs_exact([1, 3, 7, 21], limit_n)

# 重み k=2 の正規化係数: λ_f(n) = a_f(n) / sqrt(n)
n_idx = np.arange(1, limit_n + 1)
lambda_f = np.zeros(limit_n + 1)
lambda_f[1:] = a_f[1:] / np.sqrt(n_idx)

# いとこ素数 (差 4) に対応する正規化シフト畳み込み和: Σ_{n <= X} λ_f(n) * λ_f(n+4)
X_shift = np.arange(1, limit_n - 4)
norm_shift_sum = np.cumsum([lambda_f[n] * lambda_f[n + 4] for n in X_shift])

# ラマヌジャン + 鞍点バウンド: O(X^(0.5 + u_saddle)) = O(X^0.717)
ramanujan_saddle_bound = 2.0 * (X_shift ** (0.5 + u_saddle))

# 5. 結果のプロット
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

ax1.loglog(R_grid, M_expected_list, label='Cousin Main Term M(R) ~ R^(-1)', color='cyan', linewidth=2)
ax1.loglog(R_grid, Saddle_bound_list, label=f'Saddle Bound ~ R^(-{sigma_saddle:.3f})', color='red', linestyle='--', linewidth=2)
ax1.loglog(R_grid, Error_abs_list, label='Actual Error |E(R)| = |N_true - M(R)|', color='lime', marker='o', markersize=3, alpha=0.8)
ax1.invert_xaxis()
ax1.set_title('Cousin Primes (p-q=4): Error |E(R)| vs Saddle Bound')
ax1.set_xlabel('Threshold Distance R (log scale, R -> 0 to right)')
ax1.set_ylabel('Count / Magnitude (log scale)')
ax1.grid(True, which="both", ls="-", alpha=0.3)
ax1.legend()

ax2.plot(X_shift, np.abs(norm_shift_sum), label='|Shifted Sum (d=4)| |Σ λ_f(n)λ_f(n+4)|', color='orange', linewidth=1.2)
ax2.plot(X_shift, ramanujan_saddle_bound, label=f'Ramanujan + Saddle Bound ~ X^{0.5 + u_saddle:.3f}', color='red', linestyle='--', linewidth=2)
ax2.set_title('Klein X(7)×X(3) Modular Form Shifted Sum (Exact)')
ax2.set_xlabel('Prime Scale X')
ax2.set_ylabel('Normalized Magnitude')
ax2.grid(True, alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.show()
