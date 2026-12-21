import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.special import gamma, zeta

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数（master.md & particle.md の完全統合）
# ==============================================================================
PI = math.pi
E = math.e
LN2 = math.log(2.0)
LOG2_E = 1.0 / LN2

# アデール情報剛性定数 κ_adelic と基本トンネル作用量子 S_0
def xi_adelic(s: float) -> float:
    return (PI ** (-s / 2.0)) * float(gamma(s / 2.0)) * float(zeta(s))

DS0 = math.log2(1.0 + 1.0 / xi_adelic(LOG2_E)) - math.log2(1.0 + 1.0 / xi_adelic(2.0))
ZPE = -DS0 * LN2
C_K = math.log10(E) / (2.0 - LOG2_E)
KAPPA_ADELIC = (4.0 * C_K * ZPE) / LN2              # ~ 2.60799810
DELTA_KAPPA = KAPPA_ADELIC - 2.5                    # ~ 0.10799810
S0_QUANTUM = LN2 / DELTA_KAPPA                      # ~ 6.418142

# 双子素数定数 C2 と真空トンネル尺度 Λ_tun
def get_primes(limit: int):
    sieve = [True] * (limit + 1)
    sieve[0:2] = [False, False]
    for i in range(2, int(math.sqrt(limit)) + 1):
        if sieve[i]:
            sieve[i * i : limit + 1 : i] = [False] * len(range(i * i, limit + 1, i))
    return [p for p, is_p in enumerate(sieve) if is_p]

odd_primes = [p for p in get_primes(100000) if p > 2]
C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
OMC2 = 1.0 - C2                                     # ~ 0.339838
ALPHA_VAC = 2.0 * PI * C2                           # ~ 4.147922
LAMBDA_TUN = 2.0 * PI * OMC2                        # ~ 2.135263

# リーマン・ディリクレ零点
G1_Z = 14.13472514
G3_Z = 25.01085758
G1_D = 6.02094890
G2_D = 10.24377030

# 電弱基準スケール [eV]
V_EW = 246.22e9
M_0 = V_EW / math.sqrt(2.0)                         # ~ 174.1038 GeV

# 幾何・色荷結合因子 G_i(C2)
G_TOP = 1.0 - 1.0 / (2.0 * PI * ALPHA_VAC)
G_BOT = 1.2 * OMC2
G_STR = G_BOT * OMC2
G_LEP = 5.0 / 4.0

# ==============================================================================
# 2. 荷電フェルミオン9種 & ウィーク・ヒッグスボソン3種の精密差分分解
# ==============================================================================
# (名称, 記号, 実測質量[eV], 有理数グリッド ν_th, 分数表記, G_i(C2), ΔS_i, セクター色)
fermion_data = [
    ("Top",     "t",   172.76e9,    0.0,      "0",    G_TOP, 0.0,                  "#ff6b6b"),
    ("Bottom",  "b",     4.18e9,    7.0/12.0, "7/12", G_BOT, G1_D,                 "#ff9f1c"),
    ("Tau",     "τ",     1.77686e9, 5.0/7.0,  "5/7",  G_LEP, G2_D,                 "#ffd166"),
    ("Charm",   "c",     1.27e9,    3.0/4.0,  "3/4",  G_TOP, G2_D,                 "#4cc9f0"),
    ("Muon",    "μ",   105.658e6,   7.0/6.0,  "7/6",  G_LEP, G2_D + G1_D,          "#a8dadc"),
    ("Strange", "s",    93.4e6,     7.0/6.0,  "7/6",  G_STR, 2.0 * G1_D,           "#00b4d8"),
    ("Down",    "d",     4.67e6,    5.0/3.0,  "5/3",  G_BOT, G1_D + G1_Z,          "#06d6a0"),
    ("Up",      "u",     2.16e6,    7.0/4.0,  "7/4",  G_TOP, G3_Z,                 "#52b788"),
    ("Electron","e",     0.51100e6, 2.0,      "2",    G_LEP, G2_D + G1_Z + 0.5*G1_D,"#90be6d"),
]

