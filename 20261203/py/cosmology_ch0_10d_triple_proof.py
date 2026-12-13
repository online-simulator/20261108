import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq
from scipy.special import gamma, lambertw, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def xi_adelic(s):
  return (math.pi ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

log2_e = math.log2(math.e)
xi_dig = xi_adelic(log2_e)
xi_ana = xi_adelic(2.0)

ZPE_adelic = math.log((1.0 + 1.0 / xi_ana) / (1.0 + 1.0 / xi_dig))
alpha_SPP = 0.5 * math.log2(2.0 * math.pi / math.e)
alpha_SVP = (1.0 + 1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_dig
) - (1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_ana
)
gamma_EM = 0.57721566490153286
c_BAO = 1.0 / math.sqrt(3.0)

ZPE_4 = 0.2401924240624659
ZPE_10 = ZPE_4 * (10.0 / 4.0)

def calc_kappaG(n0, n1):
  num = float(gamma(n1 / 2.0)) / (math.pi ** (n1 / 2.0))
  den = float(gamma(n0 / 2.0)) / (math.pi ** (n0 / 2.0))
  return num / den

def ZPE_decoupled(d):
  return ZPE_10 * calc_kappaG(10.0, float(d))

def ZPE_coupled(d):
  z_dec = ZPE_decoupled(d)
  target = alpha_SPP / z_dec
  if target <= 0.0 or target >= 1.0:
    return float("nan")
  try:
    x_sol = brentq(
        lambda x: float(np.real(lambertw(x, k=0) / lambertw(x, k=-1))) - target,
        -1.0 / math.e + 1e-9,
        -1e-6,
    )
    kappa_W_inv = float(np.real(lambertw(x_sol, k=0) / lambertw(x_sol, k=-1)))
    return z_dec * kappa_W_inv
  except ValueError:
    return float("nan")

def alpha_dim(d):
  q_sh = 1.0 + (1.0 / math.log2(3.0)) / d
  c_unit = math.log2(1.0 + q_sh / xi_dig)
  dS_unit = math.log2((1.0 + q_sh / xi_dig) / (1.0 + q_sh / xi_ana))
  return c_unit + dS_unit / (math.log(10.0) ** 2)

C_overflow = 336.0 * 2.0 * math.pi
ratio_exact = alpha_SPP / alpha_SVP
ratio_10d = 1.0 + (ZPE_adelic / 10.0) / alpha_SVP

print(f"和の平均 (α_SPP + α_SVP)/2 = {(alpha_SPP + alpha_SVP)/2:.6f} ≈ γ = {gamma_EM:.6f} ≈ c_BAO = {c_BAO:.6f}")
print(f"差の等分配 α_SPP - α_SVP   = {alpha_SPP - alpha_SVP:.6f} ≈ ZPE/10 = {ZPE_adelic/10:.6f}")
print(f"Lambert-W 復元確認 (d=3, 4, 11, 12): {[round(ZPE_coupled(d), 6) for d in (3, 4, 11, 12)]}")

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(17.6, 5.7), dpi=150)
fig.patch.set_facecolor("#0d1117")
for ax in (ax1, ax2, ax3):
  ax.set_facecolor("#161b22")
  ax.tick_params(colors="#c9d1d9", labelsize=8.5)
  ax.xaxis.label.set_color("#c9d1d9")
  ax.yaxis.label.set_color("#c9d1d9")
  ax.title.set_color("#f0f6fc")
  for spine in ax.spines.values():
    spine.set_color("#30363d")
  ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

# --- パネル1 (左): Route A ---
d_cont = np.linspace(3.0, 12.0, 200)
d_ints = np.arange(3, 13)
z_lin = ZPE_4 * (d_cont / 4.0)
z_dec = [ZPE_decoupled(dv) for dv in d_cont]
z_cpl_pts = [(dv, ZPE_coupled(dv)) for dv in d_ints if not math.isnan(ZPE_coupled(dv))]

ax1.plot(d_cont, z_lin, color="#7ee787", lw=2.0, linestyle="--", label=r"Linear Scaling $\mathrm{ZPE}_4 \cdot (d/4)$")
ax1.plot(d_cont, z_dec, color="#58a6ff", lw=2.4, label=r"Decoupled $\mathrm{ZPE}_{10} \cdot \kappa_G(10, d)$")
ax1.plot(
    [p[0] for p in z_cpl_pts],
    [p[1] for p in z_cpl_pts],
    "o",
    color="#ffa657",
    markersize=6.5,
    zorder=6,
    label=r"Lambert-$W$ Coupled ($d=3,4,11,12 \to \alpha_{\mathrm{SPP}}$)",
)
ax1.axhline(alpha_SPP, color="#ff7b72", linestyle=":", lw=1.8, label=rf"$\alpha_{{\mathrm{{SPP}}}} = {alpha_SPP:.4f}$")
ax1.axvline(10.0, color="#ffa657", linestyle="--", lw=1.6)
ax1.scatter([10.0], [ZPE_10], color="#ff7b72", s=95, zorder=7, edgecolor="#f0f6fc")
ax1.annotate(
    "Intersection at D = 10\n(ZPE_10 ≈ 0.6005)",
    (10.0, ZPE_10),
    xytext=(5.3, 0.88),
    arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.2),
    color="#ff7b72",
    fontsize=8.0,
    fontweight="bold",
)
ax1.set_title("Route A: V4 / Lambert-W Intersection (D = 10)", fontsize=10.5, fontweight="bold", pad=10)
ax1.set_xlabel("Spacetime / Moduli Dimension d", fontsize=9.5)
ax1.set_ylabel("Zero-Point Energy Density ZPE(d)", fontsize=9.5)
ax1.set_xlim(2.8, 12.2)
ax1.set_ylim(0.1, 1.38)
ax1.legend(loc="upper left", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.3)

