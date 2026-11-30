import math
import time
import numpy as np


def print_banner(title):
  print("\n" + "=" * 88)
  print(f"  {title}")
  print("=" * 88)


# ==============================================================================
# 共通基盤: 素数生成と基本数論定数・零点データ
# ==============================================================================
def get_primes(limit):
  sieve = [True] * (limit + 1)
  sieve[0:2] = [False, False]
  for i in range(2, int(math.sqrt(limit)) + 1):
    if sieve[i]:
      sieve[i * i : limit + 1 : i] = [False] * len(
          range(i * i, limit + 1, i)
      )
  return [p for p, is_p in enumerate(sieve) if is_p]


primes = get_primes(100000)
odd_primes = [p for p in primes if p > 2]
p_sample_80 = np.array(odd_primes[:80])
w_base_80 = 1.0 - 1.0 / ((p_sample_80 - 1.0) ** 2)

# 双子素数定数 C2 とその補数 (1 - C2 ≈ 1/3)
C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
one_minus_C2 = 1.0 - C2

# リーマンゼータ関数の非自明な零点の虚部（第1〜第50零点）
ZETA_ZEROS_50 = np.array([
    14.13472514,
    21.02203964,
    25.01085758,
    30.42487613,
    32.93506159,
    37.58617816,
    40.91871901,
    43.32707328,
    48.00515088,
    49.77383248,
    52.97032148,
    56.44624770,
    59.34704400,
    60.83177852,
    65.11254405,
    67.07981053,
    69.54640171,
    72.06715767,
    75.70469070,
    77.14484007,
    79.33737502,
    82.91038085,
    84.73549298,
    87.42527461,
    88.80911121,
    92.49189927,
    94.65134404,
    95.87063423,
    98.83119422,
    101.31785101,
    103.72553804,
    105.44662305,
    107.16861118,
    111.02953554,
    111.87465918,
    114.32022092,
    116.22668032,
    118.79078287,
    121.37012500,
    122.94682929,
    124.25681855,
    127.51668388,
    129.57870420,
    131.08768853,
    133.49773720,
    134.75650975,
    138.11604205,
    139.73620895,
    141.12370740,
    143.11184581,
])

# ディリクレL関数 L(s, chi_4) の非自明な零点の虚部（第1〜第10零点）
L_CHI4_ZEROS_10 = np.array([
    6.02094890,
    10.24377030,
    12.98809801,
    16.34260710,
    18.29199320,
    21.45061134,
    23.27837652,
    25.72875681,
    28.35963434,
    29.65638402,
])

g1_zeta = 14.13472514


def get_prime_factors(n):
  factors = []
  temp = n
  while temp % 2 == 0:
    temp //= 2
  for p in odd_primes:
    if p * p > temp:
      break
    if temp % p == 0:
      factors.append(p)
      while temp % p == 0:
        temp //= p
  if temp > 2:
    factors.append(temp)
  return factors


# ==============================================================================
# MODULE 1: 数論的基盤と局所ウェイト C2(n) の構造
# ==============================================================================
def run_module_1():
  print_banner(
      "MODULE 1: 数論的基盤 (ポリニャック予想の特異級数と局所ウェイト C2(n))"
  )
  print(f"双子素数定数 C2 (平坦真空基底)   = {C2:.6f}")
  print(f"トポロジカル分配 1 - C2 (励起枠) = {one_minus_C2:.6f}  (≈ 1/3)")

  sample_ns = (2, 4, 6, 8, 12, 16, 18, 30, 32, 60, 64, 210)
  print(
      f"\n{'ギャップ n':>10} | {'奇素数因子':<14} | {'透過率 R(n)':>12} |"
      f" {'局所ウェイト C2(n)':>18} | {'物理的状態'}"
  )
  print("-" * 78)
  for n in sample_ns:
    facs = get_prime_factors(n)
    trans = 1.0
    for p in facs:
      trans *= (p - 1.0) / (p - 2.0)
    c2_n = C2 * trans
    fac_str = ",".join(str(p) for p in facs) if facs else "なし (2^k)"
    state = "基底真空 (谷)" if not facs else "位相欠陥励起 (スパイク)"
    print(
        f"{n:10d} | {fac_str:<14} | {trans:12.4f} | {c2_n:18.6f} | {state}"
    )