records = []
print("=" * 108)
print("  【精密差分解析：有理数グリッド ν_th vs トンネル項 ν_tun + 幾何・色荷シフト δν_geom】")
print("=" * 108)
print(f"{'粒子名':<10} | {'実測 ν_emp':>10} | {'グリッド ν_th':>13} | {'合計 ν_tot':>10} | {'トンネル ν_tun':>13} | {'幾何シフト δν_geom':>17}")
print("-" * 108)

for name, sym, m_obs, nu_th, frac_s, g_val, ds_val, col in fermion_data:
    nu_emp = math.log(M_0 / m_obs) / S0_QUANTUM
    nu_tun = ds_val / (LAMBDA_TUN * S0_QUANTUM)
    dnu_geom = -math.log(g_val) / S0_QUANTUM
    nu_tot = nu_tun + dnu_geom
    records.append({
        "name": f"{name} ({sym})",
        "sym": sym,
        "m_obs": m_obs,
        "nu_emp": nu_emp,
        "nu_th": nu_th,
        "frac": frac_s,
        "nu_tun": nu_tun,
        "dnu_geom": dnu_geom,
        "nu_tot": nu_tot,
        "col": col,
    })
    print(f"{name+' ('+sym+')':<10} | {nu_emp:10.4f} | {frac_s:>5} ({nu_th:6.4f}) | {nu_tot:10.4f} | {nu_tun:13.4f} | {dnu_geom:+17.4f}")
print("=" * 108)

# ==============================================================================
# 3. 2パネル統合可視化 (fine_structure_splitting_verification.png)
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.8), dpi=150)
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

# --- 左パネル：全9荷電フェルミオンの成分分解（ν_tun + δν_geom vs ν_th & 実測 ν_emp） ---
y_pos = np.arange(len(records))[::-1]
labels_y = [f"{r['name']}  [{r['frac']}]" for r in records]

for y, r in zip(y_pos, records):
    # トンネル項 ν_tun の水平バー
    ax1.barh(y, r["nu_tun"], height=0.52, color="#4cc9f0", alpha=0.75, edgecolor="#ffffff", linewidth=0.6,
             label="Tunneling Term $\\nu_{\\mathrm{tun}} = \\Delta S_i / (\\Lambda_{\\mathrm{tun}}\\mathcal{S}_0)$" if y == y_pos[0] else None)
    
    # 幾何シフト δν_geom の加算/減算ベクトル（矢印）
    start_x = r["nu_tun"]
    end_x = r["nu_tot"]
    shift_col = "#ff6b6b" if r["dnu_geom"] > 0 else "#06d6a0"
    if abs(r["dnu_geom"]) > 0.005:
        ax1.annotate(
            "",
            xy=(end_x, y),
            xytext=(start_x, y),
            arrowprops=dict(arrowstyle="->", color=shift_col, lw=2.4),
            zorder=6,
        )

# 理論合計 ν_tot（丸）、理論グリッド ν_th（白ダイヤ）、実測値 ν_emp（黄星）
ax1.scatter([r["nu_tot"] for r in records], y_pos, color="#ff9f1c", s=70, zorder=7, edgecolor="#ffffff", linewidth=0.9,
            label="Theoretical Sum $\\nu_{\\mathrm{tot}} = \\nu_{\\mathrm{tun}} + \\delta\\nu_{\\mathrm{geom}}$")
ax1.scatter([r["nu_th"] for r in records], y_pos, color="#ffffff", marker="D", s=50, zorder=8, edgecolor="#0b0f17", linewidth=0.9,
            label="Rational Grid $\\nu_i^{\\mathrm{th}}$ (master.md)")
