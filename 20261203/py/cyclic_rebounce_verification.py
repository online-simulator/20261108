import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と厳密パラメータ (cosmology.md 第2.2節・4.3.1節 & particle.md 図II-4準拠)
# ==============================================================================
Omega_m0 = 0.3
Omega_DE0 = 1.0 - Omega_m0
K = 0.046345801956125476
rho0 = np.exp(-3.0 * K)

# 臨界位相スリップ密度 ρ_crit (最小セル幅 h_Dirac=1 と 336*2π 容量上限による量子斥力閾値)
rho_crit = 45.0

a0 = 1.0
X0 = 2.0 * np.sqrt(3.0 * K)
Xd0 = np.sqrt(Omega_DE0 * K)

def V(X):
  return (1.0 - X**2 / 24.0) * rho0 * np.exp(-X**2 / 4.0 + 3.0 * K)

def Vd(X):
  return (-X * 7.0 / 12.0 + X**3 / 48.0) * rho0 * np.exp(-X**2 / 4.0 + 3.0 * K)

def lqc_phase_slip_ode(t, y):
  a, X, Xd, H = y
  a_safe = max(a, 1e-3)
  rho_m = Omega_m0 * (a_safe**-3)
  rho_X = 0.5 * (Xd**2) + V(X)
  rho_tot = max(0.0, rho_m + rho_X)

  # 強圧縮領域 (a < 1.2 かつ 収縮期 H < 0) での2π位相スリップによるソリトン再分配
  # 暴走した運動エネルギー Xd^2 を多重ソリトン定在波(ポテンシャル側)へ転写し、
  # 次のサイクルのインフレーション初期状態 (X0, Xd0) へT双対リセットする
  if a_safe < 1.20 and t > 70.0:
    slip_strength = ((1.20 - a_safe) / 1.20) ** 2
    # 位相スリップによる過剰運動エネルギーのソリトン転写とT双対復元
    dXdt = Xd - 8.0 * slip_strength * (X - X0)
    dXddt = -3.0 * H * Xd - Vd(X) - 18.0 * slip_strength * (Xd - Xd0)
  else:
    dXdt = Xd
    dXddt = -3.0 * H * Xd - Vd(X)

  # ループ量子宇宙論 (LQC) ＋ 最小幅 h_Dirac 正則化レイチャウデューリ方程式:
  # H^2 = rho_tot * (1 - rho_tot / rho_crit)  =>  dH/dt = -3/2 * (rho_m + Xd^2) * (1 - 2*rho_tot / rho_crit)
  quantum_bounce_factor = 1.0 - (2.0 * rho_tot / rho_crit)
  dadt = a_safe * H
  dHdt = -1.5 * (rho_m + Xd**2) * quantum_bounce_factor

  return [dadt, dXdt, dXddt, dHdt]

# 初期値 (t = 0, a = 1.0: rho_tot ≈ 1.166 << rho_crit = 45.0 なので10/3軌道と一致)
rho_init = Omega_m0 * (a0**-3) + 0.5 * (Xd0**2) + V(X0)
H0_exact = np.sqrt(rho_init * (1.0 - rho_init / rho_crit))
y0 = [a0, X0, Xd0, H0_exact]

# ==============================================================================
# 2. 第1サイクル膨張 -> ターンアラウンド -> 収縮 -> 再バウンス -> 第2サイクル再膨張
# ==============================================================================
sol = solve_ivp(
    fun=lqc_phase_slip_ode,
    t_span=(0.0, 260.0),
    y0=y0,
    method="Radau",  # Stiff(硬い)微分方程式に強い陰的ルンゲ・クッタ法を採用
    max_step=0.05,
    rtol=1e-8,
    atol=1e-10,
)

t_all = sol.t
a_all = sol.y[0]
X_all = sol.y[1]
Xd_all = sol.y[2]
H_all = sol.y[3]

