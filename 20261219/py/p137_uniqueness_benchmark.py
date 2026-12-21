import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数 (master.md & CSVデータ準拠)
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LOG2_E = 1.0 / LN2

# アスペクト比相転移の厳密臨界値 p_crit = 1 + 8e^2 + 4e*sqrt(1 + 4e^2)
P_CRIT = 1.0 + 8.0 * (E ** 2) + 4.0 * E * math.sqrt(1.0 + 4.0 * (E ** 2))  # 120.21657926

def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

DS0 = math.log2(1.0 + 1.0 / xi_adelic(LOG2_E)) - math.log2(1.0 + 1.0 / xi_adelic(2.0))
ZPE = -DS0 * LN2
C_K = math.log10(E) / (2.0 - LOG2_E)
KAPPA_ADELIC = (4.0 * C_K * ZPE) / LN2
DELTA_KAPPA = KAPPA_ADELIC - 2.5
S0_QUANTUM = LN2 / DELTA_KAPPA                      # ~ 6.418142
FIVE_S0_SPAN = 5.0 * S0_QUANTUM                     # ~ 32.0907
M_0 = 246.22e9 / math.sqrt(2.0)
EMP_TOTAL_SPAN = math.log(M_0 / 0.0010)             # ~ 32.7907

# ==============================================================================
# 2. 全ピタゴラス素数 p <= 1000 のザギエ風車・アスペクト比・4D射影スパン計算
# ==============================================================================
def get_pythagorean_primes(limit: int):
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [p for p, is_p in enumerate(sieve) if is_p and p % 4 == 1]

pyth_primes = get_pythagorean_primes(1000)
spans_4d = []
aspect_ratios = []
x0_false_list = []

for p in pyth_primes:
    mu_logs = []
    z0_true = (p - 1) // 4
    x0_false = 1
    for x in range(1, int(math.sqrt(p)) + 1):
        rem = p - x * x
        if rem % 4 == 0:
            yz = rem // 4
            for y in range(1, yz + 1):
                if yz % y == 0:
                    z = yz // y
                    mu_logs.append(math.log((x ** 3) / math.sqrt(y * z)))
                    if y == z:
                        x0_false = x
    spans_4d.append(4.0 * (max(mu_logs) - min(mu_logs)))
    aspect_ratios.append(z0_true / math.sqrt(p))
    x0_false_list.append(x0_false)

spans_4d = np.array(spans_4d)
aspect_ratios = np.array(aspect_ratios)
x0_false_arr = np.array(x0_false_list)
idx_137 = pyth_primes.index(137)

# ==============================================================================
# 3. 2パネル可視化 (p137_uniqueness_benchmark.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.2, 6.5), dpi=150)
fig.patch.set_facecolor("#0b0f17")
for ax in (ax1, ax2):
    ax.set_facecolor("#131824")
    ax.tick_params(colors="#d8dee9", labelsize=9.5)
    ax.xaxis.label.set_color("#e5e9f0")
    ax.yaxis.label.set_color("#e5e9f0")
    ax.title.set_color("#ffffff")
    for spine in ax.spines.values():
        spine.set_color("#3b4252")
    ax.grid(True, linestyle="--", alpha=0.25, color="#81a1c1")

# --- 左パネル: p = 113 < 4^2+10^2=116 < p_crit=120.22 < 4^2+11^2=137 の相転移突破 ---
mask_sub = np.array(pyth_primes) <= 200
p_sub = np.array(pyth_primes)[mask_sub]
ar_sub = aspect_ratios[mask_sub]
x0_sub = x0_false_arr[mask_sub]

ax1.axvspan(0, P_CRIT, color="#4cc9f0", alpha=0.10, label="Unbroken Symmetric Phase (z0/sqrt(p) < e)")
ax1.axvspan(P_CRIT, 205, color="#ff6b6b", alpha=0.10, label="Broken Parity Phase (z0/sqrt(p) > e)")

ax1.plot(p_sub, x0_sub, "-o", color="#58a6ff", markersize=6.0, lw=1.6, label="False-Vacuum Core x0 (y = z)")
ax1.plot(p_sub, ar_sub, "-", color="#06d6a0", lw=2.2, label="True-Vacuum Aspect Ratio z0 / sqrt(p)")
ax1.axhline(E, color="#ffd166", linestyle="--", lw=1.8, label=f"Natural Base Threshold e = {E:.5f}")