ax1.scatter([r["nu_emp"] for r in records], y_pos, color="#ffd166", marker="*", s=115, zorder=9, edgecolor="#0b0f17", linewidth=0.7,
            label="Empirical Index $\\nu_{\\mathrm{emp}}$")

# 凡例用のダミー矢印
ax1.plot([], [], color="#06d6a0", lw=2.4, label="Colorless Lepton Shift $\\delta\\nu_{\\mathrm{geom}} < 0$ (Mass Lift)")
ax1.plot([], [], color="#ff6b6b", lw=2.4, label="QCD Color Shift $\\delta\\nu_{\\mathrm{geom}} > 0$ (Mass Suppression)")

ax1.set_yticks(y_pos)
ax1.set_yticklabels(labels_y, fontsize=9.0, fontweight="bold")
ax1.set_title("1. Fine-Structure Decomposition: Tunneling vs. Geometric/Color Shift", fontsize=10.8, fontweight="bold", pad=10)
ax1.set_xlabel(r"Dimensionless Action Index $\nu_i = \ln(m_0 / m_i) / \mathcal{S}_0$", fontsize=10)
ax1.set_xlim(-0.08, 2.22)
ax1.legend(loc="upper right", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.6)

# --- 右パネル：タウ・チャーム分離 & ミューオン・ストレンジ縮退分離の拡大図 ---
# 2つの二重項ペアの比較：Group A (Tau vs Charm), Group B (Muon vs Strange)
rec_map = {r["sym"]: r for r in records}
tau_r, charm_r = rec_map["τ"], rec_map["c"]
muon_r, str_r = rec_map["μ"], rec_map["s"]

# 背景ゾーンのハイライト
ax2.axvspan(0.66, 0.80, color="#ffd166", alpha=0.07, label="Tau–Charm Splitting Zone (Shared $\\gamma_{2,\\chi_4}$)")
ax2.axvspan(1.11, 1.23, color="#00b4d8", alpha=0.07, label="Muon–Strange Degenerate Shell ($\\nu^{\\mathrm{th}} = 7/6$)")

# 有理数グリッド基準線
ax2.axvline(5.0/7.0, color="#ffd166", linestyle=":", lw=1.6, alpha=0.85)
ax2.axvline(3.0/4.0, color="#4cc9f0", linestyle=":", lw=1.6, alpha=0.85)
ax2.axvline(7.0/6.0, color="#ffffff", linestyle="--", lw=1.8, alpha=0.85)

ax2.text(5.0/7.0 - 0.006, 3.68, "Grid 5/7\n(0.7143)", color="#ffd166", ha="right", fontsize=8.0, fontweight="bold")
ax2.text(3.0/4.0 + 0.006, 3.68, "Grid 3/4\n(0.7500)", color="#4cc9f0", ha="left", fontsize=8.0, fontweight="bold")
ax2.text(7.0/6.0, 3.68, "Shared Shell 7/6 (1.1667)", color="#ffffff", ha="center", fontsize=8.3, fontweight="bold")

pair_items = [
    (3.1, tau_r,   "Tau (τ): 1.777 GeV",     "#ffd166"),
    (2.3, charm_r, "Charm (c): 1.270 GeV",   "#4cc9f0"),
    (1.3, muon_r,  "Muon (μ): 105.7 MeV",    "#a8dadc"),
    (0.5, str_r,   "Strange (s): 93.4 MeV",  "#00b4d8"),
]

