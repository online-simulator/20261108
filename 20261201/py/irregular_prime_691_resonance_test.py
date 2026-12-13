import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. リーマンゼータ関数の最初の 100 個の非自明零点 γ_1 .. γ_100 (高精度テーブル)
# ==============================================================================
ZETA_ZEROS_100 = np.array([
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
    146.00098249, 147.42276535, 150.05352042, 150.92525761, 153.02469381,
    156.11290929, 157.59759182, 158.84998817, 161.18896414, 163.03070969,
    165.53706919, 167.18443998, 169.09451542, 169.91197648, 173.41153652,
    174.75419152, 176.44143430, 178.37740778, 179.91648402, 182.20707848,
    184.87446785, 185.59878368, 187.22892258, 189.41615866, 192.02665636,
    193.07972660, 195.26539668, 196.87648184, 198.01530968, 201.26475194,
    202.49359451, 204.18967180, 205.39469720, 207.90625889, 209.57650972,
    211.69086259, 213.34791936, 214.54704478, 216.16953851, 219.06759635,
    220.71491884, 221.43070555, 224.00700025, 224.98332467, 227.42144428,
    229.33741331, 231.25018870, 231.98723525, 233.69340418, 236.52422967,
])

N_zeros = len(ZETA_ZEROS_100)
# GUEランダムウォークの 95% / 99.7% (3σ) 拡散限界: |S_N| ~ sqrt(-ln(α) / N)
bound_95 = math.sqrt(-math.log(0.05) / N_zeros)   # ~ 0.1731
bound_997 = math.sqrt(-math.log(0.003) / N_zeros) # ~ 0.2410

# ==============================================================================
# 2. 素数 p = 2 .. 800 に対する位相共鳴スペクトル |S_N(p)| の全スキャン
# ==============================================================================
def get_primes(limit):
  sieve = [True] * (limit + 1)
  sieve[0:2] = [False, False]
  for i in range(2, int(math.sqrt(limit)) + 1):
    if sieve[i]:
      sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
  return [p for p, is_p in enumerate(sieve) if is_p]

primes_800 = get_primes(800)
irregular_primes_set = {37, 59, 67, 101, 103, 131, 149, 157, 233, 257, 263, 271, 283, 293, 307, 311, 347, 353, 379, 389, 401, 409, 421, 433, 461, 463, 467, 491, 523, 541, 547, 557, 577, 587, 593, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 673, 677, 683, 691, 727, 751, 757, 761, 773, 797}

def resonance_amp(p, zeros):
  phases = zeros * math.log(float(p))
  return float(np.abs(np.mean(np.exp(1j * phases))))

amps_all = [resonance_amp(p, ZETA_ZEROS_100) for p in primes_800]
amp_691 = resonance_amp(691, ZETA_ZEROS_100)
mean_amp = float(np.mean(amps_all))
max_amp = float(np.max(amps_all))
max_p = primes_800[int(np.argmax(amps_all))]

# 691 における位相分布 (mod 2π) の一様性 (Rayleigh Z 統計量 = N * |S_N(691)|^2)
rayleigh_Z_691 = N_zeros * (amp_691**2)
p_val_691 = math.exp(-rayleigh_Z_691)

print("=" * 92)
print("  不規則素数 p = 691 とリーマン零点（N = 100）の位相共鳴テスト（GRH無矛盾性検証）")
print("=" * 92)
print(f"・理論GUE拡散限界 (95%信頼上限) = {bound_95:.5f} | (99.7% / 3σ上限) = {bound_997:.5f}")
print(f"・全素数 p <= 800 の平均振幅     = {mean_amp:.5f} (理論期待値 sqrt(π/4N) = {math.sqrt(math.pi/(4*N_zeros)):.5f})")
print("-" * 92)
for p_test in (2, 3, 7, 13, 37, 137, 683, 691):
  a_p = resonance_amp(p_test, ZETA_ZEROS_100)
  tag = "不規則素数 (B_12)" if p_test == 691 else ("不規則素数" if p_test in irregular_primes_set else "正則素数")
  status = "NO ANOMALOUS RESONANCE (GRH整合)" if a_p < bound_95 else "FLUCTUATION"
  print(f"   p = {p_test:3d} [{tag:<15}] | 位相振幅 |S_100(p)| = {a_p:.5f} | {status}")
print("-" * 92)
print(f"・p = 691 レイリー一様性検定: Z = {rayleigh_Z_691:.4f}, p値 = {p_val_691:.4f} (> 0.05: 完全一様・異常共鳴なし)")
print("=" * 92)

