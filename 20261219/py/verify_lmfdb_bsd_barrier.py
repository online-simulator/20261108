import argparse
import csv
import json
import math
import os
import time
import urllib.request
import urllib.parse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import quad

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# ==============================================================================
# 1. 第一原理定数と統一マスター方程式パラメータ (master.md 第1章・第4章準拠)
# ==============================================================================
PI = math.pi
GAMMA_1 = 14.134725141734693790

def _integrand(t: float) -> float:
    return math.log(t / (2.0 * PI)) / ((t * math.log(t)) ** 2)

integral_val, _ = quad(_integrand, GAMMA_1, np.inf)
L_INF = math.sqrt(2.0 * PI * integral_val)          # ~ 0.2391632423
D_CRIT = 1.0 / math.sqrt(L_INF)                     # ~ 2.04481 (下部臨界次元)
D_GAUSS = math.sqrt(2.0 * PI)                       # ~ 2.50663 (ガウス拡散極限)
D_BARRIER_3D = 3.0                                  # 3次元トポロジカル・掛谷障壁

def calc_bsd_master_invariants(N_E: float, r_an: int, I_E: float):
    """
    master.md 第4.1節:
      d_eff(E) = sqrt( 2*(1 + r_an)*(1 + ln(I(E))/ln(N_E)) / L_inf )
      log10 N_sol(E) = -4*(1 + r_an)^2 * log10(N_E * I(E))
    """
    n_deg = 2.0
    W = n_deg * (1.0 + float(r_an))
    scale_factor = 1.0 + math.log(max(I_E, 1e-12)) / math.log(max(N_E, 2.0))
    d_eff = math.sqrt(max(0.0, (W * scale_factor) / L_INF))
    d_ideal = math.sqrt(W / L_INF)

    log10_N_sol = -(W ** 2) * math.log10(max(N_E * I_E, 1.0))
    log10_N_ideal = -(W ** 2) * math.log10(max(N_E, 1.0))
    return d_eff, d_ideal, log10_N_sol, log10_N_ideal

CREMONA_ALLBSD_BASE = ""
LMFDB_API_URL = ""

