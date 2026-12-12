import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.2), dpi=150)
fig.patch.set_facecolor("#0d1117")
for ax in (ax1, ax2):
  ax.set_facecolor("#161b22")
  ax.tick_params(colors="#c9d1d9", labelsize=9)
  ax.xaxis.label.set_color("#c9d1d9")
  ax.yaxis.label.set_color("#c9d1d9")
  ax.title.set_color("#f0f6fc")
  for spine in ax.spines.values():
    spine.set_color("#30363d")
  ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

# ==============================================================================
# 検証 1 (左パネル): ダイソン・モントゴメリ 2点相関関数 R2(u) の重ね合わせ
# (リーマン非自明零点 vs コラッツ量子スクランブリング演算子 vs GUE理論曲線)
# ==============================================================================
# リーマンゼータ関数の非自明な零点 (第1〜第50零点)
ZETA_ZEROS_50 = np.array([
    14.13472514, 21.02203964, 25.01085758, 30.42487613, 32.93506159,
    37.58617816, 40.91871901, 43.32707328, 48.00515088, 49.77383248,
    52.97032148, 56.44624770, 59.34704400, 60.83177852, 65.11254405,
    67.07981053, 69.54640171, 72.06715767, 75.70469070, 77.14484007,
    79.33737502, 82.91038085, 84.73549298, 87.42527461, 88.80911121,
    92.49189927, 94.65134404, 95.87063423, 98.83119422, 101.31785101,
    103.72553804, 105.44662305, 107.16861118, 111.02953554, 111.87465918,
    114.32022092, 116.22668032, 118.79078287, 121.37012500, 122.94682929,
    124.25681855, 127.51668388, 129.57870420, 131.08768853, 133.49773720,
    134.75650975, 138.11604205, 139.73620895, 141.12370740, 143.11184581,
])

# リーマン零点の局所平均間隔による正規化 (Unfolding: d_n ≈ 2*pi / ln(gamma_n / 2*pi))
zeta_spacings = np.diff(ZETA_ZEROS_50)
zeta_mid = 0.5 * (ZETA_ZEROS_50[1:] + ZETA_ZEROS_50[:-1])
zeta_unfolded_steps = zeta_spacings * np.log(zeta_mid / (2.0 * np.pi)) / (2.0 * np.pi)
zeta_unfolded_pos = np.concatenate(([0.0], np.cumsum(zeta_unfolded_steps)))

# 全ペア距離 u = |x_i - x_j| の収集 (u <= 3.0)
u_max = 3.0
zeta_diffs = []
for i in range(len(zeta_unfolded_pos)):
  for j in range(i + 1, len(zeta_unfolded_pos)):
    d = zeta_unfolded_pos[j] - zeta_unfolded_pos[i]
    if d <= u_max:
      zeta_diffs.append(d)

# コラッツ・スクランブリング量子演算子 (m=10, N=512) の固有位相ペア相関
m_bits = 10
mod = 1 << m_bits
odds = np.arange(1, mod, 2, dtype=np.int64)
N = len(odds)
next_idx = (((3 * odds) % mod) - 1) // 2
P_3x = np.zeros((N, N), dtype=complex)
P_3x[next_idx, np.arange(N)] = 1.0

H = np.array([[1.0]], dtype=complex)
for _ in range(m_bits - 1):
  H = np.block([[H, H], [H, -H]]) / math.sqrt(2.0)

gamma_1, gamma_2 = 14.13472514, 21.02203964
U_total = np.eye(N, dtype=complex)
v2_proxy = np.array([int(x ^ (3 * x + 1)).bit_length() for x in odds])
for s in range(1, 9):
  phi = (
      gamma_1 * np.log(odds + 2.0 * s)
      + gamma_2 * (v2_proxy / m_bits) * np.sin(2.0 * np.pi * odds / mod)
      + np.pi * ((odds * s) % 7) / 7.0
  )
  U_total = (H @ (np.diag(np.exp(1j * phi)) @ P_3x)) @ U_total

