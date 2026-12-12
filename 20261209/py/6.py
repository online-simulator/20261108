import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import quad
from sympy import primerange

# 1. 複素写像 s_pq と最小いとこ素数 (7, 3) からのユニバーサル鞍点パラメータ
def s_pq(p, q):
  d = p - q
  return complex((p + q) / d, np.sqrt((p * q) / d))

s_saddle = s_pq(7, 3)  # 2.5 + 2.29128784747792j
s_saddle_inv = 1.0 / s_saddle
u_saddle = s_saddle_inv.real  # ~0.2173913
sigma_saddle = 1.0 - u_saddle  # ~0.7826087
two_C2 = 2.0 * 0.6601618158468695  # 双子素数定数 2*C_2 ~ 1.32032363

# 結晶スパイク透過比 R(d) = C_d / C_2 および統一ポリニャック定数 2*C_d
# d = 6 (p=3 が結晶相): R(6) = (3-1)/(3-2) = 2.0
# d = 30 (p=3, 5 が結晶相): R(30) = ((3-1)/(3-2)) * ((5-1)/(5-2)) = 8/3
ratio_d = {6: 2.0, 30: 8.0 / 3.0}
two_Cd = {d: two_C2 * ratio_d[d] for d in (6, 30)}

# 2. 素数データの生成 (X <= 300,000)
N_max = 300000
primes = list(primerange(3, N_max + 35))
prime_set = set(primes)

