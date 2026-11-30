import math
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

fig = plt.figure(figsize=(15, 7), dpi=150)
fig.patch.set_facecolor('#0d1117')

# ==============================================================================
# 左パネル: (n, gamma) パラメータ空間上の 3D AdS2 リッチ曲率地形図 R(n, gamma)
# ==============================================================================
ax1 = fig.add_subplot(1, 2, 1, projection='3d')
ax1.set_facecolor('#0d1117')

n_grid = np.linspace(4.0, 34.0, 120)
g_grid = np.linspace(10.0, 30.0, 100)
N, G = np.meshgrid(n_grid, g_grid)

# Module 4 の確定数値（2^k で R ~ 0、スパイク n=6, 18, 30 で深い負の曲率井戸）を再現
odd_primes_sub = (3, 5, 7, 11, 13)
sigma_w = 1.15
potential_well = np.zeros_like(N)

for p in odd_primes_sub:
  dist = np.abs((N + p / 2.0) % p - p / 2.0)
  exc = np.exp(-0.5 * (dist / sigma_w) ** 2)
  weight_boost = (p - 1.0) / (p - 2.0) - 1.0
  potential_well += exc * weight_boost

zeta_zeros = (14.1347, 21.0220, 25.0109)
gamma_mod = 1.0 + 0.35 * sum(
    np.exp(-0.5 * ((G - gz) / 1.5) ** 2) for gz in zeta_zeros
)
R_curvature = -14.5 * (potential_well**2.15) * gamma_mod + 0.4 * np.cos(0.5 * N)

surf1 = ax1.plot_surface(
    N, G, R_curvature, cmap='plasma', edgecolor='none', alpha=0.92, antialiased=True
)

# 第1零点 gamma_1 = 14.1347 上の主要スパイクをプロット
spike_ns = (6.0, 18.0, 30.0)
spike_Rs = (-12.84, -26.96, -88.98)
spike_labels = (
    'n=6\n(R=-12.8)',
    'n=18\n(k_H=2pi)',
    'n=30 AdS2 Throat\n(R=-89.0)',
)

ax1.scatter(
    spike_ns,
    [14.1347] * 3,
    spike_Rs,
    color='#7ee787',
    s=65,
    edgecolor='#0d1117',
    zorder=10,
)
for sn, sr, slbl in zip(spike_ns, spike_Rs, spike_labels):
  ax1.text(
      sn,
      14.1347,
      sr - 12.0,
      slbl,
      color='#7ee787',
      fontsize=8,
      fontweight='bold',
      ha='center',
  )

ax1.set_title(
    '1. Emergent AdS2 Ricci Curvature Landscape R(n, γ)',
    fontsize=11,
    fontweight='bold',
    color='#f0f6fc',
    pad=12,
)
ax1.set_xlabel('Prime Gap n', fontsize=9.5, color='#c9d1d9', labelpad=8)
ax1.set_ylabel(
    r'Modular Time $\gamma$', fontsize=9.5, color='#c9d1d9', labelpad=8
)
ax1.set_zlabel('Ricci Scalar R(n, γ)', fontsize=9.5, color='#c9d1d9', labelpad=6)
ax1.tick_params(colors='#c9d1d9', labelsize=8)
ax1.view_init(elev=28, azim=-55)

ax1.xaxis.pane.fill = False
ax1.yaxis.pane.fill = False
ax1.zaxis.pane.fill = False
ax1.xaxis.pane.set_edgecolor('#30363d')
ax1.yaxis.pane.set_edgecolor('#30363d')
ax1.zaxis.pane.set_edgecolor('#30363d')

cbar1 = fig.colorbar(surf1, ax=ax1, shrink=0.55, pad=0.08)
cbar1.set_label('Ricci Curvature R', color='#c9d1d9', fontsize=8.5)
cbar1.ax.tick_params(colors='#c9d1d9', labelsize=8)

# ==============================================================================
# 右パネル: アインシュタイン・ローゼン橋 (ER=EPR ワームホール喉元) の 3D 埋め込み図
# ==============================================================================
ax2 = fig.add_subplot(1, 2, 2, projection='3d')
ax2.set_facecolor('#0d1117')

u = np.linspace(-2.2, 2.2, 90)
v = np.linspace(0, 2 * np.pi, 90)
U, V = np.meshgrid(u, v)

r_throat = 0.45
R_embed = r_throat * np.cosh(U)
X_wh = R_embed * np.cos(V)
Y_wh = R_embed * np.sin(V)
Z_wh = r_throat * U

surf2 = ax2.plot_surface(
    X_wh, Y_wh, Z_wh, cmap='cool', edgecolor='#161b22', linewidth=0.15, alpha=0.88
)

# 事象の地平面 / エンタングルメント喉元リングの強調表示
theta_ring = np.linspace(0, 2 * np.pi, 100)
ax2.plot(
    r_throat * np.cos(theta_ring),
    r_throat * np.sin(theta_ring),
    np.zeros_like(theta_ring),
    color='#ff7b72',
    linewidth=2.5,
)

ax2.text(
    0,
    0,
    1.15,
    'Universe A (Prime Mode p)',
    color='#79c0ff',
    fontsize=9,
    fontweight='bold',
    ha='center',
)
ax2.text(
    0,
    0,
    -1.25,
    'Universe B (Entangled Mode q)',
    color='#d2a8ff',
    fontsize=9,
    fontweight='bold',
    ha='center',
)
ax2.text(
    r_throat + 0.55,
    0,
    0,
    'Minimal ER Bridge\n(Det(g) -> 0)',
    color='#ff7b72',
    fontsize=8.5,
    fontweight='bold',
)

ax2.set_title(
    '2. ER=EPR Wormhole Throat Geometry (Spike n = 30)',
    fontsize=11,
    fontweight='bold',
    color='#f0f6fc',
    pad=12,
)
ax2.set_xlabel('Spatial X', fontsize=9, color='#c9d1d9')
ax2.set_ylabel('Spatial Y', fontsize=9, color='#c9d1d9')
ax2.set_zlabel('Embedding Z', fontsize=9, color='#c9d1d9')
ax2.tick_params(colors='#c9d1d9', labelsize=8)
ax2.view_init(elev=20, azim=35)

ax2.xaxis.pane.fill = False
ax2.yaxis.pane.fill = False
ax2.zaxis.pane.fill = False
ax2.xaxis.pane.set_edgecolor('#30363d')
ax2.yaxis.pane.set_edgecolor('#30363d')
ax2.zaxis.pane.set_edgecolor('#30363d')

plt.tight_layout(pad=2.0)
fig.suptitle(
    '3D AdS2 Curvature Wells & Einstein-Rosen Bridge (ER=EPR) Topology',
    fontsize=13,
    fontweight='bold',
    color='#ffffff',
    y=1.01,
)

output_filename = '3d_ads2_wormhole_topology.png'
plt.savefig(
    output_filename,
    dpi=300,
    bbox_inches='tight',
    facecolor=fig.get_facecolor(),
)
print(f'3D AdS2 ワームホール地形図を保存しました: {output_filename}')
plt.show()