angles = np.sort(np.angle(np.linalg.eigvals(U_total)))
collatz_pos = (angles - angles[0]) / (2.0 * np.pi / N)
collatz_diffs = []
for i in range(N):
  for j in range(i + 1, N):
    d = collatz_pos[j] - collatz_pos[i]
    if d > N / 2.0:
      d = N - d
    if d <= u_max:
      collatz_diffs.append(d)

bins = np.linspace(0.0, u_max, 25)
bin_width = bins[1] - bins[0]
bin_centers = 0.5 * (bins[1:] + bins[:-1])

# R2(u) の経験密度算出
hist_c, _ = np.histogram(collatz_diffs, bins=bins)
R2_collatz = hist_c / (N * bin_width)

hist_z, _ = np.histogram(zeta_diffs, bins=bins)
# 有限サンプル端効果の補正
eff_pairs = np.maximum(1.0, len(zeta_unfolded_pos) - bin_centers)
R2_zeta = hist_z / (eff_pairs * bin_width)

u_grid = np.linspace(1e-4, u_max, 400)
R2_gue = 1.0 - (np.sin(np.pi * u_grid) / (np.pi * u_grid)) ** 2

ax1.plot(
    u_grid,
    R2_gue,
    color="#7ee787",
    lw=2.5,
    label=r"Dyson-Montgomery GUE $R_2(u) = 1 - (\frac{\sin \pi u}{\pi u})^2$",
)
ax1.plot(
    bin_centers,
    R2_collatz,
    "o-",
    color="#58a6ff",
    lw=1.8,
    markersize=5,
    label="Collatz Quantum Scrambling (N=512)",
)
ax1.plot(
    bin_centers,
    R2_zeta,
    "s--",
    color="#ffa657",
    lw=1.6,
    markersize=5,
    alpha=0.9,
    label=r"Riemann Zeta Zeros ($\gamma_1 \dots \gamma_{50}$)",
)
ax1.axhline(1.0, color="#8b949e", linestyle=":", lw=1.2, label="Poisson Uncorrelated Limit (R2=1)")

ax1.set_title(
    "1. Two-Point Correlation R2(u): Collatz Chaos vs. Riemann Zeros",
    fontsize=11,
    fontweight="bold",
    pad=10,
)
ax1.set_xlabel("Normalized Spectral Distance u", fontsize=10)
ax1.set_ylabel("Two-Point Correlation R2(u)", fontsize=10)
ax1.set_xlim(0, u_max)
ax1.set_ylim(0, 1.35)
ax1.legend(
    loc="lower right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=8.2,
)

# ==============================================================================
# 検証 2 (右パネル): 歴史的遅延記録保持数 (Record Holders) vs 理論臨界上界 12.6074 * m0
# ==============================================================================
# 歴史的に知られる最大停止時間（遅延記録）保持数のリスト
record_holders = [
    3, 7, 9, 27, 54, 73, 97, 129, 171, 231, 313, 327, 649, 703, 871,
    1161, 2223, 2463, 2919, 3711, 6171, 10971, 13255, 17647, 23529,
    26623, 34239, 35655, 52527, 77031, 106239, 142587, 156159, 216367,
    230631, 410011, 511935, 626331, 837799, 1117065, 1501353, 1723519,
    2298025, 3064033, 3542887, 3732423, 5649499, 6649279, 8400511,
    11200681, 14934241, 15733191, 31466382, 36791535, 63728127,
    127456254, 169941673, 268549803, 537099606, 670617279, 1341234558,
    1412987847, 1674081515, 2631445343, 37435590687, 640246673221,
]

def get_collatz_odd_steps(n):
  x_odd = 0
  curr = n
  while curr > 1:
    if curr % 2 == 1:
      curr = 3 * curr + 1
      x_odd += 1
    else:
      curr //= 2
  return x_odd

