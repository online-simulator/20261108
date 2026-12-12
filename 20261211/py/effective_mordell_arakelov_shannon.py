import math
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と厳密定義式 (CSVデータ定義に完全準拠)
# ==============================================================================
C0_digital = 1.0 / math.sqrt(2.0)  # 0.7071067811865475
C_qmin = 0.8725702410567953
log2_e = math.log2(math.e)  # 1.4426950408889634
h_Weil = math.log(209040.0)  # 12.250280900194493 (Mordell-Weil sieve record)

def sharpness(d, g):
  return 2.0 * (2.0 * g + 1.0) * d

def q_shannon(d):
  return 1.0 + (1.0 / math.log2(3.0)) / d

def height_ratio(d, g):
  return sharpness(d, g) * q_shannon(d) - C0_digital

def ln_D_bound(d, g, N, H_faltings=0.0):
  return height_ratio(d, g) * np.log(N) + 12.0 * H_faltings

def N_critical(d, g, q_override=None):
  q_val = q_shannon(d) if q_override is None else q_override
  I_fisher = sharpness(d, g) * d * ((q_val - 1.0) ** 2)
  return math.exp(C_qmin / I_fisher)

# 24次元リーチ格子・球充填密度から定まる探索ギャップ alpha_SPP (P_NP.md 準拠)
# q_sphere = 1 + alpha_SPP ≈ 1.60367 -> N_crit(1,1) ≈ 1.4892
alpha_SPP = math.sqrt(C_qmin / (6.0 * math.log(1.4892)))

# ==============================================================================
# 2. 数値サマリーのコンソール出力
# ==============================================================================
print("=" * 92)
print("  実効モーデル予想（Arakelov-Shannon 高度上界）＆ 臨界導手 N_crit(1,1) 統合比較")
print("=" * 92)
print(f"基準定数: log2(e) = {log2_e:.6f} | h_Weil = ln(209040) = {h_Weil:.6f}")
print("-" * 92)
print("【左パネル】 各 (d, g) における高さ上界 ln D(d,g,N,0) と h_Weil との交点導手 N_int:")
for d, g in [(1, 1), (1, 2), (2, 1), (2, 2)]:
  rat = height_ratio(d, g)
  n_int = math.exp(h_Weil / rat)
  n_cr = N_critical(d, g)
  print(
      f"  (d={d}, g={g}) | ratio = {rat:7.4f} | N_crit = {n_cr:6.4f} | "
      f"h_Weil 交点導手 N_int = {n_int:6.4f}"
  )

print("-" * 92)
print("【右パネル】 (d=1, g=1) における 5つの候補品質上限 q と臨界導手 N_crit(1,1) の比較:")
candidates = [
    ("Round-Robin (5/6)*2", (5.0 / 6.0) * 2.0),
    ("Geometric Equipartition sqrt(8/3)", math.sqrt(8.0 / 3.0)),
    ("Catalan Boundary 1 + 1/log2(3)", q_shannon(1)),
    ("Golden Ratio (1+sqrt(5))/2", (1.0 + math.sqrt(5.0)) / 2.0),
    ("Sphere Packing 1 + alpha_SPP", 1.0 + alpha_SPP),
]
for name, q_c in candidates:
  nc = N_critical(1, 1, q_override=q_c)
  diff_pct = (nc - log2_e) / log2_e * 100.0
  status = "OK (< log2 e)" if nc < log2_e else "BREACH (> log2 e)"
  print(
      f"  {name:<34} | q = {q_c:.5f} | N_crit = {nc:.5f} "
      f"({diff_pct:+6.3f}% vs log2 e) | {status}"
  )
print("=" * 92)

# ==============================================================================
# 3. 2パネル同時比較プロットの描画 (左: 高さ上界比較 / 右: 臨界導手 N_crit 比較)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.2, 6.3), dpi=150)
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

# ------------------------------------------------------------------------------
# 左パネル: 実効モーデル予想の高さ上界 ln D(d,g,N,0) vs Mordell-Weil篩記録 h_Weil
# ------------------------------------------------------------------------------
N_grid = np.linspace(1.0, 5.0, 300)
dg_styles = [
    (1, 1, "#ff7b72", "-", "o", "(d=1, g=1): Baseline Elliptic / Genus-1"),
    (1, 2, "#ffa657", "--", "s", "(d=1, g=2): Genus-2 Hyperelliptic"),
    (2, 1, "#58a6ff", "-.", "^", "(d=2, g=1): Quadratic Field Genus-1"),
    (2, 2, "#7ee787", "-", "D", "(d=2, g=2): Quadratic Field Genus-2"),
]

for d, g, col, ls, mk, lbl in dg_styles:
  y_vals = ln_D_bound(d, g, N_grid, H_faltings=0.0)
  ax1.plot(N_grid, y_vals, color=col, linestyle=ls, lw=2.2, label=lbl)
  # サンプルマーカー（離散点視認用）
  N_pts = np.linspace(1.0, 5.0, 11)
  ax1.scatter(
      N_pts,
      ln_D_bound(d, g, N_pts, H_faltings=0.0),
      color=col,
      marker=mk,
      s=28,
      zorder=4,
  )
  # h_Weil との交点プロット
  n_int = math.exp(h_Weil / height_ratio(d, g))
  if 1.0 <= n_int <= 5.0:
    ax1.scatter(
        [n_int], [h_Weil], color=col, s=85, zorder=7, edgecolor="#f0f6fc", lw=1.2
    )
    if (d, g) == (1, 1):
      ax1.annotate(
          f"Intersection N ≈ {n_int:.2f}\n(ln D = h_Weil)",
          (n_int, h_Weil),
          xytext=(n_int - 0.35, h_Weil - 5.2),
          arrowprops=dict(arrowstyle="->", color=col, lw=1.2),
          color=col,
          fontsize=8.3,
          fontweight="bold",
      )