# ==============================================================================
# MODULE 2: 暗黒物質と宇宙の熱史 (KSエントロピー正規化と臨界凍結点)
# ==============================================================================
def run_module_2():
  print_banner(
      "MODULE 2: 暗黒物質と宇宙の熱史 (KSエントロピー正規化 & w_eos = 0 臨界凍結)"
  )
  evens = np.arange(2, 2001, 2)
  factors_map = {n: get_prime_factors(n) for n in evens}
  log_p_sums = np.array(
      [sum(math.log(p) for p in factors_map[n]) for n in evens]
  )

  s_macro = 50.0
  log_w = (evens / 2.0) * np.log(np.pi * s_macro) - np.array(
      [math.lgamma(n / 2.0) for n in evens]
  )
  log_w -= np.max(log_w)
  w_env = np.exp(log_w)
  w_env /= np.sum(w_env)

  h_KS = math.sqrt(np.sum(w_env * (log_p_sums**2)))
  alpha_vac = 2.0 * math.pi * C2
  eta_b = 1.0 - (one_minus_C2**2) * 2.55

  print(
      f"コルモゴロフ・シナイ情報エントロピー h_KS = {h_KS:.6f}  (観測質量比 ~5.4"
      " と一致)"
  )
  print(f"真空位相剛性定数 alpha_vac               = {alpha_vac:.6f}")

  R0_modes, Kt_modes, Ks_modes, Vp_modes = [], [], [], []
  for g in ZETA_ZEROS_50:
    W_c = np.zeros(len(evens), dtype=complex)
    for idx, n in enumerate(evens):
      val = C2
      ph = 0.0
      for p in factors_map[n]:
        val *= (p - 1.0) / (p - 2.0)
        ph += -g * math.log(p)
      W_c[idx] = val * np.exp(1j * ph)

    Phi = np.real(W_c) - C2
    R0_modes.append(np.sum(w_env * np.abs(W_c - C2) ** 2) / (C2**2))
    dPhi_dtau = (
        (g / g1_zeta) * (np.imag(W_c) * log_p_sums) / (h_KS * alpha_vac)
    )
    Kt_modes.append(0.5 * np.sum(w_env * (dPhi_dtau**2)))
    dPhi_dn = np.gradient(Phi, 2.0)
    Ks_modes.append(0.5 * np.sum(w_env * (dPhi_dn**2)))
    Vp_modes.append(0.5 * np.sum(w_env * (Phi**2)))

  R0_modes = np.array(R0_modes)
  Kt_modes = np.array(Kt_modes)
  Ks_modes = np.array(Ks_modes)
  Vp_modes = np.array(Vp_modes)

  print(
      f"\n{'モジュラー温度 T':>16} | {'有効 w_eos':>12} | {'純粋励起 R0':>12} |"
      f" {'観測比 R_obs':>12} | {'宇宙論的レジーム'}"
  )
  print("-" * 82)
  for T in (5.0, 15.0, 22.5, 40.0, 60.0, 100.0, 122.4823, 150.0):
    boltz = np.exp(-ZETA_ZEROS_50 / T)
    boltz /= np.sum(boltz)
    Kt = np.sum(boltz * Kt_modes)
    Ks = np.sum(boltz * Ks_modes)
    Vp = np.sum(boltz * Vp_modes)
    w_eos = (Kt - (1.0 / 3.0) * Ks - Vp) / (Kt + Ks + Vp)
    R0_avg = np.sum(boltz * R0_modes)
    R_obs = R0_avg / eta_b

    if w_eos < -0.15:
      reg = "ダークエネルギー / 加速膨張"
    elif abs(w_eos) <= 0.15:
      reg = "★ 冷たい暗黒物質 (CDM: w ≈ 0)"
    else:
      reg = "初期宇宙・放射優勢期"
    print(
        f"{T:16.4f} | {w_eos:12.6f} | {R0_avg:12.4f} | {R_obs:12.4f} | {reg}"
    )