def fetch_lmfdb_curves(
    cache_csv: str = "lmfdb_ec_bsd_cache.csv",
    max_per_rank: int = 10000,
    max_conductor: int = 500000,
    force_refresh: bool = False,
) -> list[dict]:
    """
    LMFDB / Cremona 公式 allbsd 実測データベースから楕円曲線データ
    (conductor, rank, regulator, sha) を一括取得してローカル CSV へキャッシュする。
    """
    if os.path.exists(cache_csv) and not force_refresh and os.path.getsize(cache_csv) > 100:
        print(f"[キャッシュ読込] '{cache_csv}' から LMFDB/Cremona 実測データをロードしています...")
        rows = []
        with open(cache_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append({
                    "lmfdb_label": row["lmfdb_label"],
                    "conductor": float(row["conductor"]),
                    "rank": int(row["rank"]),
                    "regulator": float(row["regulator"]),
                    "sha": int(row["sha"]),
                })
        print(f" -> ロード完了: {len(rows):,} 本の実測楕円曲線")
        return rows

    print("=== LMFDB / Cremona 公式 allbsd データベースから実測楕円曲線を取得中 ===")
    all_records: list[dict] = []
    rank_counts: dict[int, int] = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}

    # Cremona allbsd ファイルブロック (0-9999, 10000-19999, ..., 490000-499999)
    # 特にランク r=3 (5077a1) や r=4 (234446a1) を確実に含むブロックを優先巡回
    block_starts = [0, 10000, 20000, 50000, 100000, 200000, 230000, 300000, 400000]
    block_starts = [b for b in block_starts if b < max_conductor]

    for b_start in block_starts:
        b_end = b_start + 9999
        fname = f"allbsd.{b_start:05d}-{b_end:05d}" if b_start < 100000 else f"allbsd.{b_start}-{b_end}"
        url = f"{CREMONA_ALLBSD_BASE}/{fname}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                lines = resp.read().decode("utf-8", errors="ignore").splitlines()
        except Exception as exc:
            print(f"  [取得スキップ] {fname}: {exc}")
            continue

        added_in_block = 0
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # 例: 11 a 1 0 5 5 0.2538418608559106843377589233 1.269209304279553421688794616 1 1
            # または間に方程式 [...] が入る場合も考慮して数値トークンを抽出
            parts = line.split()
            if len(parts) < 9:
                continue
            try:
                cond = float(parts[0])
                if cond < 11.0 or cond > max_conductor:
                    continue
                iso = parts[1]
                num = parts[2]
                # 方程式文字列 "[...]" が入っている場合はスキップして数値列を取得
                num_tokens = [p for p in parts[3:] if not p.startswith("[")]
                if len(num_tokens) < 7:
                    continue
                rk = int(num_tokens[0])
                # num_tokens: [rank, torsion, tamagawa, L_special, period, regulator, sha]
                reg = float(num_tokens[5])
                sha = int(round(float(num_tokens[6])))
                lbl = f"{int(cond)}{iso}{num}"

                is_landmark = lbl in {"11a1", "37a1", "43a1", "53a1", "197a1", "389a1", "681b1", "1150b1", "5077a1", "234446a1"}
                if rk in rank_counts and (is_landmark or rank_counts[rk] < max_per_rank or (rk == 0 and sha >= 4)):
                    if reg > 0.0 and sha >= 1:
                        all_records.append({
                            "lmfdb_label": lbl,
                            "conductor": cond,
                            "rank": rk,
                            "regulator": reg,
                            "sha": sha,
                        })
                        rank_counts[rk] += 1
                        added_in_block += 1
            except (ValueError, IndexError):
                continue

        print(f"  {fname} 読込完了 (+{added_in_block:,} 本 | 累計: {len(all_records):,} 本, 内訳={rank_counts})")

    if all_records:
        with open(cache_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["lmfdb_label", "conductor", "rank", "regulator", "sha"])
            writer.writeheader()
            writer.writerows(all_records)
        print(f"=== キャッシュ保存完了: '{cache_csv}' ({len(all_records):,} 本) ===")
    else:
        print("[注意] データを取得できませんでした。ネットワーク接続を確認してください。")

    return all_records