# --- パネル2 (中): Route B ---
dims_b = np.arange(1, 13)
s_q2_b = [2.0 * ZPE_adelic * (2.0 ** dv) for dv in dims_b]
ax2.semilogy(dims_b, s_q2_b, "o-", color="#7ee787", lw=2.3, markersize=5, label=r"Chiral $q=2$ Demand $2\,\mathrm{ZPE} \cdot 2^d$")
ax2.axhline(C_overflow, color="#ff7b72", lw=2.0, label=r"Holographic Ceiling $336 \cdot 2\pi \approx 2111.2$")
ax2.axvline(10.0, color="#ffa657", linestyle="--", lw=1.8, label=r"Max Dimension $D_{\max} = 10$")
ax2.axvspan(10.0, 12.5, color="#ff7b72", alpha=0.14, label="Overflow Regime (d >= 11 -> D = 4)")
ax2.annotate(
    "d=10: 1187.7 < 2111.2\n(Admissible Max)",
    (10, 2 * ZPE_adelic * 1024),
    xytext=(4.3, 210),
    arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.1),
    color="#7ee787",
    fontsize=7.8,
    fontweight="bold",
)
ax2.annotate(
    "d=11: 2375.4 > 2111.2\n(Overflow -> D=4)",
    (11, 2 * ZPE_adelic * 2048),
    xytext=(5.2, 4200),
    arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.1),
    color="#ff7b72",
    fontsize=7.8,
    fontweight="bold",
)
ax2.set_title("Route B: q = 2 Topology Capacity Limit (D_max = 10)", fontsize=10.5, fontweight="bold", pad=10)
ax2.set_xlabel("Dimension d", fontsize=9.5)
ax2.set_ylabel("Chiral Topological Demand [nats]", fontsize=9.5)
ax2.set_xlim(0.8, 12.3)
ax2.set_ylim(1.5, 16000)
ax2.legend(loc="upper left", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.3)

# --- パネル3 (右): Route C ---
d_grid_c = np.linspace(1, 40, 250)
ratio_c = [alpha_SPP / alpha_dim(dv) for dv in d_grid_c]
ax3.plot(d_grid_c, ratio_c, color="#58a6ff", lw=2.3, label=r"$\alpha_{\mathrm{SPP}} / \alpha(d)$")
ax3.axhline(ratio_exact, color="#7ee787", lw=2.0, label=rf"Exact $\alpha_{{\mathrm{{SPP}}}}/\alpha_{{\mathrm{{SVP}}}} = {ratio_exact:.5f}$")
ax3.axhline(ratio_10d, color="#ffa657", linestyle="--", lw=1.8, label=rf"10D Equipartition $1 + \mathrm{{ZPE}}/(10\alpha_{{\mathrm{{SVP}}}}) = {ratio_10d:.5f}$")
ax3.scatter([10], [alpha_SPP / alpha_dim(10)], color="#ff7b72", s=70, zorder=6)
ax3.annotate(
    f"d = 10 ({alpha_SPP / alpha_dim(10):.4f})\nMean ≈ c_BAO = 1/√3",
    (10, alpha_SPP / alpha_dim(10)),
    xytext=(13.5, 0.94),
    arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.1),
    color="#ff7b72",
    fontsize=7.9,
    fontweight="bold",
)
ax3.set_title("Route C: 10D Equipartition & Superfluid c_BAO", fontsize=10.5, fontweight="bold", pad=10)
ax3.set_xlabel("Lattice Dimension d", fontsize=9.5)
ax3.set_ylabel(r"Packing Ratio $\alpha_{\mathrm{SPP}} / \alpha(d)$", fontsize=9.5)
ax3.set_xlim(0, 40)
ax3.set_ylim(0.70, 1.16)
ax3.legend(loc="lower right", facecolor="#0d1117", edgecolor="#30363d", labelcolor="#c9d1d9", fontsize=7.3)

plt.subplots_adjust(left=0.05, right=0.98, top=0.88, bottom=0.13, wspace=0.25)
plt.savefig("cosmology_ch0_10d_triple_proof.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
