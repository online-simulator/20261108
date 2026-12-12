import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def simulate_base_n_collatz(n0, N, M, max_steps=1000):
  """
    一般化 N 進法コラッツ写像:
    - n % N == 0 の場合: n // N
    - n % N != 0 の場合: M * n + r (ただし r in {-(N-1), ..., N-1} で M*n + r が N の倍数になる最小絶対値調整)
    """
  curr = n0
  init_digits = math.log(n0, N)
  max_digits = init_digits
  visited = set()

  for step in range(1, max_steps + 1):
    if curr in visited or curr <= 1:
      return "Converged / Cycle", step, max_digits / init_digits, math.log(max(1, curr), N)
    visited.add(curr)

    if curr % N == 0:
      curr //= N
    else:
      rem = (M * curr) % N
      # 最も近い N の倍数へ調整 (±r)
      if rem <= N // 2:
        curr = M * curr - rem
      else:
        curr = M * curr + (N - rem)

    cur_digits = math.log(max(1, curr), N)
    if cur_digits > max_digits:
      max_digits = cur_digits
    if cur_digits > 500:  # 500桁超過で発散判定
      return "Divergent", step, max_digits / init_digits, cur_digits

  return "Divergent (Active)", max_steps, max_digits / init_digits, math.log(max(1, curr), N)

# 検証設定: N = 2, 3, 5
configs = [
    (2, [3, 5, 7]),
    (3, [2, 4, 5, 7, 8, 10]),
    (5, [3, 4, 6, 7, 8, 9, 11]),
]

print("=== 一般化 N 進法コラッツ写像 (N = 2, 3, 5) の収束・発散相転移ベンチマーク ===")
for N, M_list in configs:
  expected_shift = N / (N - 1)
  M_crit = N**expected_shift
  print(f"\n--- 基数 N = {N} 進法 | 期待桁落ち = {expected_shift:.4f} | 理論臨界乗数 M_crit = N^(N/(N-1)) = {M_crit:.4f} ---")
  print(f"{'乗数 M':>6} | {'平衡勾配 log_N(M)':>17} | {'1step桁変化 ΔH_N':>16} | {'初期値 n0=1001 追跡結果':<22} | {'最終桁数 (N進)'}")
  print("-" * 86)
  for M in M_list:
    slope = math.log(M, N)
    drift = slope - expected_shift
    status, steps, q_val, end_dig = simulate_base_n_collatz(1001, N, M, max_steps=1000)
    print(f"{M:6d} | {slope:17.5f} | {drift:+16.5f} | {status:<22} | {end_dig:10.2f} digits")

# 可視化: 3つの基数 N=2, 3, 5 の相転移図
fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), dpi=150)
fig.patch.set_facecolor("#0d1117")

for ax, (N, M_list) in zip(axes, configs):
  ax.set_facecolor("#161b22")
  ax.tick_params(colors="#c9d1d9", labelsize=9)
  ax.xaxis.label.set_color("#c9d1d9")
  ax.yaxis.label.set_color("#c9d1d9")
  ax.title.set_color("#f0f6fc")
  for spine in ax.spines.values():
    spine.set_color("#30363d")
  ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

  expected_shift = N / (N - 1)
  M_crit = N**expected_shift
  M_dense = np.linspace(1.5, max(M_list) + 0.8, 200)
  drift_dense = np.log(M_dense) / np.log(N) - expected_shift

  ax.plot(M_dense, drift_dense, color="#58a6ff", lw=2.2, label=r"Drift $\Delta H_N(M) = \log_N M - \frac{N}{N-1}$")
  ax.axhline(0.0, color="#ff7b72", linestyle="--", lw=1.6, label=rf"Phase Boundary ($M_{{crit}}={M_crit:.2f}$)")

  for M in M_list:
    d_val = math.log(M, N) - expected_shift
    col = "#7ee787" if d_val < 0 else "#ffa657"
    marker = "o" if d_val < 0 else "^"
    ax.scatter([M], [d_val], color=col, s=75, zorder=5, edgecolor="#0d1117", marker=marker)
    ax.annotate(f"M={M}", (M, d_val), xytext=(M - 0.3, d_val + (0.08 if d_val < 0 else -0.14)),
                color=col, fontsize=8.5, fontweight="bold")

  ax.axhspan(-1.2, 0.0, color="#7ee787", alpha=0.08, label="Convergent Phase")
  ax.axhspan(0.0, 1.0, color="#ffa657", alpha=0.08, label="Divergent Phase")

  ax.set_title(f"Base N = {N} Phase Transition", fontsize=11, fontweight="bold", pad=10)
  ax.set_xlabel("Odd/Coprime Multiplier M", fontsize=10)
  if N == 2:
    ax.set_ylabel(r"Mean Digit Drift $\Delta H_N$", fontsize=10)
  ax.set_ylim(-0.85, 0.75)
  ax.legend(loc="lower right", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.8)

plt.tight_layout(pad=1.8)
plt.savefig("generalized_base_n_collatz.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
