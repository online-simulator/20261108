import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import gamma, lambertw, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数の厳密算出 (latest-spacetime.txt に16桁完全準拠)
# ==============================================================================
def xi_adelic(s):
  return (math.pi ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

x_dig = math.log2(math.e)
x_ana = 2.0
xi_dig = xi_adelic(x_dig)
xi_ana = xi_adelic(x_ana)

gamma_EM = 0.57721566490153286
alpha_SPP = 0.5 * math.log2(2.0 * math.pi / math.e)
alpha_SVP = (1.0 + 1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_dig
) - (1.0 / (math.log(10.0) ** 2)) * math.log2(1.0 + 1.0 / xi_ana)
dS0 = math.log2(1.0 + 1.0 / xi_dig) - math.log2(1.0 + 1.0 / xi_ana)
ZPE = -dS0 * math.log(2.0)
delta_g = ZPE - gamma_EM

d_Boson = 24
g = 3
n = 3
N_dim_spacetime = 4
N_dim_superstring = 10
N_superstring_sectors = 5
N_dim_spinor = 64
N_trinity_SU2 = 3
total_channels = d_Boson * N_dim_spinor  # 1536
sharpness_GUT = 2 * (2 * g + 1) * d_Boson  # 336
ratio_channel = total_channels / sharpness_GUT  # 32/7

C0_dig = 1.0 / math.sqrt(2.0)
C0_ana = math.pi / 6.0
alpha_Kepler = C0_ana / C0_dig

# M_max & r_M
q_sh_24 = 1.0 + (1.0 / math.log2(3.0)) / d_Boson
dS_24_3 = sharpness_GUT * (
    math.log2(1.0 + q_sh_24 / xi_dig) - math.log2(1.0 + q_sh_24 / xi_ana)
)
M_max = math.log10(math.exp(-dS_24_3))
N_max_efolds = M_max / 2.0
M_noise = math.log10(10.0**n) * total_channels / N_dim_spinor  # 72
M_macro = M_max - M_noise
ratio_M = M_macro / M_max

# FSC_inv_U1_strict
superstring_ratio = (ZPE / N_dim_superstring) / (alpha_SPP - alpha_SVP)
FSC_inv_U1 = (
    84.0
    * (g - 1)
    * ((alpha_Kepler * (alpha_SPP / alpha_SVP)) ** 2)
    * superstring_ratio
    + gamma_EM
)
delta_d_strict = 2.0 + alpha_SPP
FSC_inv_U1_strict = FSC_inv_U1 + 2.0 * math.pi * delta_d_strict * x_dig

# ランベルト W 境界赤方偏移
def calc_h(x, branch):
  return float(np.real(lambertw(x, k=branch))) / x

h0_SVP = calc_h(-alpha_SVP / n, 0)
h_SVP = calc_h(-alpha_SVP / n, -1)
dend_inflation = math.ceil(h_SVP)  # 15
dend_min_reheating = math.log(2.0 * math.exp(dend_inflation) - math.exp(h_SVP))
z_cyclic_bounce_Wm1 = math.exp(dend_min_reheating) / (1.0 + alpha_Kepler)
z_singularity_ac_W0 = -1.0 - math.exp(h0_SVP - 1.0)

# チャネル結合重み k_i と相対重み P_i
capa_total_inflaton = ratio_channel * d_Boson * math.pi
capa_baryon = ratio_M * alpha_Kepler
capa_comp_dm = (1.0 - ratio_M) * (1.0 - alpha_Kepler)
omega_norm = (d_Boson / total_channels) * math.pi
scale_factor_DM = (N_dim_spinor / d_Boson) * math.pi

k_tot = capa_total_inflaton * omega_norm
k_b = capa_baryon / omega_norm
k_dm = capa_comp_dm * scale_factor_DM / (omega_norm * math.pi)
k_de_pure = k_tot - k_b - k_dm

P_b = 1.0
P_dm = N_dim_superstring * alpha_SVP
a_de = ratio_channel * alpha_Kepler * (1.0 - delta_g**2) * (1.0 + delta_g**2) * C0_dig
P_de = (N_max_efolds / ratio_M) * math.exp(-a_de * ZPE)
P_r_bulk = (C0_dig / FSC_inv_U1_strict) * (alpha_Kepler / (1.0 - delta_g**2)) / N_superstring_sectors
P_r_obs = P_r_bulk * N_superstring_sectors / (N_superstring_sectors - N_trinity_SU2)

age_Gyr = (
    5.391246448313605e-44
    * math.sqrt(10.0**M_max)
    * (alpha_Kepler / (FSC_inv_U1_strict * 0.20324496579471535))
    * (1.0 / (1.0 + delta_g**2))
    * N_superstring_sectors
    / (60.0 * 60.0 * 24.0 * 365.25 * 1e9)
)

# ==============================================================================
# 2. 密度パラメータ関数 calc_Omega(z) の厳密実装
# ==============================================================================
def f_dark_energy(z):
  # ∫_z^0 (1 + w_CPL(t)) dt where w_CPL(t) = -1 - delta_g^2 * (1 - 1/(1+t))
  # 1 + w_CPL(t) = -delta_g^2 * (1 - 1/(1+t))
  # ∫_z^0 (1 - 1/(1+t)) dt = [t - ln|1+t|]_z^0 = -z + ln|1+z|
  # したがって integral = -delta_g^2 * (-z + ln|1+z|) = delta_g^2 * (z - ln|1+z|)
  if abs(1.0 + z) < 1e-15:
    return 0.0
  integral_val = (delta_g**2) * (z - math.log(abs(1.0 + z)))
  return math.exp(n * integral_val)

def calc_Omega(z):
  fb = (1.0 + z) ** 3
  fdm = (1.0 + z) ** 3
  fr = (1.0 + z) ** 4
  fde = f_dark_energy(z)

  Kb = k_b * P_b * fb
  Kdm = k_b * P_dm * fdm
  Kde = k_de_pure * P_de * fde
  Kr = k_b * P_r_obs * fr
  Ktot = Kb + Kdm + Kde + Kr

  # 宇宙年齢座標 t_past(z)
  if z >= 0.0:
    t_Gyr = age_Gyr * (1.0 - 1.0 / ((1.0 + z) ** (n * ratio_M)))
  elif z >= -1.0:
    t_Gyr = age_Gyr * ratio_M * (1.0 - delta_g) * z
  else:
    t_Gyr = -age_Gyr * ratio_M * (1.0 - delta_g)

  return t_Gyr, Kb / Ktot, Kdm / Ktot, Kde / Ktot, Kr / Ktot

# ==============================================================================
# 3. 10エポック検証出力 (過去 -> 現在 -> 未来)
# ==============================================================================
epochs = [
    ("Cyclic Bounce (W_-1)", z_cyclic_bounce_Wm1),
    ("Matter-Rad Eq (z=3400)", 3400.0),
    ("Recombination (z=1090)", 1090.0),
    ("Reionization (z=7)", 7.0),
    ("Cosmic Noon (z=2)", 2.0),
    ("Decel->Accel (z=0.65)", 0.65),
    ("Matter-DE Eq (z=0.3)", 0.3),
    ("Present Universe (z=0)", 0.0),
    ("Near Future (z=-0.3)", -0.3),
    ("End of +Cycle (z=-0.999)", -1.0 + 1e-3),
]

print("=" * 102)
print("  CECC 解析接続宇宙論：1サイクル密度パラメータ進化（全10臨界エポック検証）")
print("=" * 102)
print(f"{'Epoch':<26} | {'z':>10} | {'t [Gyr]':>8} | {'Ω_b':>8} | {'Ω_DM':>8} | {'Ω_DE':>10} | {'Ω_r':>10}")
print("-" * 102)
for name, z_val in epochs:
  tg, ob, odm, ode, orad = calc_Omega(z_val)
  print(f"{name:<26} | {z_val:10.4g} | {tg:8.3f} | {ob:8.4f} | {odm:8.4f} | {ode:10.6f} | {orad:10.6f}")
print("=" * 102)

# ==============================================================================
# 4. 左右2パネル統合プロットの描画 ([phalf] & [nhalf])
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.6, 6.2), dpi=150)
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

