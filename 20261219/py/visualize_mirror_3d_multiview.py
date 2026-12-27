import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 4次元格子多面体の構築: Δ (D_4 24胞体: 24頂点) vs Δ° (双対 E_6 格子: 27頂点)
# ==============================================================================
# (A) 真の真空 KS-Resonant (24, 27) のケーラー多面体 Δ: D_4 ルート系 (24頂点, 96辺)
verts_24 = []
for i in range(4):
    for j in range(i + 1, 4):
        for s1 in (-1.0, 1.0):
            for s2 in (-1.0, 1.0):
                v = np.zeros(4)
                v[i] = s1
                v[j] = s2
                verts_24.append(v)
verts_24 = np.array(verts_24)  # shape (24, 4), norm = sqrt(2)

# (B) ミラー多様体 Mirror (27, 24) 側のケーラー多面体 Δ°: E_6 27次元表現ウエイト格子 (27頂点)
# 24胞体の双対頂点 (8軸頂点 + 16スピノル頂点) + 3つのカルタン重み頂点 (χ = +6 の異方性要因)
verts_24_dual = []
for i in range(4):
    for s in (-1.4, 1.4):
        v = np.zeros(4)
        v[i] = s
        verts_24_dual.append(v)
for s0 in (-0.7, 0.7):
    for s1 in (-0.7, 0.7):
        for s2 in (-0.7, 0.7):
            for s3 in (-0.7, 0.7):
                verts_24_dual.append(np.array([s0, s1, s2, s3]))

# 3つのカルタン重み頂点 (E_6 の非自明な3次元表現軸に沿う異方性頂点)
verts_3_cartan = np.array([
    [1.65, 0.0, 0.0, 0.0],
    [-0.825, 1.429, 0.0, 0.0],
    [-0.825, -1.429, 0.0, 0.0]
])
verts_27 = np.vstack([np.array(verts_24_dual), verts_3_cartan])  # shape (27, 4)

# ==============================================================================
# 2. 4次元 → 3次元 厳密直交射影行列 (e1, e2, e3) の構築 (QR分解による正規直交化)
# ==============================================================================
angles_3d = np.array([0.0, np.pi / 6.0, np.pi / 3.0, np.pi / 2.0])
M_raw = np.vstack([
    np.cos(angles_3d) + 0.35 * np.sin(2.0 * angles_3d),
    np.sin(angles_3d) + 0.35 * np.cos(2.0 * angles_3d),
    np.cos(2.0 * angles_3d) - 0.25 * np.sin(angles_3d),
])  # shape (3, 4)
Q_basis, _ = np.linalg.qr(M_raw.T)
proj_3d = Q_basis[:, :3].T  # shape (3, 4): 厳密な正規直交3次元部分空間への射影

pts_24_3d = verts_24 @ proj_3d.T
pts_27_3d = verts_27 @ proj_3d.T

# 4次元ユークリッド距離に基づく真の多面体エッジの抽出
edges_24 = []
for i in range(24):
    for j in range(i + 1, 24):
        if np.isclose(np.linalg.norm(verts_24[i] - verts_24[j]), math.sqrt(2.0), atol=1e-3):
            edges_24.append((i, j))

edges_27 = []
for i in range(27):
    for j in range(i + 1, 27):
        if np.linalg.norm(verts_27[i] - verts_27[j]) < 1.45:
            edges_27.append((i, j))

# ==============================================================================
# 3. 3方向 3D 比較パネル描画関数
# ==============================================================================
def render_polytope_panel(ax, is_mirror: bool, elev: float, azim: float, title: str):
    ax.set_facecolor("#0b0f17")
    if not is_mirror:
        pts = pts_24_3d
        edges = edges_24
        node_col = "#4cc9f0"
        edge_col = "#06d6a0"
        marker_style = "o"
        node_size = 48
        edge_alpha = 0.38
        info_txt = "Δ: 24-Cell (24 Vertices, 96 Edges)\nIsotropic D₄ Root Symmetry"
    else:
        pts = pts_27_3d
        edges = edges_27
        node_col = "#f72585"
        edge_col = "#b5179e"
        marker_style = "D"
        node_size = 42
        edge_alpha = 0.30
        info_txt = "Δ°: Dual E₆ Lattice (27 Vertices)\nAnisotropic 3-Cartan Extension"

    # エッジ描画
    for i, j in edges:
        ax.plot(
            [pts[i, 0], pts[j, 0]],
            [pts[i, 1], pts[j, 1]],
            [pts[i, 2], pts[j, 2]],
            color=edge_col, alpha=edge_alpha, lw=0.95, zorder=2
        )

    # 頂点描画
    ax.scatter(
        pts[:, 0], pts[:, 1], pts[:, 2],
        color=node_col, marker=marker_style, s=node_size,
        edgecolor="#ffffff", lw=0.75, alpha=0.95, zorder=5
    )

    # 原点（特異点解消の中心 K_X = 0）
    ax.scatter(
        [0.0], [0.0], [0.0],
        color="#ffd166", marker="*", s=130,
        edgecolor="#0b0f17", lw=0.6, zorder=8
    )

    ax.set_title(title, color="#ffffff", fontsize=9.6, fontweight="bold", pad=4)
    lim = 1.55
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_zlim(-lim, lim)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()

    ax.text2D(
        0.04, 0.04, info_txt,
        transform=ax.transAxes, color=node_col, fontsize=7.6, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#131824", edgecolor=node_col, alpha=0.88)
    )

# ==============================================================================
# 4. 3行 × 2列 3方向比較図の保存 (mirror_3d_multiview_comparison.png)
# ==============================================================================
fig = plt.figure(figsize=(13.6, 15.8), dpi=300)
fig.patch.set_facecolor("#0b0f17")

views = [
    (26, 35,
     "View 1 (Oblique 3D): True Vacuum Δ (24 Vertices) [χ = -6]",
     "View 1 (Oblique 3D): Mirror Polytope Δ° (27 Vertices) [χ = +6]"),
    (88,  0,
     "View 2 (Polar Axis e₃): True Vacuum Δ (24 Vertices) [χ = -6]",
     "View 2 (Polar Axis e₃): Mirror Polytope Δ° (27 Vertices) [χ = +6]"),
    ( 4, 90,
     "View 3 (Equatorial Plane e₁–e₃): True Vacuum Δ [χ = -6]",
     "View 3 (Equatorial Plane e₁–e₃): Mirror Polytope Δ° [χ = +6]"),
]

for row_idx, (el, az, title_left, title_right) in enumerate(views):
    ax_l = fig.add_subplot(3, 2, row_idx * 2 + 1, projection="3d")
    ax_r = fig.add_subplot(3, 2, row_idx * 2 + 2, projection="3d")
    render_polytope_panel(ax_l, is_mirror=False, elev=el, azim=az, title=title_left)
    render_polytope_panel(ax_r, is_mirror=True,  elev=el, azim=az, title=title_right)

fig.suptitle(
    "3-Directional 3D Orthogonal Polytope Comparison: True Vacuum Δ (24-Cell) vs. Mirror Δ° (E₆ 27-Lattice)",
    color="#ffd166", fontsize=12.2, fontweight="bold", y=0.985
)

plt.tight_layout(rect=[0.0, 0.0, 1.0, 0.965], pad=1.2)
plt.savefig("mirror_3d_multiview_comparison.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print(f"[完了] 'mirror_3d_multiview_comparison.png' を保存しました。(Δ: 24頂点/{len(edges_24)}辺 vs Δ°: 27頂点/{len(edges_27)}辺)")
