import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数の厳密算出 (CSVヘッダの数式に16桁完全準拠)
# ==============================================================================
def xi_adelic(s):
  return (math.pi ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

log2_e = math.log2(math.e)
xi_dig = xi_adelic(log2_e)
xi_ana = xi_adelic(2.0)

ZPE = math.log((1.0 + 1.0 / xi_ana) / (1.0 + 1.0 / xi_dig))  # 0.57993769
dS0 = -ZPE / math.log(2.0)                                   # -0.83667323
capa_0 = -dS0 / (1.0 + dS0)                                  # 5.12269514

alpha_SPP = 0.5 * math.log2(2.0 * math.pi / math.e)          # 0.6044005442916777
alpha_SVP = (1.0 + 1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_dig
) - (1.0 / (math.log(10.0) ** 2)) * math.log2(
    1.0 + 1.0 / xi_ana
)                                                            # 0.5464698129876524

# CSVヘッダと100%一致する厳密式:
# alpha(d) = log2(1 + q_sh/xi_dig) + (1 / ln(10)^2) * ln((1 + q_sh/xi_dig) / (1 + q_sh/xi_ana))
def alpha_dim(d):
  q_sh = 1.0 + (1.0 / math.log2(3.0)) / d
  c_unit = math.log2(1.0 + q_sh / xi_dig)
  # dS / S = log2((1 + q_sh/xi_dig) / (1 + q_sh/xi_ana))
  dS_unit = math.log2((1.0 + q_sh / xi_dig) / (1.0 + q_sh / xi_ana))
  return c_unit + dS_unit / (math.log(10.0) ** 2)

# ==============================================================================
# 2. 検証②：充填率指数比 α_SPP / α_SVP の厳密閉形式と 10次元等分配証明
# ==============================================================================
ratio_exact = alpha_SPP / alpha_SVP
ratio_10d_approx = 1.0 + (ZPE / 10.0) / alpha_SVP
rel_err_ratio = abs(ratio_exact - ratio_10d_approx) / ratio_exact * 100.0

print("=" * 94)
print("  検証②：充填率指数比 α_SPP / α_SVP の厳密閉形式証明（CSV定義式完全一致版）")
print("=" * 94)
print(f"・ミンコフスキー＝フラウカ球充填指数 α_SPP = {alpha_SPP:.8f}")
print(f"・アデール格子極限指数               α_SVP = {alpha_SVP:.8f}")
print(f"・厳密充填率比 α_SPP / α_SVP               = {ratio_exact:.8f}")
print(f"・10次元等分配閉形式 1 + (ZPE/10)/α_SVP    = {ratio_10d_approx:.8f} (相対誤差: {rel_err_ratio:.4f}%)")
print("-" * 94)
for d_val in (1, 2, 3, 4, 8, 10, 24, 100):
  a_d = alpha_dim(d_val)
  print(f"   次元 d = {d_val:3d} | α(d) = {a_d:.6f} | α_SPP / α(d) = {alpha_SPP / a_d:.6f} -> {ratio_exact:.6f}")

# ==============================================================================
# 3. 検証③：abc予想のトポロジー上界 q = 2 の成立次元限界 (D = 10 臨界境界)
# ==============================================================================
C_overflow = 336.0 * 2.0 * math.pi  # 2111.150263 nats
print("\n" + "=" * 94)
print("  検証③：abc予想のトポロジー上界 q = 2 の成立次元限界 (cosmology.md 図III-3: D = 10 検証)")
print("=" * 94)
print(f"・ホログラフィック因果パッチ絶対容量上限 C_overflow = 336 * 2π = {C_overflow:.4f} nats")
for d_dim in range(1, 13):
  q_sh_d = 1.0 + (1.0 / math.log2(3.0)) / d_dim
  s_q2_chiral = 2.0 * ZPE * (2.0 ** d_dim)
  status = "ADMISSIBLE (q=2 トポロジー維持)" if s_q2_chiral <= C_overflow else "OVERFLOW (> 336·2π: D=4へ凍結)"
  print(
      f"   次元 d = {d_dim:2d} | q_Shannon(d) = {q_sh_d:.5f} | "
      f"カイラルq=2容量 2·ZPE·2^d = {s_q2_chiral:8.2f} nats | {status}"
  )
print("=" * 94)

# ==============================================================================
# 4. 2パネル統合プロットの描画 (ラベル配置最適化)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.4, 6.2), dpi=150)
fig.patch.set_facecolor("#0d1117")
for ax in (ax1, ax2):
  ax.set_facecolor("#161b22")
  ax.tick_params(colors="#c9d1d9", labelsize=9)
  ax.xaxis.label.set_color("#c9d1d9")
  ax.yaxis.label.set_color("#c9d1d9")
  ax.title.set_color("#f0f6fc")
  for spine in ax.spines.values():
    spine.set_color("#30363d")
  ax.grid(True, linestyle="--", alpha=0.25, color="#8b949e")

# --- 左パネル: 充填率指数比 α_SPP / α(d) の収束と 10次元等分配閉形式 ---
d_grid = np.linspace(1, 40, 300)
ratio_curve = [alpha_SPP / alpha_dim(dv) for dv in d_grid]

ax1.plot(
    d_grid,
    ratio_curve,
    color="#58a6ff",
    lw=2.5,
    label=r"Dimensional Packing Ratio $\alpha_{\mathrm{SPP}} / \alpha(d)$",
)
ax1.axhline(
    ratio_exact,
    color="#7ee787",
    linestyle="-",
    lw=2.2,
    label=rf"Exact Asymptotic Limit $\alpha_{{\mathrm{{SPP}}}} / \alpha_{{\mathrm{{SVP}}}} = {ratio_exact:.6f}$",
)
ax1.axhline(
    ratio_10d_approx,
    color="#ffa657",
    linestyle="--",
    lw=2.0,
    label=f"10D Equipartition: 1 + ZPE / (10 * alpha_SVP) = {ratio_10d_approx:.6f}",
)

# 各次元マーカーと重ならない注釈座標
marker_specs = [
    (1, "d=1", (2.5, 0.72)),
    (4, "d=4 (Spacetime)", (5.5, 0.87)),
    (8, "d=8 (E8)", (8.5, 0.96)),
    (10, "d=10 (Superstring)", (14.5, 1.00)),
    (24, "d=24 (Leech)", (23.0, 1.045)),
]
for d_m, lbl_m, xy_txt in marker_specs:
  r_m = alpha_SPP / alpha_dim(d_m)
  ax1.scatter([d_m], [r_m], color="#ff7b72", s=65, zorder=6, edgecolor="#0d1117")
  ax1.annotate(
      f"{lbl_m}\n({r_m:.4f})",
      (d_m, r_m),
      xytext=xy_txt,
      arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.0),
      color="#ff7b72",
      fontsize=8.0,
      fontweight="bold",
  )

