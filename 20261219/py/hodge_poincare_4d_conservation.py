import math
import numpy as np
import matplotlib
matplotlib.use("Agg")  # GUIバックエンドのクラッシュを防止し、確実にPNG保存する設定
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数とアデール情報剛性定数 κ_adelic (master.md 準拠)
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LOG2_E = 1.0 / LN2

def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

DS0 = math.log2(1.0 + 1.0 / xi_adelic(LOG2_E)) - math.log2(1.0 + 1.0 / xi_adelic(2.0))
ZPE = -DS0 * LN2
C_K = math.log10(E) / (2.0 - LOG2_E)
KAPPA_ADELIC = (4.0 * C_K * ZPE) / LN2              # ~ 2.60799810
DELTA_KAPPA = KAPPA_ADELIC - 2.5                    # ~ 0.10799810

# ==============================================================================
# 2. 2パネル可視化 (hodge_poincare_4d_conservation.png)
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
    ax.grid(True, linestyle="--", alpha=0.25, color="#81a1c1")

# --- 左パネル: ホッジ予想 ((p,p) コホモロジー類の代数的サイクル封入) ---
ds_trans = np.linspace(0.0, 2.5, 300)
for p_deg, col_p, lbl_p in [
    (1, "#4cc9f0", r"Codimension $p = 1$ (Lefschetz $(1,1)$ Theorem)"),
    (2, "#06d6a0", r"Codimension $p = 2$ (4-Fold Hodge Cycles)"),
    (3, "#ffd166", r"Codimension $p = 3$ (Calabi-Yau 3-Fold Cycles)"),
]:
    n_sol_hodge = np.exp(-p_deg * KAPPA_ADELIC * ds_trans)
    ax1.plot(ds_trans, n_sol_hodge, color=col_p, lw=2.2, label=lbl_p)

ax1.axhline(1.0, color="#ff6b6b", linestyle="--", lw=1.8, label=r"Integer Cycle Threshold $N_{\mathrm{sol}} = 1$ ($\lfloor N_{\mathrm{sol}} \rfloor = 0$ below)")
ax1.axhspan(0.0, 1.0, color="#ff6b6b", alpha=0.12, label=r"Forbidden Transcendental $(p,p)$ Regime (Sealed)")
ax1.scatter([0.0], [1.0], color="#06d6a0", s=130, marker="*", zorder=8, edgecolor="#ffffff", linewidth=1.0,
            label=r"Algebraic Cycles ($\Delta S_{\mathrm{trans}} = 0 \Rightarrow N_{\mathrm{sol}} = 1$)")

ax1.annotate(
    "All Rational (p,p) Classes\nLocked at Algebraic Origin\n(ΔS_trans = 0, Non-Algebraic = 0)",
    xy=(0.02, 0.98), xytext=(0.55, 0.68),
    arrowprops=dict(arrowstyle="->", color="#06d6a0", lw=1.3),
    color="#e5e9f0", fontsize=8.3, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#06d6a0", alpha=0.92),
)

ax1.set_title("1. Hodge Conjecture via Master Equation M-4 Suppression", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Transcendental Phase Mismatch Entropy $\Delta S_{\mathrm{trans}}$ [nats]", fontsize=10)
ax1.set_ylabel(r"Adelic Cycle State Density $N_{\mathrm{sol}} = \exp(-p\,\kappa_{\mathrm{adelic}}\,\Delta S_{\mathrm{trans}})$", fontsize=9.8)
ax1.set_xlim(-0.08, 2.45)
ax1.set_ylim(-0.03, 1.15)
ax1.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

# --- 右パネル: 次元 D = 1 .. 8 における4次元微分構造保存則 (ポアンカレ予想相図) ---
dims = np.array([1, 2, 3, 4, 5, 6, 7, 8])
rigidity_vals = [0.0, 0.0, 0.0, 1.0 / DELTA_KAPPA, 0.0, 0.0, math.log(28.0) / 7.0 * 4.0, math.log(2.0) / 8.0 * 4.0]
bar_cols = ["#4cc9f0", "#4cc9f0", "#4cc9f0", "#ff6b6b", "#ffd166", "#ffd166", "#ffd166", "#ffd166"]

ax2.bar(dims, rigidity_vals, width=0.55, color=bar_cols, alpha=0.85, edgecolor="#ffffff", linewidth=1.0, zorder=4)

# \iff -> \Leftrightarrow, \not\cong -> \ncong に修正
ax2.axvspan(0.5, 3.5, color="#4cc9f0", alpha=0.10, label=r"$D \leq 3$: Unique Smoothing ($M^D \cong_{\mathrm{top}} S^D \Leftrightarrow \cong_{\mathrm{diff}} S^D$)")
ax2.axvspan(3.5, 4.5, color="#ff6b6b", alpha=0.16, label=r"$D = 4$: Differential Conservation Phase ($S^4_{\mathrm{exotic}} \ncong_{\mathrm{diff}} S^4$)")
ax2.axvspan(4.5, 8.5, color="#ffd166", alpha=0.08, label=r"$D \geq 5$: h-Cobordism Relaxation (Finite $|\Theta_D|$)")

ax2.annotate(
    "Unique D = 4 Conservation Law:\n• Topological Poincaré Holds (Connected)\n• Whitney Trick Fails (2-Knots Locked)\n• Rigidity 1/Δκ ≈ 9.26 (Matter Permanent)",
    xy=(4.0, 1.0 / DELTA_KAPPA), xytext=(4.85, 6.2),
    arrowprops=dict(arrowstyle="->", color="#ff6b6b", lw=1.4),
    color="#e5e9f0", fontsize=8.2, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#ff6b6b", alpha=0.92),
)

ax2.text(2.0, 1.1, "3D Poincaré:\nUnique Smooth $S^3$", color="#4cc9f0", fontsize=8.2, fontweight="bold", ha="center")
ax2.text(7.0, 2.35, "D=7: $|\\Theta_7|=28$\n(Milnor Spheres)", color="#ffd166", fontsize=8.0, fontweight="bold", ha="center")

ax2.set_title("2. Dimensional Phase Diagram: Unique 4D Differential Structure Conservation", fontsize=10.8, fontweight="bold", pad=10)
ax2.set_xlabel(r"Manifold Dimension $D$ (Observable Spacetime $D = 11 - 7 = 4$)", fontsize=10)
ax2.set_ylabel(r"Differential Twist Conservation Rigidity $\mathcal{I}_{\mathrm{diff}}(D)$", fontsize=9.8)
ax2.set_xticks(dims)
ax2.set_ylim(0.0, 10.8)
ax2.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

plt.tight_layout(pad=2.0)
plt.savefig("hodge_poincare_4d_conservation.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved successfully: hodge_poincare_4d_conservation.png")
