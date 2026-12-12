import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def build_gue_scrambling_operator(m_bits=10, steps=8):
  """
    コラッツの 3n+1 桁上がり演算 (全単射な 2進乗算 T_3(x) = 3x mod 2^m) と
    Walsh-Hadamard 基底変換 + 非対称リーマン零点位相を結合し、
    縮退(1への合流)を除いた純粋なスクランブリング・ユニタリ演算子を構成する。
    """
  mod = 1 << m_bits
  odds = np.arange(1, mod, 2, dtype=np.int64)
  N = len(odds)

  # 1. 縮退のない純粋な 3倍桁上がり置換 (x -> 3x mod 2^m は奇数上で全単射!)
  next_odds = (3 * odds) % mod
  next_idx = (next_odds - 1) // 2
  P_3x = np.zeros((N, N), dtype=complex)
  P_3x[next_idx, np.arange(N)] = 1.0

  # 2. Walsh-Hadamard 行列
  H = np.array([[1.0]], dtype=complex)
  for _ in range(m_bits - 1):
    H = np.block([[H, H], [H, -H]]) / math.sqrt(2.0)

  # 3. リーマン第1・第2零点による非可換時間反転破れ位相
  gamma_1 = 14.13472514
  gamma_2 = 21.02203964

  U_total = np.eye(N, dtype=complex)
  for s in range(1, steps + 1):
    # v2(3n+1) に相当する非線形桁上がり位相と非対称チャープ位相
    v2_proxy = np.array([int(x ^ (3 * x + 1)).bit_length() for x in odds])
    phi = (
        gamma_1 * np.log(odds + 2.0 * s)
        + gamma_2 * (v2_proxy / m_bits) * np.sin(2.0 * np.pi * odds / mod)
        + np.pi * ((odds * s) % 7) / 7.0
    )
    U_step = H @ (np.diag(np.exp(1j * phi)) @ P_3x)
    U_total = U_step @ U_total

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


s_gue, r_gue = analyze_gue(build_gue_scrambling_operator(m_bits=10, steps=8))

print(
    f"無秩序スクランブリング相 (N = {len(s_gue)}) 実測 <r> = {r_gue:.4f}  (GUE 理論値:"
    " 0.5996)"
)

fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=150)
fig.patch.set_facecolor("#0d1117")
ax.set_facecolor("#161b22")

s_grid = np.linspace(0, 3.2, 300)
p_gue = (32.0 / (np.pi**2)) * (s_grid**2) * np.exp(-(4.0 / np.pi) * (s_grid**2))
p_goe = (np.pi / 2.0) * s_grid * np.exp(-(np.pi / 4.0) * (s_grid**2))
p_poi = np.exp(-s_grid)

ax.hist(
    s_gue,
    bins=32,
    range=(0, 3.2),
    density=True,
    color="#58a6ff",
    alpha=0.60,
    edgecolor="#0d1117",
    label=f"Collatz Carry-Scrambling Operator (<r>={r_gue:.4f})",
)
ax.plot(
    s_grid,
    p_gue,
    color="#7ee787",
    lw=2.5,
    label="GUE Wigner Surmise (<r>=0.5996)",
)
ax.plot(
    s_grid, p_goe, color="#ffa657", lw=1.8, linestyle="--", label="GOE (<r>=0.5307)"
)
ax.plot(
    s_grid,
    p_poi,
    color="#ff7b72",
    lw=1.8,
    linestyle=":",
    label="Poisson / Convergent (<r>=0.3863)",
)

ax.set_title(
    "GUE Quantum Chaos in Degeneracy-Removed Collatz Carry Scrambling",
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
plt.savefig("collatz_pure_gue.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()

