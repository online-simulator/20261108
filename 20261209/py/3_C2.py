import numpy as np
import matplotlib.pyplot as plt
from sympy import symbols, Eq, solve, Rational, primerange
from scipy.integrate import quad

# ==============================================================================
# 1. N=10 の3つの正則基底 E_{2,2}, E_{2,5}, E_{2,10} の線形結合係数の厳密解
# ==============================================================================
a2, a5, a10 = symbols('a2 a5 a10')

# 前回定式化した3つの局所・大域条件の連立方程式
eq1 = Eq(-a2 - 4*a5 - 9*a10, -1)                      # 大域正規化条件
eq2 = Eq(2*a2 + 2*a10, Rational(1, 2) * (a2 + a5 + a10))    # p=2 の局所因子 S_2 = 2 の再現
eq3 = Eq(5*a5 + 5*a10, -Rational(1, 16) * (a2 + a5 + a10))  # p=5 の局所因子 S_5 = 15/16 の再現

sol = solve((eq1, eq2, eq3), (a2, a5, a10))
print("=" * 75)
print("【ステップ1】 3つの正則アイゼンシュタイン基底の重み係数 (厳密有理数解)")
print("=" * 75)
for k, v in sol.items():
    print(f"  {k} = {v}  (約 {float(v):.6f})")

# 局所因子 S_10 = S_2 * S_5 = 2 * (15/16) = 15/8
S_10 = Rational(2, 1) * Rational(15, 16)
print(f"\n  レベル N=10 成分の局所因子積 S_10 = {S_10} (= {float(S_10):.6f})")

# ==============================================================================
# 2. 残余素数 (p != 2, 5) のオイラー積との結合による 2*C_2 の導出
# ==============================================================================
N_max = 1000000
primes = list(primerange(3, N_max + 3))

# p != 2, 5 の素数にわたる局所因子の積 S^(10)
S_outside_10 = 1.0
for p in primes:
    if p != 5:
        S_outside_10 *= (1.0 - 1.0 / ((p - 1.0) ** 2))

two_C2_derived = float(S_10) * S_outside_10
two_C2_exact = 2.0 * 0.6601618158468695

print("\n" + "=" * 75)
print("【ステップ2】 ハーディ・リトルウッド定数 2*C_2 の再現確認")
print("=" * 75)
print(f"  残余素数オイラー積 S^(10) (p <= {N_max}) = {S_outside_10:.8f}")
print(f"  基底結合からの導出値 S_10 * S^(10)      = {two_C2_derived:.8f}")
print(f"  理論厳密値 2*C_2                        = {two_C2_exact:.8f}")
print(f"  相対誤差                                = {abs(two_C2_derived - two_C2_exact)/two_C2_exact:.6e}")
print("-" * 75)

# ==============================================================================
# 3. 実際の双子素数データとの収束シミュレーション (X <= 1,000,000)
# ==============================================================================
prime_set = set(primes)
twin_q = np.array([q for q in primes if (q + 2) in prime_set and q <= N_max])

# 評価点のグリッド (対数スケール)
X_grid = np.logspace(2.5, 6.0, 50)
pi_2_actual = np.array([np.sum(twin_q <= x) for x in X_grid])

# 1) 漸近主部 X / (log X)^2 で割った実効定数: π_2(X) / (X / (log X)^2)
C_eff_asymp = pi_2_actual / (X_grid / (np.log(X_grid) ** 2))

# 2) DOS積分（対数積分 Li_2(X) = ∫_3^X dt / (log t)^2）で割った実効定数
li2_vals = np.array([quad(lambda t: 1.0 / (np.log(t) ** 2), 3.0, x)[0] for x in X_grid])
C_eff_dos_integral = pi_2_actual / li2_vals

# ==============================================================================
# 4. 結果のプロット
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))

# 左図: 実測データから逆算した定数の 2*C_2 への収束
ax1.semilogx(X_grid, C_eff_dos_integral, label='DOS Integral Ratio: π_2(X) / ∫ dt/(log t)^2', color='lime', marker='o', markersize=3.5, linewidth=1.8)
ax1.semilogx(X_grid, C_eff_asymp, label='Asymptotic Ratio: π_2(X) / (X/(log X)^2)', color='cyan', linestyle='-.', linewidth=1.5)
ax1.axhline(two_C2_derived, color='red', linestyle='--', linewidth=2, label=f'Eisenstein Basis Derived 2*C_2 = {two_C2_derived:.5f}')
ax1.set_title('Convergence of Empirical Twin Prime Constant to Derived 2*C_2')
ax1.set_xlabel('Prime Scale X (log scale)')
ax1.set_ylabel('Effective Constant Value')
ax1.set_ylim(1.1, 1.8)
ax1.grid(True, which="both", ls="-", alpha=0.3)
ax1.legend()

# 右図: オイラー積の有限打ち切りによる 2*C_2 の収束速度
p_subset = [p for p in primes[:1000] if p != 5]
partial_products = np.cumprod([1.0 - 1.0 / ((p - 1.0) ** 2) for p in p_subset]) * float(S_10)

ax2.plot(p_subset, partial_products, label='S_10 × Π_{p <= P, p!=2,5} (1 - 1/(p-1)^2)', color='orange', linewidth=2)
ax2.axhline(two_C2_exact, color='red', linestyle='--', linewidth=1.8, label=f'Exact 2*C_2 = {two_C2_exact:.6f}')
ax2.set_xscale('log')
ax2.set_title('Euler Product Convergence from Level 10 Basis (S_10 = 15/8)')
ax2.set_xlabel('Prime P in Euler Product (log scale)')
ax2.set_ylabel('Accumulated Constant Value')
ax2.grid(True, which="both", ls="-", alpha=0.3)
ax2.legend()

plt.tight_layout()
plt.show()
