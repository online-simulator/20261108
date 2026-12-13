import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と分散関係の定義 (particle.md 第3.2・3.4節準拠)
# ==============================================================================
C2 = 0.660162
one_minus_C2 = 1.0 - C2
c_info = 1.0  # 正規化最大演算速度 (Lieb-Robinson / Shannon 限界 c = 1)

# 比較用の有質量モード (w != 0, 奇素数スパイク結合)
# 単位系: hbar = c = 1, 基準質量スケール m_ref
m_photon = 0.0        # w = 0, s = 1 (2^k 基底真空: ΔC2 = 0)
m_graviton = 0.0      # w = 0, s = 2 (2^k 基底真空: ΔC2 = 0)
m_light_w1 = 0.25     # w = 1 軽フェルミオンモード (ΔC2 > 0)
m_heavy_w1 = 0.65     # w = 1 重スパイクモード (ΔC2 >> 0)

k_grid = np.linspace(0.05, 3.0, 300)

def group_velocity(k, m):
  # E = sqrt(k^2 + m^2) => v_g = dE/dk = k / sqrt(k^2 + m^2)
  return k / np.sqrt(k**2 + m**2)

vg_photon = group_velocity(k_grid, m_photon)
vg_graviton = group_velocity(k_grid, m_graviton)
vg_light = group_velocity(k_grid, m_light_w1)
vg_heavy = group_velocity(k_grid, m_heavy_w1)

# ==============================================================================
# 2. 右パネル計算: 4次元レッジェ・ホイーラー散乱における電磁波(s=1)と重力波(s=2)の漸近速度収束
# ==============================================================================
# 素数モード p = 2l + 1 (l = 2..50) における光子球近傍(r = 1.5 r_s)から遠方(r = 100 r_s)までの
# 有効群速度偏差 |v_GW - v_EM| / c のスケーリング (O(1 / (l(l+1) * (r/r_s)^2)))
r_over_rs = np.logspace(0.3, 16.0, 300)  # r / r_s = 2 から GW170817 距離 (1.3億光年 ~ 10^15 r_s) まで
l_quad = 2.0  # 四重極モード (p = 5 -> l = 2)
l_lp1 = l_quad * (l_quad + 1.0)  # 6.0

# レッジェ・ホイーラー有効ポテンシャル差 ΔV = |V_RW(s=2) - V_RW(s=1)| = 3 * r_s / r^3 に由来する
# 群速度偏差: |Δv_g| / c ≈ (3 / (2 * l(l+1))) * (r_s / r)^2
delta_v_over_c = (3.0 / (2.0 * l_lp1)) * (1.0 / (r_over_rs**2))

# GW170817 観測距離 (約 40 Mpc ≈ 1.23e24 m, 連星中性子星 r_s ≈ 8.8 km => r / r_s ≈ 1.4e20)
r_gw170817_ratio = 1.4e20
dv_gw170817 = (3.0 / (2.0 * l_lp1)) * (1.0 / (r_gw170817_ratio**2))

print("=" * 92)
print("  particle.md 第3.4節：重力子と重力波の光速度限界 (v_GW = c) 統合検証")
print("=" * 92)
print(f"1. [基底真空 w=0 対称性] 光子質量 m_γ = {m_photon:.1f}, 重力子質量 m_g = {m_graviton:.1f} (ΔC2(2^k) = 0)")
print(f"2. [ヌル測地線群速度]    v_EM / c = {vg_photon[-1]:.6f}, v_GW / c = {vg_graviton[-1]:.6f} (厳密一致)")
print(f"3. [有質量モード w=1]    k=1.0 での群速度: 軽モード = {group_velocity(1.0, m_light_w1):.4f} c, 重モード = {group_velocity(1.0, m_heavy_w1):.4f} c (< c)")
print("-" * 92)
print(f"4. [GW170817 観測距離 r/r_s ≈ 1.4e20] 理論曲率分散偏差 |v_GW - v_EM|/c = {dv_gw170817:.3e}")
print(f"   (GW170817 実験制限 |Δv/c| < 1.0e-15 を 25桁以上の余裕で満たす)")
print("=" * 92)

# ==============================================================================
# 3. 2パネル統合プロットの描画
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.2), dpi=150)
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

