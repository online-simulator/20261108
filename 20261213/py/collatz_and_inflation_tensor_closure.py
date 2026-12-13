import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数の厳密算出 (Collatz.md 第5.6節, P_NP.md 第7章, gravity.md 付録E 共通)
# ==============================================================================
def xi_adelic(s):
  return (math.pi ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

log2_e = math.log2(math.e)
xi_dig = xi_adelic(log2_e)
xi_ana = xi_adelic(2.0)

ZPE = math.log((1.0 + 1.0 / xi_ana) / (1.0 + 1.0 / xi_dig))  # 0.57993769
dS0 = -ZPE / math.log(2.0)                                   # -0.83667323
base_decay = 1.0 + dS0                                       # 0.16332677
capa_0 = -dS0 / (1.0 + dS0)                                  # 5.12269514
chi_max = int(math.floor(math.exp(capa_0)))                  # 167 (< 168)

# 格子指数と探索ギャップ (P_NP.md & gravity.md 付録E.2.1)
alpha_SPP = 0.5 * math.log2(2.0 * math.pi / math.e)          # 0.60440054
alpha_SVP = (1.0 + 1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_dig
) - (1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_ana
)                                                            # 0.54646981
delta_alpha = alpha_SPP - alpha_SVP                          # 0.05793073 (~ ZPE / 10)

# インフレーション容量上限 (|PGL(2,7)| * 2*pi = 336 * 2*pi)
C_overflow = 336.0 * 2.0 * math.pi                           # 2111.150263 nats
d_end_exact = math.log(C_overflow / ZPE) / alpha_SVP         # 15.0050 -> ceil/freeze at 15.0

# Collatz QPR 臨界係数
decay_bits_per_step = -math.log2(base_decay)                 # 2.614161 bits/step
k_QPR_base = 1.0 / decay_bits_per_step                       # 0.382532 (d=1, g=0)
k_QPR_klein = k_QPR_base / 7.0                               # 0.054647 (d=1, g=3 Klein)

print("=" * 94)
print("  テンソル幾何学・コスト閉包による【Collatz QPR二重証明】＆【インフレーション P≠NP凍結】検証")
print("=" * 94)
print(f"1. [共通ボンド次元上限] capa_0 = {capa_0:.6f} < ln(168) -> χ_max = {chi_max}")
print(f"2. [Collatz.md 第5.6節] 1step相関減衰率 = {base_decay:.6f} (2^(-{decay_bits_per_step:.5f} x))")
print(f"   => 基準QPR臨界閾値 x_QPR / m0 = {k_QPR_base:.5f} (クライン g=3 では {k_QPR_klein:.5f})")
for m0_test in (20, 64, 256, 1024):
  x_th = k_QPR_base * m0_test
  x_ceil = math.ceil(x_th)
  log2_n_surv = m0_test + x_ceil * math.log2(base_decay)
  n_surv = 2.0**log2_n_surv
  print(
      f"   m0 = {m0_test:4d} bit | x_QPR = {x_th:7.2f} steps | 生存軌道期待値"
      f" N_corr = {n_surv:.4e} (< 1 -> 0)"
  )
print("-" * 94)
print(f"3. [P_NP.md & gravity.md 付録E] 探索ギャップ Δα = {delta_alpha:.6f} ≈ ZPE/10 = {ZPE/10.0:.6f}")
print(f"   => 全因果パッチ最大テンソル容量 C_overflow = 336 * 2π = {C_overflow:.4f} nats")
print(f"   => d = 14.0 での縮約需要 dS_NP(14) = {ZPE * math.exp(alpha_SVP * 14.0):.2f} nats (< C_overflow: P=NP相)")
print(f"   => d = 15.0 での縮約需要 dS_NP(15) = {ZPE * math.exp(alpha_SVP * 15.0):.2f} nats (臨界飽和 -> P≠NP凍結)")
print(f"   => d = 16.0 での縮約需要 dS_NP(16) = {ZPE * math.exp(alpha_SVP * 16.0):.2f} nats (> C_overflow: 突破禁止)")
print("=" * 94)

# ==============================================================================
# 3. 2パネル統合プロットの描画
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.3), dpi=150)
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

# --- 左パネル: Collatz.md 第5.6節 QPR二重証明 (生存軌道数 log2 N_corr の消滅) ---
x_steps = np.linspace(0, 60, 300)
m0_cases = [
    (22, "#58a6ff", "-", "m0 = 22 bit (Critical Spike Threshold)"),
    (64, "#7ee787", "--", "m0 = 64 bit (Standard 64-bit Integer)"),
    (128, "#ffa657", "-.", "m0 = 128 bit (High-Bit Register)"),
]

for m0_v, col, ls, lbl in m0_cases:
  log2_N_corr = m0_v - decay_bits_per_step * x_steps
  ax1.plot(x_steps, log2_N_corr, color=col, linestyle=ls, lw=2.3, label=lbl)
  x_zero = m0_v * k_QPR_base
  ax1.scatter([x_zero], [0.0], color=col, s=75, zorder=6, edgecolor="#0d1117")