# ==============================================================================
# 3. 全数監査レポート出力 & 図4-1（実測データ版）の描画
# ==============================================================================
def audit_and_plot_lmfdb(records: list[dict], out_png: str = "img/bsd_master_equation_verification_lmfdb.png"):
    if not records:
        return

    by_rank: dict[int, list[dict]] = {0: [], 1: [], 2: [], 3: [], 4: []}
    sha_ge4_r0: list[dict] = []
    violations_r_ge2: list[dict] = []

    for rec in records:
        N_val = rec["conductor"]
        r_val = rec["rank"]
        I_val = rec["regulator"] * float(rec["sha"])
        d_eff, d_ideal, log10_N, log10_Ni = calc_bsd_master_invariants(N_val, r_val, I_val)
        rec["d_eff"] = d_eff
        rec["d_ideal"] = d_ideal
        rec["log10_N_sol"] = log10_N
        rec["log10_N_ideal"] = log10_Ni

        if r_val in by_rank:
            by_rank[r_val].append(rec)
        if r_val >= 2 and d_eff <= D_BARRIER_3D:
            violations_r_ge2.append(rec)
        if r_val == 0 and rec["sha"] >= 4:
            sha_ge4_r0.append(rec)

    print("\n" + "=" * 96)
    print(f"  【LMFDB 実測データ全数監査レポート】 総検証曲線数: {len(records):,} 本")
    print("=" * 96)
    print(f"{'ランク r':<10} | {'曲線数':>8} | {'最小 d_eff(E)':>14} | {'最大 d_eff(E)':>14} | {'d_eff > 3.0 達成率':>20}")
    print("-" * 96)

    for r_val in [0, 1, 2, 3, 4]:
        sub = by_rank[r_val]
        if not sub:
            continue
        d_vals = [x["d_eff"] for x in sub]
        above_3 = sum(1 for d in d_vals if d > D_BARRIER_3D)
        pct_3 = (above_3 / len(sub)) * 100.0
        print(f"Rank r={r_val:<3} | {len(sub):8,d} | {min(d_vals):14.4f} | {max(d_vals):14.4f} | {above_3:7,d}/{len(sub):<7,d} ({pct_3:6.2f}%)")

    print("-" * 96)
    print(f"・高ランク (r >= 2) の 3D障壁 (d_eff > 3.0) 例外違反数 : {len(violations_r_ge2)} 件 (完全保護判定: {'PASS' if len(violations_r_ge2)==0 else 'CHECK'})")
    if sha_ge4_r0:
        sha_above_3 = sum(1 for x in sha_ge4_r0 if x["d_eff"] > D_BARRIER_3D)
        print(f"・非自明 Sha (r = 0, |Sha| >= 4) の 3D障壁突破率    : {sha_above_3:,d} / {len(sha_ge4_r0):,d} ({sha_above_3/len(sha_ge4_r0)*100:.2f}%)")
    print("=" * 96 + "\n")

    # --- 2パネルプロット描画 (master.md 図4-1 の実測大規模版) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16.5, 6.8), dpi=220)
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

    N_grid = np.logspace(0.8, 6.0, 300)
    rank_styles = [
        (0, "#4cc9f0", r"Rank $r=0$ Ideal Baseline ($I=1$)"),
        (1, "#ffd166", r"Rank $r=1$ Typical Scaling"),
        (2, "#d2a8ff", r"Rank $r=2$ Ideal Baseline ($I=1$)"),
        (3, "#f72585", r"Rank $r=3$ Ideal Baseline ($I=1$)"),
        (4, "#c77dff", r"Rank $r=4$ Ideal Baseline ($I=1$)"),
    ]
    for r_line, c_line, l_str in rank_styles:
        if r_line == 1:
            y_line = np.sqrt(np.maximum(0.0, 2.0 * (1.0 + np.log(0.15 * np.log(N_grid)) / np.log(N_grid)) / L_INF))
        else:
            y_line = np.full_like(N_grid, math.sqrt(2.0 * (1.0 + r_line) / L_INF))
        ax1.plot(N_grid, y_line, linestyle="-.", color=c_line, lw=1.4, alpha=0.55, label=l_str)

    # 実測 LMFDB クラウドをプロット
    cloud_colors = {0: "#4cc9f0", 1: "#ffd166", 2: "#d2a8ff", 3: "#f72585", 4: "#c77dff"}
    for r_val in [0, 1, 2, 3, 4]:
        sub = by_rank[r_val]
        if not sub:
            continue
        ax1.scatter(
            [x["conductor"] for x in sub],
            [x["d_eff"] for x in sub],
            color=cloud_colors[r_val],
            alpha=0.25,
            s=10,
            zorder=3,
        )

    ax1.axhspan(1.2, D_CRIT, color="#ff6b6b", alpha=0.14, label=rf"Localized Phase ($d < d_{{\mathrm{{crit}}}} \approx {D_CRIT:.3f}$)")
    ax1.axhspan(D_CRIT, D_BARRIER_3D, color="#06d6a0", alpha=0.10, label=r"Diffusive Phase ($d_{\mathrm{crit}} < d < 3.0$)")
    ax1.axhspan(D_BARRIER_3D, 7.6, color="#4cc9f0", alpha=0.10, label=r"Topological / Higher-Rank & $|\mathrm{Sha}|$ Barrier ($d > 3.0$)")

    ax1.axhline(D_CRIT, color="#ff6b6b", linestyle="--", lw=1.8)
    ax1.axhline(D_GAUSS, color="#e377c2", linestyle=":", lw=1.4)
    ax1.axhline(D_BARRIER_3D, color="#4cc9f0", linestyle="--", lw=1.8)

    # Cremona 実測データから r=0, |Sha|=4 の曲線（導手 1150 優先、なければ最小導手）を自動検索
    sha4_candidates = sorted(
        [r for r in records if r["rank"] == 0 and r["sha"] == 4],
        key=lambda x: (0 if int(x["conductor"]) == 1150 else 1, x["conductor"]),
    )
    sha4_item = sha4_candidates[0] if sha4_candidates else None

    # 代表ベンチマーク曲線のハイライト
    highlights = [
        ("11a1", "11a1 (r=0, Sha=1)", "#4cc9f0", (-24, 18), (-35, 16)),
        ("681b1", "681b1 (r=0, Sha=9)", "#06d6a0", (16, 20), (18, -80)),
        ("37a1", "37a1 (Min r=1)", "#ff6b6b", (-75, -12), (-122, -24)),
        ("43a1", "43a1 (r=1)", "#ff9f1c", (-60, -8), (-38, -42)),
        ("53a1", "53a1 (r=1)", "#ffd166", (-60, -8), (-30, -102)),
        ("197a1", "197a1 (r=1)", "#ffb703", (-50, 86), (-40, -62)),
        ("389a1", "389a1 (Min r=2)", "#d2a8ff", (-55, 72), (122, 8)),
        ("5077a1", "5077a1 (Min r=3)", "#f72585", (-120, 34), (-145, 8)),
        ("234446a1", "234446a1 (Min r=4)", "#c77dff", (-130, -28), (-155, 16)),
    ]
    if sha4_item is not None:
        lbl_s4 = sha4_item["lmfdb_label"]
        highlights.insert(2, (lbl_s4, f"{lbl_s4} (r=0, Sha=4)", "#2ec4b6", (-50, 20), (22, 16)))

    rec_map = {r["lmfdb_label"]: r for r in records}

    # 右パネル背景曲線
    d_axis = np.linspace(1.2, 6.8, 300)
    for r_c, ls_c in [(0, "--"), (1, "-"), (2, ":"), (3, "-."), (4, "--")]:
        W_c = 2.0 * (1.0 + r_c)
        ax2.plot(d_axis, -W_c * L_INF * (d_axis ** 2) * math.log10(500.0), color="#81a1c1", linestyle=ls_c, lw=1.2, alpha=0.42)

    ax2.axvline(D_CRIT, color="#ff6b6b", linestyle="--", lw=1.8, label=rf"$d_{{\mathrm{{crit}}}} \approx {D_CRIT:.3f}$ (37a1 Min Reg)")
    ax2.axvline(D_BARRIER_3D, color="#4cc9f0", linestyle="--", lw=1.8, label=r"3D / Kakeya Barrier ($d = 3.0$)")
    ax2.axvspan(1.2, D_CRIT, color="#ff6b6b", alpha=0.12)
    ax2.axvspan(D_CRIT, D_BARRIER_3D, color="#06d6a0", alpha=0.08)
    ax2.axvspan(D_BARRIER_3D, 6.8, color="#4cc9f0", alpha=0.08)

    for key_lbl, disp_lbl, col, off1, off2 in highlights:
        if key_lbl not in rec_map:
            continue
        item = rec_map[key_lbl]
        N_val = item["conductor"]
        d_eff = item["d_eff"]
        d_ideal = item["d_ideal"]
        log10_N = item["log10_N_sol"]
        log10_Ni = item["log10_N_ideal"]

        ax1.scatter([N_val], [d_eff], color=col, s=90, zorder=7, edgecolor="#ffffff", linewidth=1.0)
        ax1.annotate(
            f"{disp_lbl}\n(d={d_eff:.2f})",
            xy=(N_val, d_eff),
            xytext=off1,
            textcoords="offset points",
            color=col,
            fontsize=7.6,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#0b0f17", edgecolor=col, alpha=0.88),
            arrowprops=dict(arrowstyle="->", color=col, alpha=0.85, lw=1.1),
        )

        ax2.scatter([d_ideal], [log10_Ni], color=col, alpha=0.40, s=45, edgecolor="#ffffff", zorder=5)
        ax2.scatter([d_eff], [log10_N], color=col, marker="*", s=145, edgecolor="#ffffff", linewidth=0.9, zorder=8)
        ax2.annotate(
            "",
            xy=(d_eff, log10_N),
            xytext=(d_ideal, log10_Ni),
            arrowprops=dict(arrowstyle="->", color=col, lw=1.3, ls="--", alpha=0.70),
        )
        ax2.annotate(
            f"{disp_lbl}\n(d={d_eff:.2f})",
            xy=(d_eff, log10_N),
            xytext=off2,
            textcoords="offset points",
            color=col,
            fontsize=7.6,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#0b0f17", edgecolor=col, alpha=0.88),
            arrowprops=dict(arrowstyle="->", color=col, alpha=0.85, lw=1.1),
        )

    ax1.set_xscale("log")
    ax1.set_xlim(5.5, 1.5e6)
    ax1.set_ylim(1.35, 7.55)
    ax1.set_title(f"1. Empirical LMFDB BSD Scan ({len(records):,} Curves) on d_eff(E)", fontsize=10.8, fontweight="bold", pad=10)
    ax1.set_xlabel(r"Elliptic Curve Conductor $N_E$ (Log Scale)", fontsize=10)
    ax1.set_ylabel(r"Effective Dimension $d_{\mathrm{eff}}(E)$", fontsize=10)
    ax1.legend(loc="upper left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.4, ncol=2)

    ax2.scatter([], [], color="#d8dee9", alpha=0.45, s=45, edgecolor="#ffffff", label=r"Ideal Base ($I_{full}(E) = 1.0$)")
    ax2.scatter([], [], color="#ffd166", marker="*", s=140, edgecolor="#ffffff", label=r"Actual BSD Curve ($I_{cell}(E) = \mathrm{Reg}\cdot|\mathrm{Sha}|$)")
    ax2.set_title(r"2. Self-Consistent Cell Density $\log_{10} N_{\mathrm{sol}}(E) = -4(1+r)^2 \log_{10}(N_E I_{cell}(E))$", fontsize=10.6, fontweight="bold", pad=10)
    ax2.set_xlabel(r"Effective Dimension $d_{\mathrm{eff}}(E)$", fontsize=10)
    ax2.set_ylabel(r"Log Adelic Cell State Density $\log_{10} N_{\mathrm{sol}}(E)$", fontsize=10)
    ax2.set_xlim(1.30, 6.75)
    ax2.set_ylim(-590, 55)
    ax2.legend(loc="lower left", facecolor="#0b0f17", edgecolor="#3b4252", labelcolor="#e5e9f0", fontsize=7.8)

    os.makedirs(os.path.dirname(out_png) or ".", exist_ok=True)
    plt.tight_layout(pad=2.0)
    plt.savefig(out_png, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"[実測LMFDB検証図版] を '{out_png}' に保存しました。")

def main():
    parser = argparse.ArgumentParser(description="LMFDB 公開 API による楕円曲線数万本規模 BSD 3D障壁全数検証")
    parser.add_argument("--max-per-rank", type=int, default=5000, help="各ランク r=0..4 あたりの最大取得曲線数")
    parser.add_argument("--max-conductor", type=int, default=500000, help="取得する最大導手 N_E")
    parser.add_argument("--cache", default="lmfdb_ec_bsd_cache.csv", help="ローカルCSVキャッシュパス")
    parser.add_argument("--refresh", action="store_true", help="キャッシュを無視してLMFDBから再取得する")
    parser.add_argument("--out", default="img/bsd_master_equation_verification_lmfdb.png", help="出力画像パス")
    args = parser.parse_args()

    records = fetch_lmfdb_curves(
        cache_csv=args.cache,
        max_per_rank=args.max_per_rank,
        max_conductor=args.max_conductor,
        force_refresh=args.refresh,
    )
    audit_and_plot_lmfdb(records, out_png=args.out)

if __name__ == "__main__":
    main()

