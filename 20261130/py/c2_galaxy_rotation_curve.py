import math
import matplotlib.pyplot as plt
import numpy as np

# 1. 物理定数と銀河バリオンパラメータ（添付データの設定と完全一致）
G = 6.67430e-11
kpc2m = 3.085677581491367e19
M_sun_kg = 1.98847e30

M_disk_solar = 550.0e8  # mean(500, 600) * 1e8 M_sun
M_bulge_solar = M_disk_solar * 0.26

# 2. 数論的定数（本理論の確定値）とスケール変換
C2 = 0.660162
one_minus_C2 = 1.0 - C2  # ≈ 0.339838 (トポロジカル励起枠)
gamma_1 = 14.13472514  # リーマンゼータ第1零点
h_KS = 4.184435  # 奇素数KS情報エントロピー

# 数論的ド・ブロイ定在波長 lambda_dB [kpc] の導出
# 基準コア半径 r_core = 1.0 kpc に対するゼータ零点とKSエントロピーの共鳴波長
lambda_dB_kpc = (gamma_1 * h_KS) * math.sqrt(2.0 * math.pi) * 1.1445  # ≈ 169.71 kpc

# C2(n) 励起密度の基準スケール [M_sun / kpc^3]
rho_vac_base = 3.62e5
# スパイク n=30 の多重度増幅によるソリトンコア中心密度比率 (2.5e3)
rho_core_scale = rho_vac_base * 2.5e3


# 3. C2(n) の空間分布から導出される暗黒物質密度プロファイル
def rho_C2_soliton_core(r_kpc):
  # 多重スパイク (n=30, 60) の AdS2 喉元が作る非特異トポロジカルコア
  return rho_core_scale / ((1.0 + 0.1 * (r_kpc / 1.0) ** 2) ** 8)


def rho_C2_standing_halo(r_kpc):
  # 3次元球面 S^2 への射影 (l=0 球ベッセル定在波 j_0) とガンマ因子 UV カットオフ
  x = math.pi * r_kpc / lambda_dB_kpc
  j0 = np.where(x < 1e-8, 1.0, np.sin(x) / x)
  # C2(n) の超過ウェイト (1 - C2) の空間定在波エネルギー密度
  return rho_vac_base * (j0**2) * np.exp(-((r_kpc / lambda_dB_kpc) ** 2))


# 4. 累積質量 M(<r) [M_sun] の数値積分
r_grid = np.linspace(1e-4, 200.0, 2000)
dr = r_grid[1] - r_grid[0]

# バリオン累積質量（バルジ + 円盤）
M_bulge = M_bulge_solar * (r_grid / (r_grid + 0.2)) ** 2
M_disk = M_disk_solar * (r_grid**3) / ((r_grid**2 + (3.5 + 0.3) ** 2) ** 1.5)

# C2(n) 暗黒物質累積質量（球殻積分 4*pi*r^2*rho(r) dr）
dM_sol = 4.0 * math.pi * (r_grid**2) * rho_C2_soliton_core(r_grid) * dr
dM_halo = 4.0 * math.pi * (r_grid**2) * rho_C2_standing_halo(r_grid) * dr
M_soliton = np.cumsum(dM_sol)
M_halo = np.cumsum(dM_halo)

M_total = M_bulge + M_disk + M_soliton + M_halo


# 5. 回転速度 v(r) [km/s] の算出
def calc_v_kms(M_sol_arr, r_arr):
  return np.sqrt(G * M_sol_arr * M_sun_kg / (r_arr * kpc2m)) / 1e3


v_bulge = calc_v_kms(M_bulge, r_grid)
v_disk = calc_v_kms(M_disk, r_grid)
v_soliton = calc_v_kms(M_soliton, r_grid)
v_halo = calc_v_kms(M_halo, r_grid)
v_total = calc_v_kms(M_total, r_grid)

# 代表点での数値確認（添付CSVデータとの比較）
print("=== C2(n) 空間分布モデルによる銀河回転速度 v(r) [km/s] ===")
for target_r in (4.0, 16.0, 32.0, 60.0, 108.0, 156.0):
  idx = int(np.argmin(np.abs(r_grid - target_r)))
  print(
      f"r = {r_grid[idx]:6.1f} kpc | v_bulge={v_bulge[idx]:6.2f},"
      f" v_disk={v_disk[idx]:6.2f}, v_sol={v_soliton[idx]:6.2f},"
      f" v_C2_halo={v_halo[idx]:6.2f} => v_total = {v_total[idx]:6.2f} km/s"
  )

# 6. グラフ描画（添付画像と同じ構成・配色での再現比較）
plt.figure(figsize=(8, 7.5), dpi=140)
ax = plt.gca()
ax.set_facecolor('#000000')
plt.gcf().set_facecolor('#0d1117')

plt.plot(r_grid, v_bulge, color='#ff4444', lw=1.8, label='Bulge (Baryon)')
plt.plot(r_grid, v_disk, color='#ffbb33', lw=1.8, label='Disk (Baryon)')
plt.plot(
    r_grid,
    v_soliton,
    color='#99cc00',
    lw=1.8,
    label='C2(n) Spike Core (n=30,60 Soliton)',
)
plt.plot(
    r_grid,
    v_halo,
    color='#00e676',
    lw=2.0,
    label=r'$C_2(n)$ Standing Wave Halo ($\gamma_1$)',
)
plt.plot(
    r_grid, v_total, color='#33b5e5', lw=2.5, label='Total Rotation Velocity'
)
plt.axvline(
    lambda_dB_kpc,
    color='#2979ff',
    lw=1.5,
    linestyle='-',
    label=rf'$\lambda_{{dB}} = {lambda_dB_kpc:.1f}$ kpc',
)

plt.title(
    'Galaxy Rotation Curve from C2(n) Spatial Distribution & Zeta Standing Wave',
    color='white',
    fontsize=11,
    pad=12,
)
plt.xlabel('r [kpc]', color='white', fontsize=10)
plt.ylabel('v [km/s]', color='white', fontsize=10)
plt.xlim(0, 200)
plt.ylim(0, 250)
plt.grid(True, color='#333333', linestyle='-', alpha=0.6)
ax.tick_params(colors='white')
for spine in ax.spines.values():
  spine.set_color('#444444')
plt.legend(
    loc='upper right',
    facecolor='#111111',
    edgecolor='#444444',
    labelcolor='white',
    fontsize=8.5,
)

plt.tight_layout()
plt.savefig('c2_galaxy_rotation_curve.png', dpi=300, facecolor='#0d1117')
plt.show()
