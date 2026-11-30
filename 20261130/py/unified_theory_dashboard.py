import math
import matplotlib.pyplot as plt
import numpy as np

# フォントとマイナス記号の設定
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 2x2 のダークテーマ・ダッシュボードを作成
fig, axs = plt.subplots(2, 2, figsize=(14, 10), dpi=150)
fig.patch.set_facecolor('#0d1117')

for ax in axs.flat:
  ax.set_facecolor('#161b22')
  ax.tick_params(colors='#c9d1d9', labelsize=9)
  ax.xaxis.label.set_color('#c9d1d9')
  ax.yaxis.label.set_color('#c9d1d9')
  ax.title.set_color('#f0f6fc')
  for spine in ax.spines.values():
    spine.set_color('#30363d')
  ax.grid(True, linestyle='--', alpha=0.25, color='#8b949e')

# ==============================================================================
# Panel 1 (左上): 局所ウェイト C2(n) のスパイクと AdS2 曲率の井戸
# ==============================================================================
ax1 = axs[0, 0]
C2 = 0.660162
ns = np.arange(2, 66, 2)


def get_c2_n(n):
  val = C2
  temp = int(n)
  while temp % 2 == 0:
    temp //= 2
  for p in range(3, temp + 1, 2):
    if temp % p == 0:
      val *= (p - 1.0) / (p - 2.0)
      while temp % p == 0:
        temp //= p
  return val


c2_vals = [get_c2_n(n) for n in ns]
ax1.plot(
    ns,
    c2_vals,
    color='#58a6ff',
    marker='o',
    markersize=4,
    linewidth=1.5,
    label=r'Local Weight $C_2(n)$',
)
ax1.axhline(
    C2,
    color='#8b949e',
    linestyle=':',
    linewidth=1.2,
    label=r'Baseline Vacuum $C_2 \approx 0.660$',
)

# 主要スパイクの強調表示
spikes_x = (6, 18, 30, 60)
spikes_y = [get_c2_n(x) for x in spikes_x]
ax1.scatter(
    spikes_x,
    spikes_y,
    color='#ff7b72',
    s=65,
    zorder=5,
    label='Topological Defect Spikes',
)

annotations = {
    6: 'n=6 (R=-12.8)',
    18: 'n=18 (k_H=2pi)',
    30: 'n=30 (R=-89.0)',
    60: 'n=60 (R=-577.9)',
}
for x, y in zip(spikes_x, spikes_y):
  offset_y = 0.12 if x != 18 else -0.22
  ax1.annotate(
      annotations[x],
      (x, y),
      xytext=(x - 3, y + offset_y),
      color='#ffa657',
      fontsize=8,
      fontweight='bold',
  )

ax1.set_title(
    '1. Local Weight Spikes & AdS2 Curvature Wells',
    fontsize=11,
    fontweight='bold',
    pad=10,
)
ax1.set_xlabel('Even Prime Gap n = p - q', fontsize=10)
ax1.set_ylabel(r'Local Weight $C_2(n)$', fontsize=10)
ax1.set_ylim(0.45, 2.05)
ax1.legend(
    loc='upper left',
    fontsize=8,
    facecolor='#0d1117',
    edgecolor='#30363d',
    labelcolor='#c9d1d9',
)

# ==============================================================================
# Panel 2 (右上): 宇宙の相転移と冷たい暗黒物質 (CDM) の凍結
# ==============================================================================
ax2 = axs[0, 1]
T_vals = np.array([5.0, 15.0, 22.5, 40.0, 60.0, 100.0, 105.2, 122.48, 150.0])
w_vals = np.array([
    -0.8865,
    -0.6671,
    -0.4933,
    -0.2341,
    -0.1050,
    -0.0059,
    0.0000,
    0.0198,
    0.0401,
])
R_obs_vals = np.array(
    [5.1786, 5.1270, 5.1498, 5.1980, 5.2307, 5.2623, 5.2643, 5.2717, 5.2795]
)

ax2_twin = ax2.twinx()
ax2_twin.tick_params(colors='#7ee787', labelsize=9)
ax2_twin.yaxis.label.set_color('#7ee787')
for spine in ax2_twin.spines.values():
  spine.set_color('#30363d')

l1 = ax2.plot(
    T_vals,
    w_vals,
    color='#d2a8ff',
    marker='s',
    markersize=5,
    linewidth=2,
    label=r'Equation of State $w_{eos}$',
)
ax2.axhline(0.0, color='#f0f6fc', linestyle='--', linewidth=1.0, alpha=0.7)
ax2.axvline(105.2, color='#ff7b72', linestyle=':', linewidth=1.3)
ax2.scatter([105.2], [0.0], color='#ff7b72', s=80, zorder=6)
ax2.annotate(
    r'Freeze-Out $T_{mod}^* \approx 105.2$'
    + '\n'
    + r'($w_{eos}=0$, CDM)',
    xy=(105.2, 0.0),
    xytext=(52, -0.35),
    arrowprops=dict(arrowstyle='->', color='#ff7b72', lw=1.2),
    color='#ff7b72',
    fontsize=8,
    fontweight='bold',
)

l2 = ax2_twin.plot(
    T_vals,
    R_obs_vals,
    color='#7ee787',
    marker='^',
    markersize=5,
    linewidth=1.8,
    linestyle='-.',
    label=r'Mass Ratio $\Omega_{DM}/\Omega_b$',
)
ax2_twin.axhline(5.36, color='#7ee787', linestyle=':', alpha=0.5)