# Mordell-Weil sieve 記録高さ水平線
ax1.axhline(
    h_Weil,
    color="#f0f6fc",
    linestyle="--",
    lw=1.8,
    label=r"Mordell-Weil Sieve Record $h_{\mathrm{Weil}} = \ln(209040) \approx 12.25$",
)

# 臨界導手 N_crit(1,1) とデジタル境界 log2(e) の垂直参照線
nc_11 = N_critical(1, 1)
ax1.axvline(
    nc_11,
    color="#7ee787",
    linestyle=":",
    lw=1.8,
    label=rf"$N_{{\mathrm{{crit}}}}(1,1) \approx {nc_11:.4f} < \log_2 e \approx {log2_e:.4f}$",
)
ax1.axvline(log2_e, color="#58a6ff", linestyle=":", lw=1.4)

ax1.set_title(
    "1. Effective Mordell Height Bound ln D(d,g,N,0) vs. h_Weil",
    fontsize=11,
    fontweight="bold",
    pad=10,
)
ax1.set_xlabel("Conductor Parameter N", fontsize=10)
ax1.set_ylabel("Height Bound ln D(d,g,N,0) [nats]", fontsize=10)
ax1.set_xlim(0.95, 5.05)
ax1.set_ylim(-1.0, 46.0)
ax1.legend(
    loc="upper left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

# ------------------------------------------------------------------------------
# 右パネル: 臨界導手曲線 N_crit(1,1; q) とデジタル量子化境界 log2(e) の精密比較
# ------------------------------------------------------------------------------
q_grid = np.linspace(1.595, 1.675, 300)
nc_curve = [N_critical(1, 1, q_override=qv) for qv in q_grid]

ax2.plot(
    q_grid,
    nc_curve,
    color="#58a6ff",
    lw=2.5,
    label=r"Critical Conductor Curve $N_{\mathrm{crit}}(1,1; q) = \exp\left(\frac{C_{q\min}}{6(q-1)^2}\right)$",
)

# デジタル量子化境界 log2(e) の水平線
ax2.axhline(
    log2_e,
    color="#ff7b72",
    linestyle="--",
    lw=2.0,
    label=rf"Adelic Digital Boundary $\log_2 e \approx {log2_e:.5f}$",
)
ax2.axhspan(
    log2_e,
    1.515,
    color="#ff7b72",
    alpha=0.12,
    label=r"Causal Violation Zone ($N_{\mathrm{crit}} > \log_2 e$)",
)
ax2.axhspan(
    1.365,
    log2_e,
    color="#7ee787",
    alpha=0.07,
    label=r"Admissible Causal Regime ($1 < N_{\mathrm{crit}} < \log_2 e$)",
)

# 5つの候補モデルのマーカーと注釈
cand_plot_info = [
    ("Round-Robin\n(5/6)*2 = 1.667", (5.0 / 6.0) * 2.0, "#8b949e", "v", (1.648, 1.380)),
    ("Equipartition\n√(8/3) = 1.633", math.sqrt(8.0 / 3.0), "#ffa657", "s", (1.636, 1.416)),
    ("Catalan Boundary (Optimal)\n1 + 1/log2(3) = 1.6309", q_shannon(1), "#7ee787", "*", (1.633, 1.448)),
    ("Golden Ratio\nφ = 1.6180 (Breach)", (1.0 + math.sqrt(5.0)) / 2.0, "#ff7b72", "X", (1.621, 1.468)),
    ("Sphere Packing\n1 + α_SPP = 1.6037 (Breach)", 1.0 + alpha_SPP, "#d2a8ff", "^", (1.607, 1.494)),
]

for lbl, q_c, col, mk, xy_t in cand_plot_info:
  nc_val = N_critical(1, 1, q_override=q_c)
  sz = 150 if mk == "*" else 75
  ax2.scatter(
      [q_c], [nc_val], color=col, marker=mk, s=sz, zorder=6, edgecolor="#0d1117", lw=1.0
  )
  ax2.annotate(
      f"{lbl}\n(N_crit = {nc_val:.4f})",
      (q_c, nc_val),
      xytext=xy_t,
      arrowprops=dict(arrowstyle="->", color=col, lw=1.1),
      color=col,
      fontsize=7.9,
      fontweight="bold",
  )

ax2.set_title(
    "2. Critical Conductor N_crit(1,1) vs. Digital Boundary log2(e)",
    fontsize=11,
    fontweight="bold",
    pad=10,
)
ax2.set_xlabel("Candidate Quality Ceiling q", fontsize=10)
ax2.set_ylabel("Baseline Critical Conductor N_crit(1,1)", fontsize=10)
ax2.set_xlim(1.595, 1.675)
ax2.set_ylim(1.368, 1.512)
ax2.legend(
    loc="lower left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

plt.tight_layout(pad=2.0)
plt.savefig(
    "effective_mordell_arakelov_shannon.png", dpi=300, facecolor=fig.get_facecolor()
)
plt.show()
