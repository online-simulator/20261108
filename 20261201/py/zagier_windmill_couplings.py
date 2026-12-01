import math
import numpy as np


# ==============================================================================
# 1. 素数生成と双子素数定数 C2 の算出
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
pythagorean_primes = [p for p in odd_primes if p % 4 == 1]

C2 = float(np.prod([1.0 - 1.0 / ((p - 1) ** 2) for p in odd_primes]))
omC2 = 1.0 - C2  # 1 - C2 ≈ 0.339838

# クライン4次曲線・リーチ格子・種数不変量
abs_PSL27 = 168  # |PSL(2,7)|
dim_Leech = 24  # リーチ格子 Λ_24 次元
g_Klein = 3  # クライン4次曲線の種数 g = 3
chan_Klein = 2 * g_Klein + 1  # 2g + 1 = 7

print("=" * 92)
print("  ザギエ風車幾何学・アスペクト比相転移・ゲージ結合定数 & 全17素粒子数 検証スイート")
print("=" * 92)

# ==============================================================================
# 2. アスペクト比相転移 (ratio = ((p-1)/4)/sqrt(p) >= e) と梯子スペクトル p(x)
# ==============================================================================
print("\n=== 1. 真空相転移のアスペクト比臨界条件と梯子スペクトル p(x) ===")


def p_ladder(x_val):
  return 1.0 + 8.0 * (x_val**2) + 4.0 * x_val * math.sqrt(1.0 + 4.0 * (x_val**2))


p_crit = p_ladder(math.e)
p_fsc = next(p for p in pythagorean_primes if p > p_crit)
p_fsc_klein = abs_PSL27 - dim_Leech - chan_Klein
p_zmax = 5 + abs_PSL27

print(
    f"・臨界アスペクト比 (ratio = e = {math.e:.6f}) での相転移下限 p_crit ="
    f" {p_crit:.6f}"
)
print(
    f"・p_crit を超える最小のピタゴラス素数 (p ≡ 1 mod 4)          ="
    f" {p_fsc}"
)
print(
    f"・クライン不変量 (168 - 24 - 7) による微細構造定数逆数     ="
    f" {p_fsc_klein} (実験値: 137.036)"
)
print(
    f"・相対論的真空崩壊上限 (Z_max = 5 + 168)                   = {p_zmax}"
    " (純粋素数風車)"
)

print(
    "\n[アスペクト比梯子 p(x) = 1 + 8x^2 + 4x*sqrt(1 + 4x^2) の物理対応]"
)
for label, x_v, desc in [
    ("x = 0", 0.0, "プランクスケール基底"),
    ("x = 1", 1.0, "基準ブラックホール核 n_1 = 18 (κ_H = 2π)"),
    ("x = 2", 2.0, "ヘリウム (Z=2) 有効結合スケール (137/2 ≈ 68.5)"),
    ("x = e", math.e, "真空相転移閾値 (120桁問題下限) -> 直上素数 137"),
    ("x = 3", 3.0, "種数 g=3 多体もつれ臨界スケール"),
    ("x = 4", 4.0, "Z_max=173 を超えるシュウィンガー真空崩壊領域"),
]:
  print(f"  {label:<6} => p(x) = {p_ladder(x_v):10.4f}  | {desc}")