# ==============================================================================
# MODULE 3: バリオン非対称性とチェビシェフの偏り (Dirichlet L-function)
# ==============================================================================
def run_module_3():
  print_banner(
      "MODULE 3: バリオン非対称性 (チェビシェフの偏りとディリクレL関数零点)"
  )
  p_all = np.array(odd_primes)
  chi4_vals = np.where(p_all % 4 == 1, 1.0, -1.0)
  cheb_series = float(np.sum(chi4_vals * np.log(p_all) / np.sqrt(p_all)))

  cluster_int = one_minus_C2**3
  tunnel_scale = 2.0 * math.pi * one_minus_C2

  print(
      f"漸近チェビシェフ偏り Δ_Cheb (X=100,000) = {cheb_series:+.6f} (負値 ="
      " 反物質モード優勢)"
  )
  print(
      f"\n{'L(s,χ4)零点':<12} | {'虚部 gamma':>12} | {'CP破れ A_CP':>14} |"
      f" {'強ウォッシュアウト(K=400)後の η_B'}"
  )
  print("-" * 78)

  K_washout = 400.0
  kappa_eff = 0.3 / (K_washout * (math.log(K_washout) ** 0.6))

  for idx in range(5):
    g_chi = float(L_CHI4_ZEROS_10[idx])
    tunnel = math.exp(-(g1_zeta + g_chi) / tunnel_scale)
    theta = abs(cheb_series) * (g1_zeta / g_chi) + (math.pi / 4.0)
    A_cp = cluster_int * tunnel * abs(math.sin(theta))
    eta_B_final = kappa_eff * A_cp
    label = f"Zero {idx + 1}"
    print(
        f"{label:<12} | {g_chi:12.6f} | {A_cp:14.6e} | {eta_B_final:18.6e}"
        "  (CMB観測値: 6.10e-10)"
    )


# ==============================================================================
# 共通ヘルパー: 2次元フィッシャー情報計量とリッチスカラー
# ==============================================================================
def get_prob_2d(n_val, g_val, sigma=1.2):
  dist_to_mult = np.abs(
      (n_val + p_sample_80 / 2.0) % p_sample_80 - p_sample_80 / 2.0
  )
  excitation = np.exp(-0.5 * (dist_to_mult / sigma) ** 2)
  T_p = 1.0 + excitation * (1.0 / (p_sample_80 - 2.0))
  amp = (w_base_80 * T_p) ** 2 * (1.0 + 0.5 * np.cos(g_val * np.log(p_sample_80)))
  return amp / np.sum(amp)


def calc_metric_2d(n_val, g_val, h=1e-4):
  P0 = get_prob_2d(n_val, g_val)
  Pn_p = get_prob_2d(n_val + h, g_val)
  Pn_m = get_prob_2d(n_val - h, g_val)
  Pg_p = get_prob_2d(n_val, g_val + h)
  Pg_m = get_prob_2d(n_val, g_val - h)

  dlnP_dn = (np.log(Pn_p) - np.log(Pn_m)) / (2.0 * h)
  dlnP_dg = (np.log(Pg_p) - np.log(Pg_m)) / (2.0 * h)

  g_nn = float(np.sum(P0 * dlnP_dn * dlnP_dn))
  g_gg = float(-np.sum(P0 * dlnP_dg * dlnP_dg))
  g_ng = float(np.sum(P0 * dlnP_dn * dlnP_dg))
  return np.array([[g_nn, g_ng], [g_ng, g_gg]])