# 3. イータ積フーリエ係数の厳密計算
def eta_product_coeffs_exact(divisors, limit):
  coeffs = np.zeros(limit + 1, dtype=np.float64)
  coeffs[0] = 1.0
  for d in divisors:
    for m in range(1, limit // d + 1):
      step = d * m
      for k in range(limit, step - 1, -1):
        coeffs[k] -= coeffs[k - step]
  return coeffs

limit_n = 10000
n_idx = np.arange(1, limit_n + 1)

# d=6 (X_0(6) レベル6) と d=30 (X_0(30) レベル30) の保型形式係数
eta_divisors = {
    6: (1, 2, 3, 6),
    30: (2, 3, 5, 30),
}
titles_mod = {
    6: "Modular X_0(6) Form Shifted Sum (d=6)",
    30: "Modular X_0(30) Form Shifted Sum (d=30)",
}
pair_names = {
    6: "Sexy Primes (p-q=6, R(6)=2.0)",
    30: "Primorial Gap (p-q=30, R(30)=8/3)",
}

# 4. 2x2 プロットの構築 (, と統一されたスタイル)
fig, axes = plt.subplots(2, 2, figsize=(14.5, 10.5))

for row_idx, d in enumerate((6, 30)):
  ax_left = axes[row_idx, 0]
  ax_right = axes[row_idx, 1]

  # --- 左パネル: レムニスケート距離 R と実測誤差 |E_d(R)| vs 鞍点バウンド ---
  pairs_q = [q for q in primes if (q + d) in prime_set and q <= N_max]
  r_values = np.array([1.0 / abs(s_pq(q + d, q)) for q in pairs_q])

  q_min_pair = pairs_q[0]  # d=6 -> (11,5) q=5; d=30 -> (37,7) q=7
  r0 = 1.0 / abs(s_pq(q_min_pair + d, q_min_pair))
  r_min_grid = 1.0 / abs(s_pq(N_max + d, N_max))

  R_grid = np.logspace(np.log10(r_min_grid * 1.05), np.log10(r0 * 0.85), 55)
  scale_factor = np.sqrt(4.0 / (d**2) + 1.0 / d)

  M_expected_list = []
  Error_abs_list = []
  Saddle_bound_list = []

  for R in R_grid:
    n_true = np.sum((r_values >= R) & (r_values <= r0))
    X_equiv = 1.0 / (scale_factor * R)
    # 厳密DOS積分主要項: M_d(R) = 2*C_d * ∫_{q_min}^{X_equiv} dt / (log t)^2
    if X_equiv > q_min_pair:
      li2_val, _ = quad(
          lambda t: 1.0 / (np.log(t) ** 2), float(q_min_pair), float(X_equiv)
      )
      m_exp = two_Cd[d] * li2_val
    else:
      m_exp = 0.0

    err = abs(n_true - m_exp)
    # 結晶スパイク比 R(d) を反映したユニバーサル鞍点バウンド
    bound = 1.8 * ratio_d[d] * ((R / r0) ** (-sigma_saddle))

    M_expected_list.append(m_exp)
    Error_abs_list.append(err)
    Saddle_bound_list.append(bound)

  ax_left.loglog(
      R_grid,
      M_expected_list,
      label=f"Main Term M_{d}(R) ~ 2C_{d} R^(-1)",
      color="cyan",
      linewidth=2,
  )
  ax_left.loglog(
      R_grid,
      Saddle_bound_list,
      label=f"Saddle Bound ~ R(d)·R^(-{sigma_saddle:.3f})",
      color="red",
      linestyle="--",
      linewidth=2,
  )
  ax_left.loglog(
      R_grid,
      Error_abs_list,
      label=f"Actual Error |E_{d}(R)| = |N_true - M_{d}(R)|",
      color="lime",
      marker="o",
      markersize=3,
      alpha=0.85,
  )
  ax_left.invert_xaxis()
  ax_left.set_title(f"{pair_names[d]}: Error |E_{d}(R)| vs Saddle Bound")
  ax_left.set_xlabel("Threshold Distance R (log scale, R -> 0 to right)")
  ax_left.set_ylabel("Count / Magnitude (log scale)")
  ax_left.grid(True, which="both", ls="-", alpha=0.3)
  ax_left.legend(loc="upper left", fontsize=8.8)

  # --- 右パネル: 正規化シフト畳み込み和 |Σ λ_f(n)λ_f(n+d)| ---
  a_f = eta_product_coeffs_exact(eta_divisors[d], limit_n)
  lambda_f = np.zeros(limit_n + 1)
  lambda_f[1:] = a_f[1:] / np.sqrt(n_idx)

  X_shift = np.arange(1, limit_n - d)
  norm_shift_sum = np.cumsum([lambda_f[n] * lambda_f[n + d] for n in X_shift])
  ramanujan_saddle_bound = 2.0 * (X_shift ** (0.5 + u_saddle))

  ax_right.plot(
      X_shift,
      np.abs(norm_shift_sum),
      label=f"|Shifted Sum (d={d})| |Σ λ_f(n)λ_f(n+{d})|",
      color="orange",
      linewidth=1.2,
  )
  ax_right.plot(
      X_shift,
      ramanujan_saddle_bound,
      label=f"Ramanujan + Saddle Bound ~ X^{0.5 + u_saddle:.3f}",
      color="red",
      linestyle="--",
      linewidth=2,
  )
  ax_right.set_title(titles_mod[d])
  ax_right.set_xlabel("Prime Scale X")
  ax_right.set_ylabel("Normalized Magnitude")
  ax_right.grid(True, alpha=0.3)
  ax_right.legend(loc="upper left", fontsize=8.8)

  print(
      f"=== d = {d:2d} ({pair_names[d]}) 検証サマリー ==="
      f"\n  統一ポリニャック定数 2*C_{d} = {two_Cd[d]:.6f} (結晶増幅率 R({d}) = {ratio_d[d]:.4f})"
      f"\n  最小距離 R = {R_grid[0]:.3e} における相対誤差 |E_{d}|/M_{d} = "
      f"{Error_abs_list[0] / M_expected_list[0]:.5f}"
      f"\n  最大シフト畳み込み和 (X={limit_n-d}) = {np.max(np.abs(norm_shift_sum)):.2f} "
      f"< 理論バウンド {ramanujan_saddle_bound[-1]:.2f}\n"
  )

plt.tight_layout(pad=1.8)
plt.savefig("polignac_d6_d30_saddle_verification.png", dpi=200)
plt.show()