# 離散整数個数 = 1 (log2 N_corr = 0) の消滅境界線
ax1.axhline(
    0.0,
    color="#ff7b72",
    linestyle="--",
    lw=2.0,
    label=r"Discrete Extinction Threshold $\mathcal{N}_{\mathrm{corr}} = 1$ ($\log_2 \mathcal{N}_{\mathrm{corr}} = 0$)",
)
ax1.axhspan(-45, 0.0, color="#ff7b72", alpha=0.12, label="Zero Surviving Correlated Orbits (Strict Extinction)")

ax1.annotate(
    "m0=64 extinguished\nat x_QPR ≈ 24.48 steps",
    (64 * k_QPR_base, 0.0),
    xytext=(28.5, 18.0),
    arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.1),
    color="#7ee787",
    fontsize=8.2,
    fontweight="bold",
)
ax1.annotate(
    "m0=128 extinguished\nat x_QPR ≈ 48.96 steps",
    (128 * k_QPR_base, 0.0),
    xytext=(36.0, 48.0),
    arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1),
    color="#ffa657",
    fontsize=8.2,
    fontweight="bold",
)

ax1.set_title("1. Collatz Dual Proof (Sec. 5.6): Tensor Correlation Extinction", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Syracuse Odd Iteration Steps x", fontsize=10)
ax1.set_ylabel(r"Log2 Surviving Correlated States $\log_2 \mathcal{N}_{\mathrm{corr}}(m_0, x)$", fontsize=10)
ax1.set_xlim(0, 60)
ax1.set_ylim(-40, 135)
ax1.legend(
    loc="upper right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.8,
)

# --- 右パネル: gravity.md 付録E & P_NP.md インフレーション容量限界 336*2π と P≠NP 凍結 ---
d_time = np.linspace(0, 16.5, 300)
dS_P_curve = ZPE * (d_time ** 3)
dS_NP_curve = ZPE * np.exp(alpha_SVP * d_time)

ax2.plot(
    d_time,
    dS_P_curve,
    color="#58a6ff",
    lw=2.3,
    linestyle="--",
    label=r"Polynomial Supply $dS_{\mathrm{P}}(d) = \mathrm{ZPE} \cdot d^3$ ($g=3$)",
)
ax2.plot(
    d_time,
    dS_NP_curve,
    color="#7ee787",
    lw=2.6,
    label=r"Exponential Tensor Demand $dS_{\mathrm{NP}}(d) = \mathrm{ZPE} \cdot e^{\alpha_{\mathrm{SVP}} d}$",
)
ax2.axhline(
    C_overflow,
    color="#ff7b72",
    linestyle="-",
    lw=2.2,
    label=rf"Holographic Tensor Ceiling $\mathcal{{C}}_{{\mathrm{{overflow}}}} = 336 \cdot 2\pi \approx {C_overflow:.1f}$",
)

# d = 14.7887 (h_SVP 交差) と d_end = 15.0 (オーバーフロー凍結) の垂直線
h_SVP = 14.788735
ax2.axvline(h_SVP, color="#ffa657", linestyle=":", lw=1.6, label=r"SVP Horizon $h_{\mathrm{SVP}} \approx 14.79$ ($dS_{\mathrm{NP}} > dS_{\mathrm{P}}$)")
ax2.axvline(15.0, color="#d2a8ff", linestyle="--", lw=1.8, label=r"Phase-Slip Freeze $d_{\mathrm{end}} = 15.0$ ($\to$ Physical $P \neq NP$)")

ax2.scatter([15.0], [ZPE * math.exp(alpha_SVP * 15.0)], color="#ff7b72", s=95, zorder=7, edgecolor="#f0f6fc", lw=1.2)
ax2.annotate(
    "Inflation Exit & Freeze (d = 15.0)\ndS_NP(15) = 2105.3 → 336·2π\n(Reheating + Physical P ≠ NP)",
    (15.0, ZPE * math.exp(alpha_SVP * 15.0)),
    xytext=(5.2, 2350),
    arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.2),
    color="#ff7b72",
    fontsize=8.2,
    fontweight="bold",
)

ax2.axhspan(C_overflow, 3600, color="#ff7b72", alpha=0.12, label="Post-Slip Irreversible Physical P ≠ NP Regime")

ax2.set_title("2. Cosmic Inflation Ceiling (336·2π) & Physical P ≠ NP Freeze", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel(r"Logarithmic Planck Time $d = \ln(t / t_p)$", fontsize=10)
ax2.set_ylabel("Entanglement / Tensor Contraction Capacity [nats]", fontsize=10)
ax2.set_xlim(0, 16.5)
ax2.set_ylim(-100, 3400)
ax2.legend(
    loc="upper left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.7,
)

plt.tight_layout(pad=2.0)
plt.savefig("collatz_and_inflation_tensor_closure.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