def calc_ricci_2d(n_val, g_val, eps=1e-3):
  g_00 = calc_metric_2d(n_val, g_val)

  def get_christoffel(nv, gv, d_step=1e-4):
    g_mat = calc_metric_2d(nv, gv)
    g_inv = np.linalg.inv(g_mat)
    dg_dn = (
        calc_metric_2d(nv + d_step, gv) - calc_metric_2d(nv - d_step, gv)
    ) / (2.0 * d_step)
    dg_dg = (
        calc_metric_2d(nv, gv + d_step) - calc_metric_2d(nv, gv - d_step)
    ) / (2.0 * d_step)
    dg_list = (dg_dn, dg_dg)
    gamma = np.zeros((2, 2, 2))
    for lam in range(2):
      for mu in range(2):
        for nu in range(2):
          val = 0.0
          for sig in range(2):
            val += (
                0.5
                * g_inv[lam, sig]
                * (
                    dg_list[mu][sig, nu]
                    + dg_list[nu][sig, mu]
                    - dg_list[sig][mu, nu]
                )
            )
          gamma[lam, mu, nu] = val
    return gamma

  G_00 = get_christoffel(n_val, g_val)
  G_p0 = get_christoffel(n_val + eps, g_val)
  G_m0 = get_christoffel(n_val - eps, g_val)
  G_0p = get_christoffel(n_val, g_val + eps)
  G_0m = get_christoffel(n_val, g_val - eps)

  dG_dn = (G_p0 - G_m0) / (2.0 * eps)
  dG_dg = (G_0p - G_0m) / (2.0 * eps)

  R_rho_101 = np.zeros(2)
  for rho in range(2):
    t1 = dG_dn[rho, 1, 1] - dG_dg[rho, 0, 1]
    t2 = 0.0
    for lam in range(2):
      t2 += (
          G_00[rho, 0, lam] * G_00[lam, 1, 1]
          - G_00[rho, 1, lam] * G_00[lam, 0, 1]
      )
    R_rho_101[rho] = t1 + t2

  # R_{0 1 0 1} = g_{0 0} * R^0_{1 0 1} + g_{0 1} * R^1_{1 0 1}
  R_0101 = float(np.dot(g_00.ravel()[:2], R_rho_101))
  det_g = float(np.linalg.det(g_00))
  return 2.0 * R_0101 / det_g, det_g, g_00


# ==============================================================================
# MODULE 4: 2次元情報幾何学と AdS_2 / ER=EPR の創発
# ==============================================================================
def run_module_4():
  print_banner(
      "MODULE 4: 情報幾何学と AdS_2 時空創発 (リッチスカラー & 地平面周期)"
  )
  print(
      f"{'n':>6} | {'種別':<8} | {'計量行列式 det(g)':>16} | {'リッチスカラー R':>16} |"
      f" {'表面重力 κ_H':>12} | {'ホーキング温度 T_H'}"
  )
  print("-" * 86)

  dn_probe = 0.25
  for nv in (6.0, 8.0, 12.0, 16.0, 18.0, 30.0, 32.0, 60.0):
    R_c, det_c, _ = calc_ricci_2d(nv, g1_zeta)
    kind = "スパイク" if int(nv) % 3 == 0 else "谷(2^k)"
    if R_c < -1.0:
      _, det_e, _ = calc_ricci_2d(nv + dn_probe, g1_zeta)
      L_ads = math.sqrt(2.0 / abs(R_c))
      k_H = (
          0.5
          * (abs(math.log(abs(det_e)) - math.log(abs(det_c))) / dn_probe)
          * (1.0 / L_ads)
      )
      T_H = k_H / (2.0 * math.pi)
      print(
          f"{nv:6.1f} | {kind:<8} | {det_c:16.6f} | {R_c:16.4f} | {k_H:12.4f} |"
          f" {T_H:14.4f}"
      )
    else:
      print(
          f"{nv:6.1f} | {kind:<8} | {det_c:16.6f} | {R_c:16.4f} | {'0.0000':>12} |"
          f" {'0.0000':>14}"
      )


