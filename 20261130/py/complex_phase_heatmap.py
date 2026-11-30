import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 複素平面 s = sigma + i * gamma のグリッド設定
sigma = np.linspace(-0.5, 1.5, 300)
gamma = np.linspace(0.0, 35.0, 400)
SIGMA, GAMMA = np.meshgrid(sigma, gamma)
S = SIGMA + 1j * GAMMA

# 奇素数基底と局所ウェイト C2(n) の複素干渉場の構築
odd_primes = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31)
C2 = 0.660162

evens = np.arange(2, 62, 2)
W_total = np.zeros_like(S, dtype=complex)

for n in evens:
  temp = int(n)
  while temp % 2 == 0:
    temp //= 2
  trans = 1.0
  prod_p = 1.0
  for p in odd_primes:
    if temp % p == 0:
      trans *= (p - 1.0) / (p - 2.0)
      prod_p *= p
      while temp % p == 0:
        temp //= p
  env = math.exp(-0.04 * n)
  W_total += env * (C2 * trans) * (prod_p ** (-(S - 0.5)))

# 基底真空からの干渉偏差（強度と偏角）
W_norm = W_total / np.mean(np.abs(W_total))
diff_field = W_norm - 1.0
intensity = np.log10(np.abs(diff_field) ** 2 + 1e-4)
phase = np.angle(diff_field)

# リーマンゼータ関数の非自明な零点 (gamma_1 .. gamma_5)
zeta_zeros = (14.1347, 21.0220, 25.0109, 30.4249, 32.9351)

fig = plt.figure(figsize=(14, 6.5), dpi=150)
fig.patch.set_facecolor('#0d1117')

# 左パネル: 位相干渉の強度分布ヒートマップ
ax1 = fig.add_subplot(1, 2, 1)
ax1.set_facecolor('#161b22')
im1 = ax1.pcolormesh(SIGMA, GAMMA, intensity, shading='auto', cmap='magma')
ax1.axvline(
    0.5,
    color='#58a6ff',
    linestyle='--',
    linewidth=1.5,
    label='Critical Line Re(s) = 1/2',
)
ax1.scatter(
    [0.5] * len(zeta_zeros),
    zeta_zeros,
    color='#7ee787',
    edgecolor='#0d1117',
    s=70,
    zorder=5,
    label=r'Riemann Zeros $\gamma_k$',
)

for idx, gz in enumerate(zeta_zeros):
  ax1.annotate(
      rf'$\gamma_{idx+1}={gz:.2f}$',
      (0.5, gz),
      xytext=(0.58, gz - 0.4),
      color='#7ee787',
      fontsize=8.5,
      fontweight='bold',
  )

cbar1 = plt.colorbar(im1, ax=ax1, pad=0.02)
cbar1.set_label(
    r'Interference Density $\log_{10}|W(s) - W_0|^2$',
    color='#c9d1d9',
    fontsize=9,
)
cbar1.ax.tick_params(colors='#c9d1d9', labelsize=8)

ax1.set_title(
    '1. Complex-Plane Phase Interference Intensity',
    fontsize=11,
    fontweight='bold',
    color='#f0f6fc',
    pad=10,
)
ax1.set_xlabel(r'Real Part $\sigma = \mathrm{Re}(s)$', fontsize=10, color='#c9d1d9')
ax1.set_ylabel(
    r'Modular Time $\gamma = \mathrm{Im}(s)$', fontsize=10, color='#c9d1d9'
)
ax1.tick_params(colors='#c9d1d9', labelsize=9)
for spine in ax1.spines.values():
  spine.set_color('#30363d')
ax1.legend(
    loc='lower left',
    fontsize=8,
    facecolor='#0d1117',
    edgecolor='#30363d',
    labelcolor='#c9d1d9',
)

# 右パネル: 位相ホロノミーとトポロジカル位相渦
ax2 = fig.add_subplot(1, 2, 2)
ax2.set_facecolor('#161b22')
im2 = ax2.pcolormesh(
    SIGMA,
    GAMMA,
    phase,
    shading='auto',
    cmap='twilight_shifted',
    vmin=-np.pi,
    vmax=np.pi,
)
ax2.axvline(
    0.5,
    color='#ffffff',
    linestyle='--',
    linewidth=1.2,
    alpha=0.8,
    label='Critical Line Re(s) = 1/2',
)
ax2.scatter(
    [0.5] * len(zeta_zeros),
    zeta_zeros,
    color='#ffa657',
    edgecolor='#0d1117',
    s=70,
    zorder=5,
    label='Topological Phase Vortices',
)

cbar2 = plt.colorbar(im2, ax=ax2, pad=0.02)
cbar2.set_label(
    r'Phase Angle $\arg(W(s) - W_0)$ [rad]', color='#c9d1d9', fontsize=9
)
cbar2.ax.tick_params(colors='#c9d1d9', labelsize=8)

ax2.set_title(
    '2. Modular Phase Holonomy & Branch Cuts',
    fontsize=11,
    fontweight='bold',
    color='#f0f6fc',
    pad=10,
)
ax2.set_xlabel(r'Real Part $\sigma = \mathrm{Re}(s)$', fontsize=10, color='#c9d1d9')
ax2.set_ylabel(
    r'Modular Time $\gamma = \mathrm{Im}(s)$', fontsize=10, color='#c9d1d9'
)
ax2.tick_params(colors='#c9d1d9', labelsize=9)
for spine in ax2.spines.values():
  spine.set_color('#30363d')
ax2.legend(
    loc='lower left',
    fontsize=8,
    facecolor='#0d1117',
    edgecolor='#30363d',
    labelcolor='#c9d1d9',
)

plt.tight_layout(pad=2.0)
fig.suptitle(
    'Bost-Connes Complex-Plane Interference & Phase Holonomy',
    fontsize=13,
    fontweight='bold',
    color='#ffffff',
    y=1.02,
)

output_filename = 'complex_phase_heatmap.png'
plt.savefig(
    output_filename,
    dpi=300,
    bbox_inches='tight',
    facecolor=fig.get_facecolor(),
)
print(f'複素平面ヒートマップを保存しました: {output_filename}')
plt.show()
