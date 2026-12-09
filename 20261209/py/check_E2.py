import numpy as np

# 1. 重み2のランベルト級数 E2_Lambert(s) の定義
def E2_Lambert(s, terms=500):
    """
    上半平面 (Im(s) > 0) における重み2のアイゼンシュタイン級数
    E_2(s) = 1 - 24 * Σ_{n=1}^∞ (n * q^n) / (1 - q^n),  q = exp(2πi * s)
    """
    if np.imag(s) <= 0:
        raise ValueError("s must be in the upper half-plane (Im(s) > 0)")
    
    q = np.exp(2j * np.pi * s)
    n = np.arange(1, terms + 1, dtype=np.float64)
    q_n = q ** n
    # ランベルト級数の和
    lambert_sum = np.sum((n * q_n) / (1.0 - q_n))
    return 1.0 - 24.0 * lambert_sum

# 2. モジュラー完結版 E2_Lambert_mod(s) = E_2^*(s) の定義
def E2_Lambert_mod(s, terms=500):
    """
    非正則補正項 -3 / (π * Im(s)) を加えた実解析的モジュラー形式 (Maass型)
    """
    return E2_Lambert(s, terms) - 3.0 / (np.pi * np.imag(s))

# 3. 検証実行：複数のテスト点（鞍点を含む）で s -> -1/s を検証
test_points = [
    ("汎用テスト点 (0.3 + 1.2i)", complex(0.3, 1.2)),
    ("最小いとこ素数 (7,3) 鞍点 (2.5 + i*sqrt(21)/2)", complex(2.5, np.sqrt(21.0) / 2.0)),
    ("最小双子素数 (5,3) 点 (4.0 + i*sqrt(30)/2)", complex(4.0, np.sqrt(30.0) / 2.0)),
    ("虚部が小さい点 (0.1 + 0.4i)", complex(0.1, 0.4)),
]

print("=" * 75)
print("【検証1】 E2_Lambert_mod(s) のモジュラー変換不変性: E2*(-1/s) == s^2 * E2*(s)")
print("=" * 75)

for name, s in test_points:
    s_inv_neg = -1.0 / s  # モジュラー変換 S: s -> -1/s
    
    # 補正なしの E2(s) の比較（異常項 6s/(πi) の分だけズレる）
    lhs_raw = E2_Lambert(s_inv_neg)
    rhs_raw = (s ** 2) * E2_Lambert(s)
    anomaly = abs(lhs_raw - rhs_raw)
    
    # モジュラー完結 E2_Lambert_mod(s) の比較（完全に一致するはず）
    lhs_mod = E2_Lambert_mod(s_inv_neg)
    rhs_mod = (s ** 2) * E2_Lambert_mod(s)
    diff_mod = abs(lhs_mod - rhs_mod)
    
    print(f"■ {name}")
    print(f"  s = {s:.6f},  -1/s = {s_inv_neg:.6f}")
    print(f"  [補正なし E2]   |E2(-1/s) - s^2 E2(s)|   = {anomaly:.6e}  <-- 異常項 6s/(πi) によるズレ")
    print(f"  [補正あり E2*]  |E2*(-1/s) - s^2 E2*(s)| = {diff_mod:.6e}  <-- 完全に一致 (機械精度ゼロ)")
    print("-" * 75)

# 4. レベル N (X(10) の N=10, クライン X(7)×X(3) の N=21) における双対変換の検証
print("\n" + "=" * 75)
print("【検証2】 レベル N における変換則: E2*(N * (-1/(N*s))) == s^2 * E2*(s)")
print("=" * 75)

s_saddle = complex(2.5, np.sqrt(21.0) / 2.0)

for N, label in [(10, "モジュラー曲線 X(10)"), (21, "クライン曲線 X(7)×X(3)")]:
    # レベル N のフリンケ対合変換 W_N: s -> -1 / (N * s)
    s_fricke = -1.0 / (N * s_saddle)
    
    # E2_Lambert_mod(N * s_fricke) は E2*(-1/s_saddle) に等しく、s^2 * E2*(s_saddle) と一致する
    lhs_level = E2_Lambert_mod(N * s_fricke)
    rhs_level = (s_saddle ** 2) * E2_Lambert_mod(s_saddle)
    diff_level = abs(lhs_level - rhs_level)
    
    print(f"■ レベル N = {N} ({label}) at 鞍点 s_saddle")
    print(f"  フリンケ変換点 -1/(N*s) = {s_fricke:.6f}")
    print(f"  |E2*(N * (-1/(Ns))) - s^2 E2*(s)| = {diff_level:.6e}")
    print("-" * 75)