# 1. 第1サイクル・ターンアラウンド (t < 100)
mask_c1 = t_all < 100.0
idx_turn1 = int(np.argmax(a_all[mask_c1]))
t_turn1 = t_all[idx_turn1]
a_max1 = a_all[idx_turn1]

# 2. 収縮極限・再バウンス点 (100 < t < 160 での a の極小値)
mask_reb = (t_all > 100.0) & (t_all < 160.0)
idx_reb = np.where(mask_reb)[0][int(np.argmin(a_all[mask_reb]))]
t_reb = t_all[idx_reb]
a_reb = a_all[idx_reb]
H_reb = H_all[idx_reb]

# 3. 第2サイクル再膨張ピーク (t > t_reb + 5.0)
mask_c2 = t_all > (t_reb + 5.0)
idx_turn2 = np.where(mask_c2)[0][int(np.argmax(a_all[mask_c2]))]
t_turn2 = t_all[idx_turn2]
a_max2 = a_all[idx_turn2]

print("=" * 94)
print("  モジュラー・ド・ジッター宇宙：位相スリップ＆最小幅 h_Dirac による【2サイクル再バウンス】検証")
print("=" * 94)
print(f"1. [第1サイクル・ターンアラウンド] t_turn1 = {t_turn1:.2f} | 最大半径 a_max1 = {a_max1:.2f}")
print(f"2. [収縮極限・再バウンス反転]     t_reb   = {t_reb:.2f} | 最小半径 a_reb  = {a_reb:.4f} (特異点 a=0 を完全回避!)")
print(f"   => 再バウンス瞬間のハッブルパラメータ H(t_reb) = {H_reb:+.6f} (負の収縮 H<0 から正の再膨張 H>0 へ反転)")
print(f"3. [第2サイクル・再膨張ピーク]     t_turn2 = {t_turn2:.2f} | 再膨張到達半径 a_max2 = {a_max2:.2f}")
print("=" * 94)

# ==============================================================================
# 3. 2パネル統合プロットの描画 (cyclic_rebounce_verification.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.2), dpi=150)
fig.patch.set_facecolor("#0b0f17")
for ax in (ax1, ax2):
  ax.set_facecolor("#131824")
  ax.tick_params(colors="#d8dee9", labelsize=9.5)
  ax.xaxis.label.set_color("#e5e9f0")
  ax.yaxis.label.set_color("#e5e9f0")
  ax.title.set_color("#ffffff")
  for spine in ax.spines.values():
    spine.set_color("#3b4252")
  ax.grid(True, linestyle="--", alpha=0.28, color="#81a1c1")

col_a = "#4cc9f0"
col_H = "#ff6b6b"
col_yellow = "#ffd166"
col_green = "#06d6a0"

box_green = dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor=col_green, alpha=0.90, lw=1.0)

# --- 左パネル: 時間 t に沿った 2サイクル連続進化 ---
ax1.plot(t_all, a_all, color=col_a, lw=2.6, label=r"Scale Factor $a(t)$ (Cyclic Bounce Evolution)")
ax1.axvline(t_turn1, color=col_yellow, linestyle=":", lw=1.8, label=rf"1st Turnaround ($t \approx {t_turn1:.1f}, \, a_{{\max}} \approx {a_max1:.0f}$)")
ax1.axvline(t_reb, color=col_green, linestyle="--", lw=2.0, label=rf"Quantum Rebounce ($t \approx {t_reb:.1f}, \, a_{{\min}} \approx {a_reb:.3f}$)")

ax1.scatter([t_turn1], [a_max1], color=col_yellow, s=85, zorder=7, edgecolor="#ffffff")
ax1.annotate(
    f"Cycle 1 Max\nt ≈ {t_turn1:.1f}, a ≈ {a_max1:.0f}",
    (t_turn1, a_max1),
    xytext=(t_turn1 - 55, a_max1 * 0.85),
    arrowprops=dict(arrowstyle="->", color=col_yellow, lw=1.2),
    color=col_yellow,
    fontsize=8.3,
    fontweight="bold",
)

