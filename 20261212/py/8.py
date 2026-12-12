import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def build_quantum_syracuse_operator(m_bits=11):
  """
    法 2^m の奇数空間 (次元 N = 2^(m-1)) 上で、
    シラキュース写像 T(n) = (3n+1)/2^v2 と 2進フーリエ(Walsh-Hadamard)干渉を結合した
    量子ユニタリ時間発展演算子 U_Syr を構築する。
    """
  mod = 1 << m_bits
  odds = np.arange(1, mod, 2, dtype=np.int64)
  N = len(odds)

  # 1. シラキュース写像の置換と 2進付値 v2(3n+1) の計算
  val = 3 * odds + 1
  # 各要素の末尾ゼロ個数 (v2) を算出
  v2 = np.zeros(N, dtype=np.int64)
  temp = val.copy()
  while np.any(temp % 2 == 0):
    even_mask = temp % 2 == 0
    v2[even_mask] += 1
    temp[even_mask] //= 2

  next_odds = temp % mod
  next_idx = (next_odds - 1) // 2

  # 置換行列 P_Syr
  P_syr = np.zeros((N, N), dtype=complex)
  P_syr[next_idx, np.arange(N)] = 1.0

  # 2. 時間反転対称性を破る 3n+1 位相ツイスト (リーマン第1零点 gamma_1 結合)
  gamma_1 = 14.13472514
  phases = np.exp(
      1j * (2.0 * np.pi * (3 * odds + 1) / mod + gamma_1 * v2 * np.log(2.0))
  )
  D_phase = np.diag(phases)

  # 3. 2進空間の高速混合 (正規化 Walsh-Hadamard 変換行列)
  H = np.array([[1.0]], dtype=complex)
  for _ in range(m_bits - 1):
    H = np.block([[H, H], [H, -H]]) / math.sqrt(2.0)

  # ユニタリ演算子 U_Syr = H @ D_phase @ P_syr
  U_syr = H @ (D_phase @ P_syr)
  return U_syr


def analyze_gue_statistics(U):
  eigvals = np.linalg.eigvals(U)
  angles = np.sort(np.angle(eigvals))
  # 周期境界 [-pi, pi] での固有位相間隔
  spacings = np.diff(angles)
  spacings = np.append(spacings, (angles[0] + 2.0 * np.pi) - angles[-1])

  # 平均間隔 1 に正規化 (Unfolding)
  s_norm = spacings / np.mean(spacings)

  # 隣接間隔比 r_j の計算
  r_vals = np.minimum(s_norm[1:], s_norm[:-1]) / np.maximum(
      s_norm[1:], s_norm[:-1]
  )
  r_mean = float(np.mean(r_vals))
  return s_norm, r_mean


# 検証実行 (m = 11 -> N = 1024 準位)
U_collatz = build_quantum_syracuse_operator(m_bits=11)
s_norm, r_mean = analyze_gue_statistics(U_collatz)

print(f"=== コラッツ量子演算子 (N = {len(s_norm)}) の GUE 統計検証結果 ===")
print(f"実測隣接間隔比 <r>       = {r_mean:.4f}")
print("GUE 理論値 <r>_GUE       = 0.5996  (時間反転対称性の破れ・量子カオス)")
print("GOE 理論値 <r>_GOE       = 0.5307  (時間反転対称あり)")
print("Poisson 理論値 <r>_Poi   = 0.3863  (可積分・非カオス)")

# プロット描画
fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=150)
fig.patch.set_facecolor("#0d1117")
ax.set_facecolor("#161b22")

s_grid = np.linspace(0, 3.2, 300)
p_gue = (32.0 / (np.pi**2)) * (s_grid**2) * np.exp(-(4.0 / np.pi) * (s_grid**2))
p_goe = (np.pi / 2.0) * s_grid * np.exp(-(np.pi / 4.0) * (s_grid**2))
p_poi = np.exp(-s_grid)

ax.hist(
    s_norm,
    bins=35,
    range=(0, 3.2),
    density=True,
    color="#58a6ff",
    alpha=0.55,
    edgecolor="#0d1117",
    label=f"Collatz Syracuse Quantum Operator (<r>={r_mean:.4f})",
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
    label="Poisson / Ordered (<r>=0.3863)",
)

ax.set_title(
    "Level Spacing Distribution of Quantum Syracuse Map vs. GUE Statistics",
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
    "collatz_gue_verification.png", dpi=300, facecolor=fig.get_facecolor()
)
plt.show()