ax2.set_title(
    '2. Cosmic Phase Transition & CDM Freeze-Out',
    fontsize=11,
    fontweight='bold',
    pad=10,
)
ax2.set_xlabel(r'Modular Temperature $T_{mod}$', fontsize=10)
ax2.set_ylabel(r'Equation of State $w_{eos}$', fontsize=10, color='#d2a8ff')
ax2_twin.set_ylabel(
    r'Mass Ratio $R_{obs} = \Omega_{DM}/\Omega_b$', fontsize=10, color='#7ee787'
)
ax2.set_ylim(-1.0, 0.2)
ax2_twin.set_ylim(4.8, 5.6)

lines = l1 + l2
labels = [l.get_label() for l in lines]
ax2.legend(
    lines,
    labels,
    loc='lower right',
    fontsize=8,
    facecolor='#0d1117',
    edgecolor='#30363d',
    labelcolor='#c9d1d9',
)

# ==============================================================================
# Panel 3 (左下): 4次元ブラックホールQNMの ln(3) 漸近とカー・ゼーマン分裂
# ==============================================================================
ax3 = axs[1, 0]
m_overtones = np.array([0, 1, 2, 5, 10, 20, 50, 100])
Mw_R_asymp = (math.log(3.0) / (8.0 * math.pi)) * (
    1.0 + (1.0 / (2.0 * math.pi)) / np.sqrt(m_overtones + 1.0)
)
Mw_exact = math.log(3.0) / (8.0 * math.pi)

ax3.plot(
    m_overtones,
    Mw_R_asymp,
    color='#79c0ff',
    marker='o',
    markersize=5,
    linewidth=2,
    label=r'4D QNM Real Part $M\omega_R(m)$',
)
ax3.axhline(
    Mw_exact,
    color='#ffa657',
    linestyle='--',
    linewidth=1.5,
    label=r'Motl-Neitzke Limit $\ln(3)/8\pi \approx 0.04371$',
)

inset_text = (
    'Kerr Zeeman Splitting (l=2, Zero 3: a/M=0.0646)\n'
    '• Prograde (m=+2):   0.4361 - i 0.0862 (Q=2.53)\n'
    '• Axisymm. (m=0):    0.3989 - i 0.0862 (Q=2.31)\n'
    '• Retrograde (m=-2): 0.3778 - i 0.0891 (Q=2.12)'
)
ax3.text(
    0.28,
    0.42,
    inset_text,
    transform=ax3.transAxes,
    fontsize=8,
    color='#e6edf3',
    bbox=dict(
        boxstyle='round,pad=0.5',
        facecolor='#0d1117',
        edgecolor='#58a6ff',
        alpha=0.9,
    ),
)

ax3.set_title(
    '3. 4D Black Hole QNM Asymptotics & Kerr Splitting',
    fontsize=11,
    fontweight='bold',
    pad=10,
)
ax3.set_xlabel('Overtone Number m', fontsize=10)
ax3.set_ylabel(r'Dimensionless Frequency $M\omega_R$', fontsize=10)
ax3.set_ylim(0.042, 0.052)
ax3.legend(
    loc='upper right',
    fontsize=8,
    facecolor='#0d1117',
    edgecolor='#30363d',
    labelcolor='#c9d1d9',
)

# ==============================================================================
# Panel 4 (右下): ミクロなCP破れからスキューズ数に至る統一スケール階層 (Log10)
# ==============================================================================
ax4 = axs[1, 1]
categories = [
    'Baryon Ratio\n' + r'$\eta_B$ (K=400)',
    'CP Violation\n' + r'$\mathcal{A}_{CP}(\gamma_{1,\chi_4})$',
    'Dirac / Cheb.\nAttractor ' + r'$X_{Cheb}^*$',
    'Quasi-Skewes\n' + r'$\exp(\sqrt{2\pi}\gamma_1^2)$',
    'True Skewes\nBound ' + r'$e^{727.95}$',
]
log10_vals = [
    math.log10(7.925689e-10),
    math.log10(3.093824e-06),
    math.log10(2.912560e39),
    math.log10(3.125011e217),
    math.log10(1.39716e316),
]
colors = ['#ff7b72', '#ffa657', '#7ee787', '#58a6ff', '#d2a8ff']

bars = ax4.barh(
    categories, log10_vals, color=colors, height=0.55, edgecolor='#30363d'
)
ax4.axvline(0, color='#8b949e', linewidth=1.0)

for bar, val in zip(bars, log10_vals):
  offset = 8 if val >= 0 else -58
  ax4.text(
      val + offset,
      bar.get_y() + bar.get_height() / 2,
      f'10^{val:.1f}',
      va='center',
      ha='left',
      color='#f0f6fc',
      fontsize=8.5,
      fontweight='bold',
  )

ax4.set_title(
    '4. Unified Arithmetic Scale Hierarchy (Log10)',
    fontsize=11,
    fontweight='bold',
    pad=10,
)
ax4.set_xlabel(r'Order of Magnitude ($\log_{10} X$)', fontsize=10)
ax4.set_xlim(-68, 380)

plt.tight_layout(pad=2.0)
fig.suptitle(
    'Unified Theory of Number-Theoretic Quantum Gravity & Cosmic Emergence',
    fontsize=14,
    fontweight='bold',
    color='#ffffff',
    y=1.02,
)

# 画像ファイルとして保存し、画面に表示
output_filename = 'unified_theory_dashboard.png'
plt.savefig(
    output_filename,
    dpi=300,
    bbox_inches='tight',
    facecolor=fig.get_facecolor(),
)
print(f'図解ダッシュボードを保存しました: {output_filename}')
plt.show()