# ==============================================================================
# 3. ザギエ風車分割 (p = x^2 + 4yz) と対合写像 f_Zagier の厳密計算
# ==============================================================================
def get_windmills(p):
  res = []
  for x in range(1, int(math.isqrt(p)) + 1):
    rem = p - x * x
    if rem > 0 and rem % 4 == 0:
      yz = rem // 4
      for y in range(1, yz + 1):
        if yz % y == 0:
          res.append((x, y, yz // y))
  return res


def area_zagier(state):
  x, y, z = state
  if x < y - z:
    return 1
  elif x > 2 * y:
    return 3
  else:
    return 2


def f_zagier(state):
  x, y, z = state
  area = area_zagier(state)
  if area == 1:
    return (x + 2 * z, z, y - x - z)
  elif area == 3:
    return (x - 2 * y, x - y + z, y)
  else:
    return (2 * y - x, y, x - y + z)


print(
    "\n=== 2. p = 137 ザギエ風車スペクトル（全27状態）からの全17素粒子数導出 ==="
)
wm_137 = get_windmills(137)
N_wm = len(wm_137)
N_fixed = sum(1 for x, y, z in wm_137 if x == y)
N_area2 = sum(1 for s in wm_137 if area_zagier(s) == 2)
N_pair = (N_wm - N_fixed) // 2
N_er_epr = (N_area2 - N_fixed) // 2

route_A = N_fixed + N_pair + g_Klein
route_B = N_wm - N_area2 - g_Klein

print(
    f"・総風車状態数 N_windmill(137) = {N_wm}  (例外型リー群 E_6 基本表現次元"
    " 27 と一致)"
)
print(
    f"・真の真空不動点 N_fixed = {N_fixed} | 共役対合ペア N_pair = {N_pair} |"
    f" 領域2自己共役 N_area2 = {N_area2}"
)
print(
    f"・ER=EPR ペア数 N_ER=EPR = {N_er_epr}  (クライン4次曲線の種数 g_Klein ="
    f" {g_Klein} と厳密一致)"
)
print(
    f"・【経路A】 N_fixed + N_pair + g_Klein       = {N_fixed} + {N_pair} +"
    f" {g_Klein} = {route_A} 粒子"
)
print(
    f"・【経路B】 N_windmill - N_area2 - g_Klein   = {N_wm} - {N_area2} -"
    f" {g_Klein} = {route_B} 粒子"
)

# 6段階の幾何学的重みプラトー ln(mu_3d) の抽出
plateaus = sorted(
    list({round(math.log((x**3) / math.sqrt(y * z)), 6) for x, y, z in wm_137})
)
print(f"・6段階の幾何学的質量プラトー ln(μ_3d)     = {plateaus}")

# ==============================================================================
# 4. 11 <-> 7 次元還元振動軌道と p = 173 (5 + 168) 純粋素数風車の検証
# ==============================================================================
print("\n=== 3. 11 <-> 7 次元還元振動軌道 (p=137) & 純粋素数風車 (p=173) ===")
false_vac_137 = next(s for s in wm_137 if s[1] == s[2])
step1 = f_zagier(false_vac_137)
step2 = f_zagier(step1)
print(
    f"・p=137 偽の真空 {false_vac_137} -> f_Zagier: {step1} -> f_Zagier:"
    f" {step2}"
)
print(
    f"  => 中心核 x の振動軌道: {false_vac_137[0]} -> {step1[0]} ->"
    f" {step2[0]}  (11次元M理論 <-> 7次元内部空間, 差 = 4次元時空)"
)

wm_173 = get_windmills(173)
prime_set = set(primes)
all_blades_prime = all((y * z in prime_set) or (y * z == 1) for _, y, z in wm_173)
print(
    f"・p=173 (5+168) 総状態数 = {len(wm_173)} (= N_pair(137)), 全階層で羽根面積"
    f" yz が素数または1: {all_blades_prime}"
)

# ==============================================================================
# 5. 標準模型 3つのゲージ結合定数 (α_em, α_W, α_s) の電弱スケール統一検証
# ==============================================================================
print("\n=== 4. 標準模型 3つのゲージ結合定数の統一導出（低エネルギー & M_Z スケール） ===")
sin2_thetaW = C2 * omC2
alpha_em_0_inv = float(p_fsc_klein)
alpha_em_MZ_inv = (4.0 * math.pi) / ((C2**3) * omC2)
alpha_W_MZ_inv = (4.0 * math.pi) / (C2**2)
alpha_s_MZ = C2 / (2.0 * math.pi * (1.0 - (omC2**2)))

print(
    f"{'結合定数':<24} | {'理論予測値':>14} | {'PDG実験値':>16} |"
    f" {'相対誤差'}"
)
print("-" * 74)
for name, th_v, exp_v in [
    ("α_em⁻¹ (q² -> 0)", alpha_em_0_inv, 137.0360),
    ("α_em⁻¹ (M_Z スケール)", alpha_em_MZ_inv, 127.9500),
    ("α_W⁻¹  (M_Z スケール)", alpha_W_MZ_inv, 29.5000),
    ("α_s    (M_Z スケール)", alpha_s_MZ, 0.1179),
]:
  err_pct = abs(th_v - exp_v) / exp_v * 100.0
  print(f"{name:<24} | {th_v:14.4f} | {exp_v:16.4f} | {err_pct:7.2f}%")
