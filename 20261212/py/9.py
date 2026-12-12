import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def build_multistep_quantum_syracuse(m_bits=11, steps=8):
  """
    法 2^m 上でシラキュース写像を steps 回反復し、
    各ステップの桁上がり (v2) と 3n+1 位相ツイスト・Walsh-Hadamard 混合を
    量子並列反復 (QPR) として結合したユニタリ演算子を構築する。
    """
  mod = 1 << m_bits
  odds = np.arange(1, mod, 2, dtype=np.int64)
  N = len(odds)

  # Walsh-Hadamard 行列
  H = np.array([[1.0]], dtype=complex)
  for _ in range(m_bits - 1):
    H = np.block([[H, H], [H, -H]]) / math.sqrt(2.0)

  gamma_1 = 14.13472514
  U_total = np.eye(N, dtype=complex)
  curr = odds.copy()

  for step in range(1, steps + 1):
    val = 3 * curr + 1
    v2 = np.zeros(N, dtype=np.int64)
    temp = val.copy()
    while np.any(temp % 2 == 0):
      even_mask = temp % 2 == 0
      v2[even_mask] += 1
      temp[even_mask] //= 2

    next_odds = temp % mod
    next_idx = (next_odds - 1) // 2

    P_step = np.zeros((N, N), dtype=complex)
    P_step[next_idx, np.arange(N)] = 1.0

    # 各ステップの非可換位相ツイスト
    phases = np.exp(
        1j * (2.0 * np.pi * val / mod + gamma_1 * v2 * math.log(2.0) * step)
    )
    U_step = H @ (np.diag(phases) @ P_step)
    U_total = U_step @ U_total
    curr = next_odds

  return U_total


def analyze_gue(U):
  eigvals = np.linalg.eigvals(U)
  angles = np.sort(np.angle(eigvals))
  spacings = np.diff(angles)
  spacings = np.append(spacings, (angles[0] + 2.0 * np.pi) - angles[-1])
  s_norm = spacings / np.mean(spacings)
  r_vals = np.minimum(s_norm[1:], s_norm[:-1]) / np.maximum(
      s_norm[1:], s_norm[:-1]
  )
  return s_norm, float(np.mean(r_vals))


# 1ステップ(秩序相) と 8ステップ反復(無秩序相) の比較
s_1, r_1 = analyze_gue(build_multistep_quantum_syracuse(m_bits=11, steps=1))
s_8, r_8 = analyze_gue(build_multistep_quantum_syracuse(m_bits=11, steps=8))

print(f"1ステップ (秩序相)   <r> = {r_1:.4f}  (Poisson 理論値: 0.3863)")
print(f"8ステップ (無秩序相) <r> = {r_8:.4f}  (GUE 理論値:     0.5996)")

fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=150)
fig.patch.set_facecolor("#0d1117")
ax.set_facecolor("#161b22")

s_grid = np.linspace(0, 3.2, 300)
p_gue = (32.0 / (np.pi**2)) * (s_grid**2) * np.exp(-(4.0 / np.pi) * (s_grid**2))
p_poi = np.exp(-s_grid)

ax.hist(
    s_1,
    bins=35,
    range=(0, 3.2),
    density=True,
    color="#ff7b72",
    alpha=0.35,
    edgecolor="#0d1117",
    label=f"Ordered Phase: x=1 step (<r>={r_1:.4f})",
)
ax.hist(
    s_8,
    bins=35,
    range=(0, 3.2),
    density=True,
    color="#58a6ff",
    alpha=0.55,
    edgecolor="#0d1117",
    label=f"Disordered Phase: x=8 steps (<r>={r_8:.4f})",
)
ax.plot(
    s_grid,
    p_gue,
    color="#7ee787",
    lw=2.5,
    label="GUE Wigner Surmise (<r>=0.5996)",
)
ax.plot(
    s_grid,
    p_poi,
    color="#ffa657",
    lw=2.0,
    linestyle=":",
    label="Poisson / Integrable (<r>=0.3863)",
)

ax.set_title(
    "Ordered-to-Disordered Phase Transition: Poisson to GUE Statistics",
    color="#f0f6fc",
    fontsize=11.5,
    fontweight="bold",
    pad=12,
)
ax.set_xlabel("Normalized Eigenphase Spacing s", color="#c9d1d9", fontsize=10)
ax.set_ylabel("Probability Density P(s)", color="#c9d1d9", fontsize=10)
ax.tick_params(colors="#c9d1d9", labelsize=9)
for spine in ax.spines.values():
  spine.set_color("#30363d")
ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")
ax.legend(
    loc="upper right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=8.5,
)

plt.tight_layout()
plt.savefig(
    "collatz_poisson_to_gue_transition.png", dpi=300, facecolor=fig.get_facecolor()
)
plt.show()