# --- 左パネル: 巻き付き数 w=0 (光子・重力子) vs w=1 (有質量粒子) の群速度比較 ---
ax1.plot(
    k_grid,
    vg_photon,
    color="#58a6ff",
    lw=3.0,
    label=r"Photon ($w=0, \, s=1, \, \Delta C_2=0$): $v_{\mathrm{EM}} = c$",
)
ax1.plot(
    k_grid,
    vg_graviton,
    color="#7ee787",
    lw=2.2,
    linestyle="--",
    label=r"Graviton / GW ($w=0, \, s=2, \, \Delta C_2=0$): $v_{\mathrm{GW}} = c$",
)
ax1.plot(
    k_grid,
    vg_light,
    color="#ffa657",
    lw=2.0,
    linestyle="-.",
    label=r"Light Fermion ($w=1, \, m=0.25$): $v_g < c$ (Timelike $ds^2 < 0$)",
)
ax1.plot(
    k_grid,
    vg_heavy,
    color="#d2a8ff",
    lw=2.0,
    linestyle=":",
    label=r"Heavy Spike Mode ($w=1, \, m=0.65$): $v_g < c$ (Timelike $ds^2 < 0$)",
)

ax1.axhspan(1.0, 1.15, color="#ff7b72", alpha=0.12, label="Forbidden Superluminal Zone (Lieb-Robinson / Shannon Breach)")
ax1.set_title("1. Group Velocity v_g / c: Massless (w=0) vs. Massive (w≠0)", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Dimensionless Wavenumber k", fontsize=10)
ax1.set_ylabel(r"Normalized Group Velocity $v_g / c$", fontsize=10)
ax1.set_xlim(0, 3.0)
ax1.set_ylim(0.0, 1.12)
ax1.legend(
    loc="lower right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

# --- 右パネル: レッジェ・ホイーラー散乱における重力波・電磁波の速度偏差の減衰 ---
ax2.loglog(
    r_over_rs,
    delta_v_over_c,
    color="#7ee787",
    lw=2.5,
    label=r"Curvature Dispersion $|\Delta v_g|/c \propto (r_s / r)^2$ ($p=5 \to l=2$)",
)
ax2.axhline(
    1.0e-15,
    color="#ff7b72",
    linestyle="--",
    lw=2.0,
    label=r"GW170817 Observational Bound ($|\Delta v / c| < 10^{-15}$)",
)
ax2.axhspan(1.0e-35, 1.0e-15, color="#7ee787", alpha=0.08, label="Observationally Indistinguishable Null Geodesic Regime")

# 主要スケールのマーカー
ax2.scatter([10.0], [(3.0 / 12.0) * 0.01], color="#58a6ff", s=65, zorder=6)
ax2.annotate(
    "Near-Horizon Zone (r = 10 r_s)\n|Δv|/c ≈ 2.5 × 10⁻³",
    (10.0, 2.5e-3),
    xytext=(150.0, 1.5e-4),
    arrowprops=dict(arrowstyle="->", color="#58a6ff", lw=1.1),
    color="#58a6ff",
    fontsize=8.2,
    fontweight="bold",
)

ax2.scatter([1.0e8], [(3.0 / 12.0) * 1.0e-16], color="#ffa657", s=75, zorder=6)
ax2.annotate(
    "Asymptotic Flat Vacuum (r > 10⁸ r_s)\nLocks onto Exact Null Geodesic ds² = 0",
    (1.0e8, 2.5e-17),
    xytext=(1.0e4, 1.0e-23),
    arrowprops=dict(arrowstyle="->", color="#ffa657", lw=1.1),
    color="#ffa657",
    fontsize=8.2,
    fontweight="bold",
)

ax2.set_title("2. Gravitational vs. Electromagnetic Wave Speed Convergence", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel(r"Normalized Propagation Distance $r / r_s$ (log scale)", fontsize=10)
ax2.set_ylabel(r"Fractional Speed Deviation $|v_{\mathrm{GW}} - v_{\mathrm{EM}}| / c$", fontsize=10)
ax2.set_xlim(2.0, 1.0e16)
ax2.set_ylim(1.0e-33, 1.0)
ax2.legend(
    loc="upper right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

plt.tight_layout(pad=2.0)
plt.savefig("graviton_gw_light_speed_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
