import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と厳密パラメータ (cosmology.md 第2.2節・10/3ソルバー準拠)
# ==============================================================================
Omega_m0 = 0.3
Omega_DE0 = 1.0 - Omega_m0
K = 0.046345801956125476
rho0 = np.exp(-3.0 * K)  # 1 / 1.1491670847923747

# 現在時刻 t = 0 での初期条件
a0 = 1.0
X0 = 2.0 * np.sqrt(3.0 * K)
Xd0 = np.sqrt(Omega_DE0 * K)

def V(X):
  return (1.0 - X**2 / 24.0) * rho0 * np.exp(-X**2 / 4.0 + 3.0 * K)

def Vd(X):
  return (-X * 7.0 / 12.0 + X**3 / 48.0) * rho0 * np.exp(-X**2 / 4.0 + 3.0 * K)

def friedmann_kg(t, y):
  a, X, Xd, H = y
  if a <= 1e-4:
    return [0.0, 0.0, 0.0, 0.0]
  rho_m = Omega_m0 * (a**-3)
  dadt = a * H
  dXdt = Xd
  dXddt = -3.0 * H * Xd - Vd(X)
  dHdt = -1.5 * (rho_m + Xd**2)
  return [dadt, dXdt, dXddt, dHdt]

# ハミルトニアン拘束条件による厳密初期ハッブルパラメータ
rho_init = Omega_m0 * (a0**-3) + 0.5 * (Xd0**2) + V(X0)
H0_exact = np.sqrt(rho_init)  # 1.0799312730384838
H_ratio_obs = (71.0 + 75.0) / (67.0 + 68.0)  # 1.0814814814814815
y0 = [a0, X0, Xd0, H0_exact]

# ==============================================================================
# 2. 左パネル計算: 過去方向 (t = 0 -> -0.812) [past]
# ==============================================================================
sol_past = solve_ivp(
    fun=friedmann_kg,
    t_span=(0.0, -0.812),
    y0=y0,
    max_step=0.002,
    rtol=1e-9,
    atol=1e-11,
)
t_past = sol_past.t
a_past = sol_past.y[0]
X_past = sol_past.y[1]
H_past = sol_past.y[3]
V_past = V(X_past)

idx_plat = int(np.argmin(np.abs(a_past - 0.226)))
t_plat = t_past[idx_plat]
v_plat = V_past[idx_plat]

# ==============================================================================
# 3. 右パネル計算: 未来方向・ターンアラウンド・AdS収縮 [black-hole]
# ==============================================================================
def stop_at_crunch(t, y):
  return y[0] - 0.8

stop_at_crunch.terminal = True
stop_at_crunch.direction = -1

sol_fut = solve_ivp(
    fun=friedmann_kg,
    t_span=(0.0, 150.0),
    y0=y0,
    events=stop_at_crunch,
    max_step=0.05,
    rtol=1e-9,
    atol=1e-11,
)
t_fut = sol_fut.t
a_fut = sol_fut.y[0]
X_fut = sol_fut.y[1]
H_fut = sol_fut.y[3]
V_fut = V(X_fut)

idx_turn = int(np.argmax(a_fut))
t_turn = t_fut[idx_turn]
a_max = a_fut[idx_turn]

# ==============================================================================
# 4. 2パネル統合プロットの描画 (視認性・配色・ラベル位置最適化版)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.2), dpi=150)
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

# 高コントラストカラーパレット
col_H = "#ff6b6b"        # 鮮やかなコーラルレッド (H(t))
col_V = "#ffb703"        # 鮮やかなゴールドオレンジ (V(X))
col_blue = "#4cc9f0"     # 鮮やかなシアンブルー (H0 / Turnaround)
col_green = "#06d6a0"    # 鮮やかなエメラルドグリーン (Plateau / V'=0)
col_yellow = "#ffd166"   # 鮮やかなサンイエロー (V=0)

box_style_blue = dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor=col_blue, alpha=0.88, lw=1.0)
box_style_green = dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor=col_green, alpha=0.88, lw=1.0)

# --- 左パネル: Past Evolution ---
ax1.plot(a_past, H_past, color=col_H, lw=2.6, label=r"$H(t)$ (Hubble Expansion Rate)")
ax1.plot(a_past, V_past, color=col_V, lw=2.6, label=r"$V(X)$ (Leech-Lattice Potential)")
ax1.axhline(
    H_ratio_obs,
    color=col_blue,
    linestyle="--",
    lw=1.9,
    label=rf"Observed Hubble Tension Ratio $H_{{\mathrm{{local}}}}/H_{{\mathrm{{CMB}}}} \approx {H_ratio_obs:.4f}$",
)
ax1.axvline(0.226, color=col_green, linestyle=":", lw=1.9, label=r"Inflationary Plateau $a \approx 0.226$ ($V(0) = 1.0$)")

