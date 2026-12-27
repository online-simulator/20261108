import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from mpl_toolkits.mplot3d import Axes3D

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. カラビ・ヤウ断面 (z1^5 + z2^5 = 1) の厳密パッチ生成関数 (複素射影位相の対比)
# ==============================================================================
n_deg = 5
u_grid = np.linspace(-0.82, 0.82, 26)
v_grid = np.linspace(0.0, 0.5 * np.pi, 26)
U, V = np.meshgrid(u_grid, v_grid)
W_complex = U + 1j * V

cosh_part = np.cosh(W_complex) ** (2.0 / n_deg)
sinh_part = (-1j * np.sinh(W_complex)) ** (2.0 / n_deg)
ls = LightSource(azdeg=315, altdeg=42)

def render_cy_panel(ax, is_mirror: bool, elev: float, azim: float, title: str):
    ax.set_facecolor("#0b0f17")
    if not is_mirror:
        # 真の真空側位相: χ = -6 (左巻き負位相, トッド体積スケール = 1.0, 射影角 α = 0.48)
        scale_vol = 1.0
        alpha_mix = 0.48
        chirality = -1.0
        cmap = plt.cm.turbo
    else:
        # ミラー共役側位相: χ = +6 (右巻き正位相, 体積比 sqrt(27/24), 射影角 π/2 - α)
        scale_vol = math.sqrt(27.0 / 24.0)
        alpha_mix = (0.5 * math.pi) - 0.48
        chirality = +1.0
        cmap = plt.cm.cool

    for k1 in range(n_deg):
        exp1 = np.exp(2j * np.pi * k1 / n_deg)
        z1 = exp1 * cosh_part
        for k2 in range(n_deg):
            exp2 = np.exp(2j * np.pi * k2 / n_deg)
            z2 = exp2 * sinh_part

            if is_mirror:
                z1, z2 = np.conj(z2), np.conj(z1)

            X = scale_vol * np.real(z1)
            Y = scale_vol * np.real(z2)
            Z = scale_vol * (np.imag(z1) * math.cos(alpha_mix) + np.imag(z2) * math.sin(alpha_mix))

            W4 = -np.imag(z1) * math.sin(alpha_mix) + np.imag(z2) * math.cos(alpha_mix)
            twist = np.cos(7.0 * V + chirality * 2.0 * np.pi * (k1 - k2) / n_deg)
            phase_color = np.clip(0.5 + 0.35 * np.tanh(W4) + 0.15 * twist, 0.05, 0.95)

            rgb = ls.shade_rgb(cmap(phase_color), Z, vert_exag=0.4, blend_mode="soft")
            ax.plot_surface(
                X, Y, Z, facecolors=rgb, shade=False,
                rstride=1, cstride=1, linewidth=0, antialiased=True, alpha=0.96
            )

    ax.set_title(title, color="#ffffff", fontsize=9.5, fontweight="bold", pad=4)
    lim = 1.28
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-lim, lim)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()

# ==============================================================================
# 2. 3行 × 2列 3方向比較図の描画 (mirror_quintic_section_comparison.png)
# ==============================================================================
fig = plt.figure(figsize=(13.6, 15.8), dpi=300)
fig.patch.set_facecolor("#0b0f17")

views = [
    (26, 35,
     "View 1 (Oblique): Quintic Section (z₁, z₂) [α = 0.48, χ = -6]",
     "View 1 (Oblique): Conjugate Section (z̄₂, z̄₁) [α' = π/2 - α, χ = +6]"),
    (82,  0,
     "View 2 (Polar Axis): Quintic Section (z₁, z₂) [Left-Handed Phase]",
     "View 2 (Polar Axis): Conjugate Section (z̄₂, z̄₁) [Right-Handed Phase]"),
    ( 6, 90,
     "View 3 (Equatorial): Quintic Section (z₁, z₂) [X-Z Projection]",
     "View 3 (Equatorial): Conjugate Section (z̄₂, z̄₁) [Rotated Projection]"),
]

for row_idx, (el, az, title_left, title_right) in enumerate(views):
    ax_l = fig.add_subplot(3, 2, row_idx * 2 + 1, projection="3d")
    ax_r = fig.add_subplot(3, 2, row_idx * 2 + 2, projection="3d")
    render_cy_panel(ax_l, is_mirror=False, elev=el, azim=az, title=title_left)
    render_cy_panel(ax_r, is_mirror=True,  elev=el, azim=az, title=title_right)

fig.suptitle(
    "Auxiliary 3D Comparison: Complex Cross-Section (z₁⁵ + z₂⁵ = 1) Under Conjugate 4D Projection",
    color="#ffd166", fontsize=12.2, fontweight="bold", y=0.985
)

plt.tight_layout(rect=[0.0, 0.0, 1.0, 0.965], pad=1.2)
plt.savefig("mirror_quintic_section_comparison.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("[完了] 'mirror_quintic_section_comparison.png' を保存しました。")
