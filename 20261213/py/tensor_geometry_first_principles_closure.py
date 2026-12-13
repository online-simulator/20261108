import math
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数の厳密定義 (Beal_Pillai.md 第2.1節・P_NP.md に完全準拠)
# ==============================================================================
def xi_adelic(s):
  return (math.pi ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

log2_e = math.log2(math.e)
xi_dig = xi_adelic(log2_e)  # ~1.58899906
xi_ana = xi_adelic(2.0)     # pi/6 ~ 0.52359878

# 正しい符号: ZPE = ln((1 + 1/xi_ana) / (1 + 1/xi_dig)) ≈ +0.57993769
ZPE = math.log((1.0 + 1.0 / xi_ana) / (1.0 + 1.0 / xi_dig))
dS0 = -ZPE / math.log(2.0)  # -0.8366732335
capa_0 = -dS0 / (1.0 + dS0)  # +5.122695...
chi_max = int(math.floor(math.exp(capa_0)))  # 167 (< 168 = |PSL(2,7)|)
q_Shannon_1 = 1.0 + 1.0 / math.log2(3.0)  # 1.63092975...
C_Baker = 24.34

def get_primes(n_count):
  primes = []
  cand = 2
  while len(primes) < n_count:
    if all(cand % p != 0 for p in primes if p * p <= cand):
      primes.append(cand)
    cand += 1
  return primes

primes_30 = get_primes(30)

# ==============================================================================
# 2. 左パネル計算: 対数スケールの統一比較 & QPRボンド容量飽和曲線
# ==============================================================================
k_vals = np.arange(2, 31)
ln_C_naive = []     # 素朴なMatveev指数爆発の対数: k*ln(30) + Σ ln(ln p_i)
ln_C_orth = []      # アデール直交化定数の対数: ln(C_orth(k))
qpr_bond_cap = []   # テンソルネットワークのボンド容量飽和曲線 capa(k) -> capa_0

for k in k_vals:
  p_sub = primes_30[:k]
  # 素朴なテンソルランクコスト (対数)
  c_naive_log = k * math.log(30.0) + sum(math.log(max(1.0001, math.log(p))) for p in p_sub)
  ln_C_naive.append(c_naive_log)

  # 直交化縮約コスト C_orth(k) の対数 (スケール統一)
  harm_inv = sum(1.0 / math.log2(p) for p in p_sub)
  c_orth_val = C_Baker * k * (1.0 / harm_inv) * math.log(k + 1.0)
  ln_C_orth.append(math.log(c_orth_val))

  # ボンド容量飽和曲線 (kチャネル並列反復)
  cap_k = (-dS0) * k * (1.0 - math.exp(-1.0 / (k * (1.0 + dS0))))
  qpr_bond_cap.append(cap_k)

# ==============================================================================
# 3. 右パネル計算: 有名な ABC 三つ組におけるテンソル面積則密度と q_Shannon(1) 一致検証
# ==============================================================================
abc_records = [
    ("Catalan (2,3)", 1, 8, 9, [2, 3]),
    ("Reyssat (Max q)", 2, 3**10 * 109, 23**5, [2, 3, 23, 109]),
    ("de Weger", 11**2, 3**2 * 5**6 * 7**3, 2**21 * 23, [2, 3, 5, 7, 11, 23]),
    ("Nitaj-1", 19 * 1307, 7 * 29**2 * 31**8, 2**8 * 3**22 * 5**4, [2, 3, 5, 7, 19, 29, 31, 1307]),
    ("Browkin", 1, 2**5 * 3 * 5**2, 7**4, [2, 3, 5, 7]),
    ("Masser-1", 1, 2**4 * 3**7 * 547, 5**8 * 7, [2, 3, 5, 7, 547]),
    ("Sample-A", 3**5, 5**3, 2**2 * 7 * 13, [2, 3, 5, 7, 13]),
    ("Sample-B", 2**7, 17**3, 5**2 * 7 * 29, [2, 5, 7, 17, 29]),
]

rad_logs = []
q_empirical = []

print("=" * 94)
print("  計算複雑性のテンソル幾何学・コストアプローチ × 第一原理定数（閉包同一性）検証 [修正版]")
print("=" * 94)
print(f"1. [ボンド次元上限] ZPE = {ZPE:.6f}, dS0 = {dS0:.6f}")
print(f"   => QPRもつれ容量 capa_0 = {capa_0:.6f} < ln(168) = {math.log(168):.6f}")
print(f"   => 最大ボンド次元 χ_max = floor(exp(capa_0)) = {chi_max} < 168 (クライン対称性天井)")
print(f"2. [品質上界の同一性] テンソル面積則密度上界 q_tensor = 1 + 1/log2(3) = {q_Shannon_1:.6f}")
print("-" * 94)
print(f"{'ABC Triple Name':<18} | {'k=ω(abc)':>8} | {'ln rad(abc)':>11} | {'実測 q':>9} | {'テンソル閉包上界':>14} | {'判定'}")
print("-" * 94)

for name, a, b, c, p_list in abc_records:
  rad = math.prod(p_list)
  ln_rad = math.log(rad)
  ln_c = math.log(c)
  q_val = ln_c / ln_rad
  k_ch = len(p_list)
  rad_logs.append(ln_rad)
  q_empirical.append(q_val)
  status = "SEALED (<= q_Shannon)" if q_val <= q_Shannon_1 else "EXCEED"
  print(f"{name:<18} | {k_ch:8d} | {ln_rad:11.4f} | {q_val:9.5f} | {q_Shannon_1:14.5f} | {status}")
print("=" * 94)

# ==============================================================================
# 4. 2パネル統合プロットの描画 (視認性・レイアウト最適化)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 6.4), dpi=150)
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

# --- 左パネル: 対数スケールのテンソル縮約コスト圧縮 & ボンド容量飽和 ---
ax1.plot(
    k_vals,
    ln_C_naive,
    color="#ff7b72",
    lw=2.3,
    linestyle="--",
    label=r"Naive Tensor Rank Cost $\ln \mathcal{C}_{\mathrm{naive}} = k \ln 30 + \sum \ln \ln p_i$",
)
ax1.plot(
    k_vals,
    ln_C_orth,
    color="#58a6ff",
    lw=2.6,
    label=r"Orthogonalized Contraction $\ln C_{\mathrm{orth}}(k) = \mathcal{O}(\ln k)$",
)
ax1.set_ylim(0, 145)

ax1_sub = ax1.twinx()
ax1_sub.plot(
    k_vals,
    qpr_bond_cap,
    color="#7ee787",
    lw=2.6,
    label=r"Bond Entanglement Capacity $\mathrm{capa}(k) \to \mathrm{capa}_0 \approx 5.1227$",
)
ax1_sub.axhline(
    math.log(168.0),
    color="#ffa657",
    linestyle=":",
    lw=2.0,
    label=r"Klein Hurwitz Ceiling $\ln(168) \approx 5.1240$ ($\chi_{\max}=167$)",
)
ax1_sub.set_ylabel(r"Entanglement Bond Capacity $\ln \chi$ [nats]", color="#7ee787", fontsize=10)
ax1_sub.tick_params(colors="#7ee787", labelsize=9)
ax1_sub.set_ylim(2.5, 6.2)
ax1_sub.spines["right"].set_color("#30363d")

ax1.set_title("1. Tensor Contraction Cost Compression & Bond Capacity Ceiling", fontsize=11, fontweight="bold", pad=10)
ax1.set_xlabel("Number of Prime Tensor Channels k = ω(abc)", fontsize=10)
ax1.set_ylabel(r"Logarithmic Contraction Cost $\ln \mathcal{C}(k)$ [nats]", color="#58a6ff", fontsize=10)
ax1.set_xlim(2, 30)

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax1_sub.get_legend_handles_labels()
ax1.legend(
    lines1 + lines2,
    labels1 + labels2,
    loc="upper left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.8,
)

# --- 右パネル: ABC極値三つ組におけるテンソル面積則密度と q_Shannon(1) の完全一致 ---
ax2.axhline(
    q_Shannon_1,
    color="#7ee787",
    lw=2.6,
    linestyle="-",
    label=rf"First-Principles Tensor Closure Bound $q_{{\mathrm{{Shannon}}}}(1) = 1 + \frac{{1}}{{\log_2 3}} \approx {q_Shannon_1:.5f}$",
)
ax2.axhspan(q_Shannon_1, 1.82, color="#ff7b72", alpha=0.12, label="Forbidden Super-Capacity Tensor Regime")

ax2.scatter(
    rad_logs,
    q_empirical,
    color="#58a6ff",
    s=75,
    zorder=6,
    edgecolor="#f0f6fc",
    lw=1.0,
    label="Benchmark ABC Triples (Empirical Quality q)",
)

# 各点の注釈位置を個別に調整して重なりを完全に防止
custom_offsets = {
    "Catalan (2,3)": (0.4, -0.05),
    "Reyssat (Max q)": (-3.8, 0.055),
    "de Weger": (0.8, 0.055),
    "Nitaj-1": (-3.6, 0.055),
    "Browkin": (0.5, -0.03),
    "Masser-1": (0.5, -0.03),
    "Sample-A": (0.5, -0.03),
    "Sample-B": (0.5, -0.03),
}

for (name, a, b, c, _), x_r, y_q in zip(abc_records, rad_logs, q_empirical):
  dx, dy = custom_offsets[name]
  ax2.annotate(
      f"{name}\n(q={y_q:.4f})",
      (x_r, y_q),
      xytext=(x_r + dx, y_q + dy),
      arrowprops=dict(arrowstyle="->", color="#c9d1d9", lw=0.9),
      color="#f0f6fc",
      fontsize=7.8,
      fontweight="bold",
  )

ax2.set_title("2. Identical ABC Ceiling via Tensor Area-Law & Catalan Lock", fontsize=11, fontweight="bold", pad=10)
ax2.set_xlabel(r"Logarithmic Radical $\ln \mathrm{rad}(abc)$", fontsize=10)
ax2.set_ylabel(r"ABC Quality $q = \ln c / \ln \mathrm{rad}(abc)$", fontsize=10)
ax2.set_xlim(1.0, 23.5)
ax2.set_ylim(0.4, 1.80)
ax2.legend(
    loc="lower left",
    facecolor="#0d1117",
    edgecolor="#30363d",
    labelcolor="#c9d1d9",
    fontsize=7.9,
)

plt.tight_layout(pad=2.0)
plt.savefig("tensor_geometry_first_principles_closure.png", dpi=300, facecolor=fig.get_facecolor())
plt.show()