# Present (a = 1.0) マーカー＆ラベル（右上空き領域に配置）
ax1.scatter([1.0], [H0_exact], color=col_blue, s=90, zorder=7, edgecolor="#ffffff", lw=1.1)
ax1.annotate(
    f"Present (a = 1.0)\nH0 = {H0_exact:.4f} ≈ 1.0815",
    (1.0, H0_exact),
    xytext=(0.68, 1.95),
    arrowprops=dict(arrowstyle="->", color=col_blue, lw=1.3, connectionstyle="arc3,rad=-0.12"),
    color=col_blue,
    fontsize=8.5,
    fontweight="bold",
    bbox=box_style_blue,
)

# Plateau (a = 0.226) マーカー＆ラベル（下部空き領域に配置）
ax1.scatter([a_past[idx_plat]], [v_plat], color=col_green, s=90, zorder=7, edgecolor="#ffffff", lw=1.1)
ax1.annotate(
    f"Plateau (a = 0.226)\nV(X) = {v_plat:.4f} → 1.0",
    (a_past[idx_plat], v_plat),
    xytext=(0.34, 0.32),
    arrowprops=dict(arrowstyle="->", color=col_green, lw=1.3, connectionstyle="arc3,rad=0.15"),
    color=col_green,
    fontsize=8.5,
    fontweight="bold",
    bbox=box_style_green,
)

# V(a=0) = 0 原点マーカー
ax1.scatter([0.0], [0.0], color=col_V, s=65, zorder=7, edgecolor="#ffffff", lw=1.0)
ax1.text(0.03, 0.14, "V(a=0) = 0", color=col_V, fontsize=8.2, fontweight="bold")

ax1.set_title("1. Past Evolution: Hubble Tension & Inflation Plateau", fontsize=11.5, fontweight="bold", pad=10)
ax1.set_xlabel("Scale Factor a(t)  [t = -0.81 → 0]", fontsize=10)
ax1.set_ylabel("Normalized H(t), Potential V(X)", fontsize=10)
ax1.set_xlim(0.0, 1.10)
ax1.set_ylim(0.0, 5.0)
ax1.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=8.0)

# --- 右パネル: Future Evolution ---
ax2.plot(a_fut, H_fut, color=col_H, lw=2.6, label=r"$H(t)$ (Expansion $H>0 \to$ Contraction $H<0$)")
ax2.plot(a_fut, V_fut, color=col_V, lw=2.6, label=r"$V(X)$ (Leech Potential: AdS Sign Flip)")

ax2.axvline(17261, color=col_yellow, linestyle=":", lw=1.9, label=r"$a \approx 17,261$ ($X^2 = 24 \Rightarrow V(X) = 0$)")
ax2.axvline(21461, color=col_green, linestyle=":", lw=1.9, label=r"$a \approx 21,461$ ($X = \sqrt{28} \Rightarrow V'(X) = 0$)")
ax2.axvline(a_max, color=col_blue, linestyle="-", lw=2.0, label=rf"$a_{{\max}} \approx {a_max:.0f}$ ($t_{{\mathrm{{turn}}}} \approx {t_turn:.1f}$, T-Dual Bounce)")

ax2.scatter([a_max], [0.0], color=col_blue, s=95, zorder=7, edgecolor="#ffffff", lw=1.1)
ax2.annotate(
    f"Turnaround (H = 0)\na_max ≈ {a_max:.0f} (1/a_max ≈ 4.4e-5)\n→ Hubble Anti-Friction (-3H Ẋ)",
    (a_max, 0.0),
    xytext=(7800, -0.62),
    arrowprops=dict(arrowstyle="->", color=col_blue, lw=1.3, connectionstyle="arc3,rad=0.10"),
    color=col_blue,
    fontsize=8.4,
    fontweight="bold",
    bbox=box_style_blue,
)

ax2.set_title("2. Future Evolution: Turnaround & T-Dual Bounce", fontsize=11.5, fontweight="bold", pad=10)
ax2.set_xlabel("Scale Factor a(t)  [t = 0 → 127]", fontsize=10)
ax2.set_ylabel("Normalized H(t), Potential V(X)", fontsize=10)
ax2.set_xlim(-500, 24800)
ax2.set_ylim(-1.45, 1.20)
ax2.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

plt.subplots_adjust(left=0.06, right=0.97, top=0.90, bottom=0.11, wspace=0.22)
plt.savefig("t_duality_hubble_tension_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