col_b = "#ff6b6b"     # Baryon
col_dm = "#ffb703"    # Dark Matter
col_de = "#06d6a0"    # Dark Energy
col_r = "#4cc9f0"     # Radiation

# --- 左パネル: [phalf] 過去高赤方偏移領域 (z ∈ [3400, 2.5e6]) ---
z_phalf = np.linspace(3400.0, 2.5e6, 500)
om_p = np.array([calc_Omega(zv)[1:] for zv in z_phalf])

ax1.plot(z_phalf / 1e6, om_p[:, 0], color=col_b, lw=2.3, label=r"$\Omega_b(z)$ (Baryons)")
ax1.plot(z_phalf / 1e6, om_p[:, 1], color=col_dm, lw=2.3, label=r"$\Omega_{\mathrm{DM}}(z)$ (Dark Matter)")
ax1.plot(z_phalf / 1e6, om_p[:, 2], color=col_de, lw=2.5, label=r"$\Omega_{\mathrm{DE}}(z)$ (Dark Energy / Inflaton)")
ax1.plot(z_phalf / 1e6, om_p[:, 3], color=col_r, lw=2.5, label=r"$\Omega_r(z)$ (Radiation)")

ax1.axvline(
    z_cyclic_bounce_Wm1 / 1e6,
    color="#ffd166",
    linestyle="--",
    lw=1.9,
    label=rf"Cyclic Reheating Bounce $z_{{W_{{-1}}}} \approx 2.236 \times 10^6$",
)
ax1.scatter([z_cyclic_bounce_Wm1 / 1e6], [0.5318], color="#ffd166", s=85, zorder=7, edgecolor="#ffffff")
ax1.annotate(
    "W_-1 Reheating Bounce\n(Ω_DE ≈ 0.532, Ω_r ≈ 0.468)",
    (z_cyclic_bounce_Wm1 / 1e6, 0.5318),
    xytext=(1.15, 0.65),
    arrowprops=dict(arrowstyle="->", color="#ffd166", lw=1.2),
    color="#ffd166",
    fontsize=8.2,
    fontweight="bold",
)