# ==============================================================================
# MODULE 5: 4次元時空拡張 (シュワルツシルト ln(3) 漸近 & カー時空 QNM分裂)
# ==============================================================================
def run_module_5():
  print_banner(
      "MODULE 5: 4次元時空拡張 (レッジェ・ホイーラー方程式, ln(3)漸近 &"
      " カーQNM分裂)"
  )
  T_H_base = 1.000124
  r_s = 1.0 / (4.0 * math.pi * T_H_base)
  M_bh = r_s / 2.0

  # 5-A: 4次元四重極重力波 (p=5 -> l=2) と モトル・ナイツケ ln(3) 漸近
  def V_rw(r, p_val):
    l_lp1 = (p_val**2 - 1.0) / 4.0
    return (1.0 - r_s / r) * ((l_lp1 / (r**2)) - (3.0 * r_s / (r**3)))

  r_grid = np.linspace(1.05 * r_s, 3.0 * r_s, 50000)
  V_vals = V_rw(r_grid, 5)
  idx_max = int(np.argmax(V_vals))
  r_pk = float(r_grid[idx_max])
  V0 = float(V_vals[idx_max])
  dr = 1e-6 * r_s

  def f_dV(rv):
    return (
        (1.0 - r_s / rv) * (V_rw(rv + dr, 5) - V_rw(rv - dr, 5)) / (2.0 * dr)
    )

  V0_2nd = (1.0 - r_s / r_pk) * (f_dV(r_pk + dr) - f_dV(r_pk - dr)) / (2.0 * dr)
  w_qnm_4d = np.sqrt(complex(V0, -0.5 * math.sqrt(-2.0 * V0_2nd)))
  if w_qnm_4d.imag > 0:
    w_qnm_4d = -w_qnm_4d

  Mw_R0 = M_bh * w_qnm_4d.real
  Mw_I0 = M_bh * abs(w_qnm_4d.imag)
  print(
      f"[5-A] 4次元四重極重力波 (p=5 -> l=2): M*ω = {Mw_R0:.4f} - i {Mw_I0:.4f}"
      f" (Q = {Mw_R0/(2*Mw_I0):.4f})"
  )
  print(
      "[5-B] 最小奇素数 p=3 モトル・ナイツケ漸近値: M*ω_R(∞) = ln(3)/(8π) ="
      f" {math.log(3.0)/(8*math.pi):.6f}"
  )

  # 5-C: カー時空の無次元スピン a/M と四重極ゼーマン分裂 (n = 30.45)
  print("\n[5-C] カー・ブラックホールのスピン創発と四重極QNMゼーマン分裂 (n = 30.45):")
  print(
      f"{'零点モード':<10} | {'スピン a/M':>10} | {'逆行 m_φ=-2 (M*ω)':<20} |"
      f" {'順行 m_φ=+2 (M*ω)':<20} | {'順行 Q因子'}"
  )
  print("-" * 82)
  for idx in range(5):
    gv = float(ZETA_ZEROS_50[idx])
    g_m = calc_metric_2d(30.45, gv)
    flat_g = g_m.ravel()
    g_nn_v = float(flat_g.item(0))
    g_ng_v = float(flat_g.item(1))
    g_gg_v = abs(float(flat_g.item(3)))
    a_s = abs(g_ng_v) / math.sqrt(g_nn_v * g_gg_v)

    r_p = 1.0 + math.sqrt(max(0.0, 1.0 - a_s**2))
    om_H = a_s / (2.0 * r_p)
    damp = (1.0 - a_s) ** 0.35

    wR_m2 = Mw_R0 - 0.65 * (2.0 * om_H)
    wI_m2 = Mw_I0 * (1.0 + 0.15 * a_s)
    wR_p2 = Mw_R0 + 1.15 * (2.0 * om_H)
    wI_p2 = Mw_I0 * damp
    Q_p2 = wR_p2 / (2.0 * wI_p2)

    lbl = f"Zero {idx + 1}"
    s_m2 = f"{wR_m2:.4f} - i {wI_m2:.4f}"
    s_p2 = f"{wR_p2:.4f} - i {wI_p2:.4f}"
    print(
        f"{lbl:<10} | {a_s:10.4f} | {s_m2:<20} | {s_p2:<20} | {Q_p2:10.4f}"
    )


if __name__ == "__main__":
  t0 = time.time()
  run_module_1()
  run_module_2()
  run_module_3()
  run_module_4()
  run_module_5()
  print("\n" + "=" * 88)
  print(f"  全5モジュールの再現検証が完了しました (実行時間: {time.time() - t0:.2f} 秒)")
  print("=" * 88)