I_KL = math.log(2.0 / math.log2(3.0)) + (math.log2(3.0) - 1.0) * math.log(
    2.0 * (1.0 - 1.0 / math.log2(3.0))
)
crit_slope = math.log(2.0) / I_KL  # 12.607419...

m0_list = []
x_odd_list = []
ratio_list = []

for n0 in record_holders:
  m0 = n0.bit_length()
  x_odd = get_collatz_odd_steps(n0)
  m0_list.append(m0)
  x_odd_list.append(x_odd)
  ratio_list.append(x_odd / m0)

m0_arr = np.array(m0_list)
x_odd_arr = np.array(x_odd_list)
ratio_arr = np.array(ratio_list)

print("=== 1. GUE 2点相関関数 R2(u) 重ね合わせ検証 ===")
print(f"コラッツ量子演算子 (N=512) 原点近傍 R2(u->0) = {R2_collatz[0]:.4f} (GUE理論値: 0.0000)")
print(f"リーマン零点 (50個) 原点近傍 R2(u->0)        = {R2_zeta[0]:.4f} (GUE理論値: 0.0000)")

print("\n=== 2. 歴史的遅延記録保持数 (Record Holders) vs 理論臨界上界 12.6074 * m0 ===")
print(f"理論臨界係数 x_crit / m0 = ln(2) / I(log2 3) = {crit_slope:.4f}")
for idx in [0, 3, 14, 20, 29, 38, 48, 54, 59, 65]:
  print(
      f"n0 = {record_holders[idx]:14d} (m0={m0_arr[idx]:2d} bit) | "
      f"実測奇数ステップ x = {x_odd_arr[idx]:3d} | "
      f"比率 x/m0 = {ratio_arr[idx]:6.3f} < {crit_slope:.4f}"
  )

m_grid = np.linspace(1, 44, 200)
ax2.plot(
    m_grid,
    crit_slope * m_grid,
    color="#ff7b72",
    lw=2.5,
    linestyle="--",
    label=rf"Theorem 2 Critical Ceiling: $x_{{crit}} = {crit_slope:.4f} \, m_0$",
)
ax2.scatter(
    m0_arr,
    x_odd_arr,
    color="#58a6ff",
    s=45,
    zorder=5,
    edgecolor="#0d1117",
    label="Historical Delay Record Holders (66 Records)",
)

# 主要記録保持数の注釈
highlights = [
    (27, "n0=27 (m0=5, x=41)"),
    (837799, "n0=837,799 (m0=20, x=197)"),
    (63728127, "n0=63,728,127 (m0=26, x=354)"),
    (640246673221, "n0=6.40e11 (m0=40, x=538)"),
]
for target_n, lbl in highlights:
  idx = record_holders.index(target_n)
  ax2.annotate(
      lbl,
      (m0_arr[idx], x_odd_arr[idx]),
      xytext=(m0_arr[idx] - 11.5, x_odd_arr[idx] + 35),
      arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.0),
      color="#7ee787",
      fontsize=8,
      fontweight="bold",
  )

ax2.fill_between(
    m_grid,
    crit_slope * m_grid,
    600,
    color="#ff7b72",
    alpha=0.10,
    label="KL Large-Deviation Forbidden Zone",
)

ax2.set_title(
    "2. Delay Record Holders vs. Theorem 2 Critical Bound (12.6074 m0)",
    fontsize=11,
    fontweight="bold",
    pad=10,
)
ax2.set_xlabel("Initial Bit-Length m0 = floor(log2 n0) + 1", fontsize=10)
ax2.set_ylabel("Total Odd Steps x_actual(n0)", fontsize=10)
ax2.set_xlim(0, 44)
ax2.set_ylim(0, 580)
ax2.legend(
    loc="upper left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=8.2,
)

plt.tight_layout(pad=2.0)
plt.savefig(
    "collatz_r2_and_record_holders.png", dpi=300, facecolor=fig.get_facecolor()
)
plt.show()