ax1.set_title("1. Early Universe: Reheating Bounce & Radiation Era", fontsize=11.2, fontweight="bold", pad=10)
ax1.set_xlabel(r"Redshift $z \times 10^6$  [Matter-Rad Eq ($z=3400$) → Inflation]", fontsize=10)
ax1.set_ylabel(r"Cosmic Density Parameter $\Omega_i(z)$", fontsize=10)
ax1.set_xlim(0.0, 2.52)
ax1.set_ylim(-0.04, 1.06)
ax1.legend(loc="center left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.9)

# --- 右パネル: [nhalf] 現在〜未来〜負の半サイクル解析接続 (z ∈ [-2.10, 2.00]) ---
z_nhalf = np.linspace(-2.10, 2.00, 600)
om_n = np.array([calc_Omega(zv)[1:] for zv in z_nhalf])

ax2.plot(z_nhalf, om_n[:, 0], color=col_b, lw=2.3, label=r"$\Omega_b(z)$")
ax2.plot(z_nhalf, om_n[:, 1], color=col_dm, lw=2.3, label=r"$\Omega_{\mathrm{DM}}(z)$")
ax2.plot(z_nhalf, om_n[:, 2], color=col_de, lw=2.5, label=r"$\Omega_{\mathrm{DE}}(z)$")
ax2.plot(z_nhalf, om_n[:, 3], color=col_r, lw=2.0, linestyle="-.", label=r"$\Omega_r(z)$")

ax2.axvline(0.0, color="#ffffff", linestyle=":", lw=1.5, label="Present Universe ($z = 0$)")
ax2.axvline(-1.0, color=col_r, linestyle="--", lw=1.8, label="Physical Limit $z = -1$ ($a \\to \\infty$)")
ax2.axvline(z_singularity_ac_W0, color="#d2a8ff", linestyle=":", lw=1.8, label=rf"Analytic Pole $z_{{W_0}} \approx {z_singularity_ac_W0:.2f}$")

# 主要エポックのマーカー (z=0, 0.3, 0.65, 2.0)
for z_mk, lbl_mk, dy_m in [(0.0, "z=0 (Now)\nΩ_DE=0.686", -0.25), (0.3, "z=0.3\nDE-DM Eq", 0.14), (0.65, "z=0.65\ndR/dt=0", 0.14)]:
  _, _, odm_m, ode_m, _ = calc_Omega(z_mk)
  ax2.scatter([z_mk], [ode_m], color=col_de, s=65, zorder=7, edgecolor="#ffffff")
  ax2.annotate(
      lbl_mk,
      (z_mk, ode_m),
      xytext=(z_mk + 0.08, ode_m + dy_m),
      arrowprops=dict(arrowstyle="->", color=col_de, lw=1.0),
      color=col_de,
      fontsize=7.7,
      fontweight="bold",
  )

ax2.set_title("2. Late Universe & Negative Half-Cycle (z ∈ [-2.1, 2.0])", fontsize=11.2, fontweight="bold", pad=10)
ax2.set_xlabel("Redshift z  [Analytic Continuation z < -1 ← Present z = 0 ← Cosmic Noon z = 2]", fontsize=10)
ax2.set_ylabel(r"Cosmic Density Parameter $\Omega_i(z)$", fontsize=10)
ax2.set_xlim(-2.15, 2.05)
ax2.set_ylim(-1.35, 2.60)
ax2.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

plt.subplots_adjust(left=0.06, right=0.97, top=0.90, bottom=0.11, wspace=0.22)
plt.savefig("cecc_single_cycle_density_evolution.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