# 4つの決定的な垂直基準線
ax1.axvline(113.0, color="#81a1c1", linestyle=":", lw=1.4, label="p = 113 (Max Prime < 116)")
ax1.axvline(116.0, color="#d2a8ff", linestyle="-.", lw=1.6, label="4^2 + 10^2 = 116 (10D String Dim)")
ax1.axvline(P_CRIT, color="#ff6b6b", linestyle="--", lw=1.8, label=f"p_crit = {P_CRIT:.2f} (Transition)")
ax1.axvline(137.0, color="#ffa657", linestyle="-", lw=2.2, label="p = 4^2 + 11^2 = 137 (11D M-Theory)")

ax1.scatter([137], [11], color="#ff6b6b", marker="*", s=220, zorder=8, edgecolor="#ffffff", linewidth=1.1)
ax1.annotate(
    "Dimensional Bracketing Chain:\n113 < 4^2+10^2 (116) < 120.22 < 4^2+11^2 (137)\n• p=137 breaks z0/sqrt(p) = 2.905 > e\n• Locks false-vacuum core x0 = 11",
    xy=(137, 11), xytext=(12, 10.6),
    arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.5),
    color="#e5e9f0", fontsize=8.0, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.32", facecolor="#0b0f17", edgecolor="#ffa657", alpha=0.92),
)

ax1.set_title("1. Symmetry Breaking Threshold: 113 < 4^2+10^2 < 120.22 < 4^2+11^2 = 137", fontsize=10.5, fontweight="bold", pad=10)
ax1.set_xlabel("Pythagorean Prime p = 1 (mod 4) [Zoomed: p <= 200]", fontsize=10)
ax1.set_ylabel("False-Vacuum Core x0 & Aspect Ratio z0 / sqrt(p)", fontsize=10)
ax1.set_xlim(0, 205)
ax1.set_ylim(0.0, 14.8)
ax1.legend(loc="lower right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.2)

# --- 右パネル: 全ピタゴラス素数 p <= 1000 における 4D射影スパンの p=137 二重ロック ---
ax2.plot(pyth_primes, spans_4d, "-o", color="#58a6ff", markersize=4.5, lw=1.4, alpha=0.82,
         label="4D Windmill Span 4 * Delta ln(mu_3d) (p = 1 mod 4)")
ax2.axhline(FIVE_S0_SPAN, color="#06d6a0", linestyle="--", lw=2.0,
            label=f"Adelic Grid Span 5 * S_0 = {FIVE_S0_SPAN:.2f}")
ax2.axhline(EMP_TOTAL_SPAN, color="#d2a8ff", linestyle=":", lw=1.8,
            label=f"Empirical SM Span ln(m_0/m_nu1) = {EMP_TOTAL_SPAN:.2f}")
ax2.axvline(P_CRIT, color="#ffd166", linestyle="-.", lw=1.5,
            label=f"Aspect-Ratio Phase Transition (p_crit = {P_CRIT:.2f})")

ax2.scatter([113], [float(spans_4d[idx_137 - 1])], color="#81a1c1", s=80, zorder=7, edgecolor="#ffffff", linewidth=0.9)
ax2.scatter([137], [float(spans_4d[idx_137])], color="#ff6b6b", marker="*", s=250, zorder=8,
            edgecolor="#ffffff", linewidth=1.2,
            label="Unique Double Lock: p = 137 = 4^2 + 11^2 (27 states)")

ax2.annotate(
    "Unique Double Lock at p = 137:\n- Minimal prime > 120.22 (alpha^-1 = 137)\n- 27 states (E6 fundamental rep.)\n- 4 * Delta ln(mu_3d) = 33.05 ~ 5 * S_0\n- Sub-critical p=113 (28.87) falls short",
    xy=(137, float(spans_4d[idx_137])), xytext=(245, 13.5),
    arrowprops=dict(arrowstyle="->", color="#ff6b6b", lw=1.6),
    color="#ff6b6b", fontsize=8.2, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#ff6b6b", alpha=0.92),
)

ax2.set_title("2. Uniqueness Scan Across All Pythagorean Primes (p <= 1000)", fontsize=10.6, fontweight="bold", pad=10)
ax2.set_xlabel("Pythagorean Prime p = 1 (mod 4)", fontsize=10)
ax2.set_ylabel("4D-Projected Action Span 4 * Delta ln(mu_3d) [nats]", fontsize=10)
ax2.set_xlim(0, 1010)
ax2.set_ylim(5, 58)
ax2.legend(loc="upper left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.5)

plt.tight_layout(pad=2.0)
plt.savefig("p137_uniqueness_benchmark.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved successfully: p137_uniqueness_benchmark.png")