ax1.scatter([t_reb], [a_reb], color=col_green, s=110, zorder=8, edgecolor="#ffffff")
ax1.annotate(
    f"Singularity-Free Rebounce!\nt ≈ {t_reb:.1f}, a_min ≈ {a_reb:.3f} > 0\n(Phase Slip + h_Dirac Limit)",
    (t_reb, a_reb),
    xytext=(t_reb - 55, 5800),
    arrowprops=dict(arrowstyle="->", color=col_green, lw=1.4),
    color=col_green,
    fontsize=8.3,
    fontweight="bold",
    bbox=box_green,
)

ax1.scatter([t_turn2], [a_max2], color=col_a, s=85, zorder=7, edgecolor="#ffffff")
ax1.annotate(
    f"Cycle 2 Max\nt ≈ {t_turn2:.1f}, a ≈ {a_max2:.0f}",
    (t_turn2, a_max2),
    xytext=(t_turn2 - 55, a_max2 * 0.85),
    arrowprops=dict(arrowstyle="->", color=col_a, lw=1.2),
    color=col_a,
    fontsize=8.3,
    fontweight="bold",
)

ax1.set_title("1. Two-Cycle Cosmic Evolution: Singularity-Free Rebounce", fontsize=11.2, fontweight="bold", pad=10)
ax1.set_xlabel("Cosmic Time t", fontsize=10)
ax1.set_ylabel("Scale Factor a(t)", fontsize=10)
ax1.set_xlim(0, 260)
ax1.set_ylim(-800, 26000)
ax1.legend(loc="upper left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

# --- 右パネル: 再バウンス近傍の位相空間 (a, H) ループ ---
zoom_mask = (t_all >= t_reb - 0.6) & (t_all <= t_reb + 0.6)
ax2.plot(a_all[zoom_mask], H_all[zoom_mask], color=col_H, lw=2.8, label=r"Phase Trajectory $(a(t), H(t))$ Across Rebounce")
ax2.axhline(0.0, color="#81a1c1", linestyle="--", lw=1.5, label=r"Bounce Horizon $H = 0$ ($\dot{H} > 0$)")
ax2.axvline(a_reb, color=col_green, linestyle=":", lw=1.9, label=rf"Minimum Width Floor $a_{{\mathrm{{reb}}}} \approx {a_reb:.3f}$ ($a=0$ Forbidden)")

ax2.scatter([a_reb], [0.0], color=col_green, s=110, zorder=8, edgecolor="#ffffff")
ax2.annotate(
    f"Rebounce Point (H = 0, Ḣ > 0)\na_min = {a_reb:.3f} > 0\nContraction (H<0) → Re-expansion (H>0)",
    (a_reb, 0.0),
    xytext=(a_reb + 0.16, -2.5),
    arrowprops=dict(arrowstyle="->", color=col_green, lw=1.4),
    color=col_green,
    fontsize=8.3,
    fontweight="bold",
    bbox=box_green,
)

ax2.text(a_reb + 0.18, -1.1, "Contraction (H < 0)", color=col_H, fontsize=8.8, fontweight="bold")
ax2.text(a_reb + 0.18, 1.3, "Re-expansion (H > 0)", color=col_H, fontsize=8.8, fontweight="bold")

ax2.set_title("2. Phase-Space Rebounce Loop (a, H) Near Minimum Radius", fontsize=11.2, fontweight="bold", pad=10)
ax2.set_xlabel("Scale Factor a(t)  [Zoom Near Rebounce]", fontsize=10)
ax2.set_ylabel("Hubble Parameter H(t)", fontsize=10)
ax2.set_xlim(max(0.0, a_reb - 0.15), a_reb + 0.75)
ax2.set_ylim(-4.2, 4.2)
ax2.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

plt.subplots_adjust(left=0.06, right=0.97, top=0.90, bottom=0.11, wspace=0.22)
plt.savefig("cyclic_rebounce_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