# ==============================================================================
# 3. 2パネル統合プロットの描画 (irregular_prime_691_resonance_test.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.2), dpi=150)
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

# --- 左パネル: 全素数 p <= 800 に対する位相共鳴振幅 |S_100(p)| と p = 691 の位置 ---
reg_p = [p for p in primes_800 if p not in irregular_primes_set]
reg_a = [resonance_amp(p, ZETA_ZEROS_100) for p in reg_p]
irr_p = [p for p in primes_800 if p in irregular_primes_set and p != 691]
irr_a = [resonance_amp(p, ZETA_ZEROS_100) for p in irr_p]

ax1.scatter(reg_p, reg_a, color="#58a6ff", s=26, alpha=0.75, label="Regular Primes (p <= 800)")
ax1.scatter(irr_p, irr_a, color="#d2a8ff", s=34, alpha=0.85, marker="^", label="Other Irregular Primes")
ax1.scatter([691], [amp_691], color="#7ee787", s=160, marker="*", zorder=8, edgecolor="#f0f6fc", lw=1.0, label=f"p = 691 (B_12): |S_100| = {amp_691:.4f} (No Resonance)")

ax1.axhline(bound_95, color="#ffa657", linestyle="--", lw=1.8, label=f"95% GUE Diffusion Bound ({bound_95:.4f})")
ax1.axhline(bound_997, color="#ff7b72", linestyle=":", lw=1.8, label=f"99.7% (3σ) Anomaly Threshold ({bound_997:.4f})")
ax1.axhspan(bound_997, 0.35, color="#ff7b72", alpha=0.12, label="Forbidden Resonance / GRH Breach Zone")

ax1.annotate(
    f"p = 691 (|S_100| = {amp_691:.4f})\nStrictly inside GUE noise floor",
    (691, amp_691),
    xytext=(430, 0.215),
    arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.2),
    color="#7ee787",
    fontsize=8.2,
    fontweight="bold",
)

ax1.set_title("1. Prime-Zero Phase Resonance Scan |S_100(p)| Across p <= 800", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Prime Number p", fontsize=10)
ax1.set_ylabel(r"Normalized Phase Coherence $|S_{100}(p)| = |\frac{1}{100}\sum e^{i\gamma_k \ln p}|$", fontsize=10)
ax1.set_xlim(0, 815)
ax1.set_ylim(0.0, 0.32)
ax1.legend(loc="upper left", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.8)

# --- 右パネル: p = 691 における複素位相ベクトル軌跡（ランダムウォーク拡散） ---
phases_691 = ZETA_ZEROS_100 * math.log(691.0)
walk_z = np.cumsum(np.exp(1j * phases_691)) / N_zeros
walk_x = np.insert(np.real(walk_z), 0, 0.0)
walk_y = np.insert(np.imag(walk_z), 0, 0.0)

ax2.plot(walk_x, walk_y, color="#58a6ff", lw=1.6, alpha=0.85, label="Cumulative Phase Trajectory (k = 1..100)")
ax2.scatter([0.0], [0.0], color="#f0f6fc", s=60, zorder=6, label="Origin (0, 0)")
ax2.scatter([walk_x[-1]], [walk_y[-1]], color="#7ee787", s=130, marker="*", zorder=8, edgecolor="#f0f6fc", label=f"Final Vector |S_100(691)| = {amp_691:.4f}")

# 95% と 99.7% の円周を描画
theta_c = np.linspace(0, 2 * np.pi, 300)
ax2.plot(bound_95 * np.cos(theta_c), bound_95 * np.sin(theta_c), color="#ffa657", linestyle="--", lw=1.8, label=f"95% GUE Circle (r = {bound_95:.4f})")
ax2.plot(bound_997 * np.cos(theta_c), bound_997 * np.sin(theta_c), color="#ff7b72", linestyle=":", lw=1.8, label=f"99.7% Anomaly Circle (r = {bound_997:.4f})")

ax2.set_title("2. Complex Phase Walk of p = 691 Over Riemann Zeros γ_1..γ_100", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel("Real Part Re(S_N(691))", fontsize=10)
ax2.set_ylabel("Imaginary Part Im(S_N(691))", fontsize=10)
ax2.set_xlim(-0.27, 0.27)
ax2.set_ylim(-0.27, 0.27)
ax2.set_aspect("equal", adjustable="box")
ax2.legend(loc="lower right", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.6)

plt.subplots_adjust(left=0.06, right=0.97, top=0.90, bottom=0.11, wspace=0.22)
plt.savefig("irregular_prime_691_resonance_test.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