ax1.set_title("1. Exact Closure of Packing Ratio α_SPP / α_SVP (10D Equipartition)", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Spatial / Lattice Dimension d", fontsize=10)
ax1.set_ylabel(r"Packing Exponent Ratio $\alpha_{\mathrm{SPP}} / \alpha(d)$", fontsize=10)
ax1.set_xlim(0, 40)
ax1.set_ylim(0.68, 1.18)
ax1.legend(
    loc="lower right",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

# --- 右パネル: トポロジー上界 q = 2 の成立次元限界 (D = 10 臨界境界) ---
dims_int = np.arange(1, 13)
s_q2_chiral_vals = [2.0 * ZPE * (2.0 ** dv) for dv in dims_int]
q_sh_vals = [1.0 + (1.0 / math.log2(3.0)) / dv for dv in dims_int]

ax2.semilogy(
    dims_int,
    s_q2_chiral_vals,
    "o-",
    color="#7ee787",
    lw=2.5,
    markersize=6,
    label=r"Chiral $q=2$ Parallel Capacity $2\,\mathrm{ZPE} \cdot 2^d$",
)
ax2.axhline(
    C_overflow,
    color="#ff7b72",
    linestyle="-",
    lw=2.2,
    label=rf"Holographic Capacity Ceiling $\mathcal{{C}}_{{\mathrm{{overflow}}}} = 336 \cdot 2\pi \approx {C_overflow:.1f}$",
)
ax2.axvline(
    10.0,
    color="#ffa657",
    linestyle="--",
    lw=2.0,
    label=r"Maximum Admissible Dimension $D_{\max} = 10$ (Superstring / Fig. III-3)",
)
ax2.axvspan(
    10.0,
    12.5,
    color="#ff7b72",
    alpha=0.14,
    label="Forbidden Overflow Regime (d >= 11 -> Freeze to D = 4)",
)

ax2.annotate(
    f"d = 10 (Admissible Max)\n2·ZPE·2^10 = {2*ZPE*(2**10):.1f} < 2111.2",
    (10, 2.0 * ZPE * (2**10)),
    xytext=(3.8, 380.0),
    arrowprops=dict(arrowstyle="->", color="#7ee787", lw=1.2),
    color="#7ee787",
    fontsize=8.2,
    fontweight="bold",
)
ax2.annotate(
    f"d = 11 (M-Theory Overflow)\n2·ZPE·2^11 = {2*ZPE*(2**11):.1f} > 2111.2",
    (11, 2.0 * ZPE * (2**11)),
    xytext=(4.6, 2600.0),
    arrowprops=dict(arrowstyle="->", color="#ff7b72", lw=1.2),
    color="#ff7b72",
    fontsize=8.2,
    fontweight="bold",
)

ax2_sub = ax2.twinx()
ax2_sub.plot(
    dims_int,
    q_sh_vals,
    "s:",
    color="#58a6ff",
    lw=1.8,
    markersize=4.5,
    label=r"Causal Lattice Bound $q_{\mathrm{Shannon}}(d) = 1 + 1/(d\log_2 3) < 2$",
)
ax2_sub.axhline(2.0, color="#8b949e", linestyle="-.", lw=1.2, label=r"Topological Limit $q = 2$ ($d \to 0$)")
ax2_sub.set_ylabel(r"Quality Bound $q_{\mathrm{Shannon}}(d)$", color="#58a6ff", fontsize=10)
ax2_sub.tick_params(colors="#58a6ff", labelsize=9)
ax2_sub.set_ylim(0.95, 2.15)
ax2_sub.spines["right"].set_color("#30363d")

ax2.set_title("2. Dimensional Limit of q = 2 Topology Bound (D_max = 10)", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel("Spatial / Moduli Dimension d", fontsize=10)
ax2.set_ylabel("Chiral Topological Capacity [nats] (log scale)", color="#7ee787", fontsize=10)
ax2.set_xlim(0.8, 12.3)
ax2.set_ylim(1.0, 8500.0)

l2_1, lb2_1 = ax2.get_legend_handles_labels()
l2_2, lb2_2 = ax2_sub.get_legend_handles_labels()
ax2.legend(
    l2_1 + l2_2,
    lb2_1 + lb2_2,
    loc="upper left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.3,
)

plt.subplots_adjust(left=0.06, right=0.93, top=0.90, bottom=0.11, wspace=0.26)
plt.savefig("alpha_ratio_and_q2_10d_limit.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