for yp, r, title_txt, col in pair_items:
    # トンネル項の基準点（四角）
    ax2.scatter([r["nu_tun"]], [yp], color="#81a1c1", marker="s", s=70, zorder=6, edgecolor="#ffffff", linewidth=0.8)
    # 幾何シフトのベクトル矢印
    shift_c = "#ff6b6b" if r["dnu_geom"] > 0 else "#06d6a0"
    ax2.annotate(
        "",
        xy=(r["nu_tot"], yp),
        xytext=(r["nu_tun"], yp),
        arrowprops=dict(arrowstyle="->", color=shift_c, lw=2.5),
        zorder=7,
    )
    # 最終合計位置（丸）と実測位置（星）
    ax2.scatter([r["nu_tot"]], [yp], color=col, s=95, zorder=8, edgecolor="#ffffff", linewidth=1.0)
    ax2.scatter([r["nu_emp"]], [yp], color="#ffffff", marker="*", s=130, zorder=9, edgecolor="#0b0f17", linewidth=0.7)

    # 詳細注釈ボックス
    offset_x = -0.015 if r["sym"] in ("τ", "μ") else 0.015
    ha_str = "right" if r["sym"] in ("τ", "μ") else "left"
    if r["sym"] == "s":
        # ストレンジは右から左へ大きくシフトするためテキスト位置を調整
        txt_x = r["nu_tot"] + 0.012
        ha_str = "left"
    elif r["sym"] == "μ":
        txt_x = r["nu_tot"] - 0.012
        ha_str = "right"
    elif r["sym"] == "τ":
        txt_x = r["nu_tot"] - 0.012
        ha_str = "right"
    else:
        txt_x = r["nu_tot"] + 0.012
        ha_str = "left"

    ax2.text(
        txt_x, yp + 0.14,
        f"{title_txt}\nν_tun={r['nu_tun']:.4f}, δν={r['dnu_geom']:+.4f}\n→ ν_tot={r['nu_tot']:.4f} (obs: {r['nu_emp']:.4f})",
        color=col, fontsize=7.6, fontweight="bold", ha=ha_str, va="bottom",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#0b0f17", edgecolor=col, alpha=0.90)
    )

# 分離メカニズムの解説ボックス
ax2.text(
    0.96, 2.9,
    "1. Tau–Charm Splitting:\n• Identical Tunneling (ν_tun = 0.7475)\n• Purely separated by G_i(C₂):\n  Δν_τc = +0.0409 ≈ 3/4 - 5/7 = 1/28",
    color="#e5e9f0", fontsize=7.8, fontweight="bold", ha="center",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#ffd166", alpha=0.92),
)
ax2.text(
    0.96, 0.8,
    "2. Muon–Strange Cancellation:\n• Tunneling diff: Δν_tun = -0.3081\n• Color shift diff: Δν_geom = +0.3427\n• Near-cancellation leaves tiny split:\n  Δν_μs = +0.0345 around 7/6",
    color="#e5e9f0", fontsize=7.8, fontweight="bold", ha="center",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#0b0f17", edgecolor="#00b4d8", alpha=0.92),
)

ax2.scatter([], [], color="#81a1c1", marker="s", s=60, edgecolor="#ffffff", label=r"Pure Tunneling Base $\nu_{\mathrm{tun}}$")
ax2.scatter([], [], color="#ffd166", s=80, edgecolor="#ffffff", label=r"Total Theory $\nu_{\mathrm{tot}} = \nu_{\mathrm{tun}} + \delta\nu_{\mathrm{geom}}$")
ax2.scatter([], [], color="#ffffff", marker="*", s=110, edgecolor="#0b0f17", label=r"Empirical Value $\nu_{\mathrm{emp}}$")

ax2.set_title("2. Zoomed Splitting Mechanism: (τ vs. c) and (μ vs. s)", fontsize=10.8, fontweight="bold", pad=10)
ax2.set_xlabel(r"Dimensionless Action Index $\nu_i$", fontsize=10)
ax2.set_yticks([])
ax2.set_xlim(0.55, 1.32)
ax2.set_ylim(0.0, 4.05)
ax2.legend(loc="lower center", ncol=3, facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.3)

plt.tight_layout(pad=2.0)
plt.savefig("fine_structure_splitting_verification.png", dpi=300, facecolor=fig.get_facecolor())
plt.close(fig)
print("Saved successfully: fine_structure_splitting_verification.png")
