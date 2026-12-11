import sympy

def is_irregular_prime(p):
    """素数 p が不規則素数（ある B_{2m} の分子を割り切る）か判定し、該当する 2m のリストを返す"""
    if p < 37:
        return []
    hits = []
    for m in range(1, (p - 1) // 2):
        b = sympy.bernoulli(2 * m)
        if b.p % p == 0:
            hits.append(2 * m)
    return hits

def benchmark_perturbed_53edo():
    x, y = 53, 84
    base_a = [(j * y) // x for j in range(x)]
    diff_exact = abs(2**y - 3**x)
    diff_factors = sympy.factorint(diff_exact)
    
    print(f"=== 53平均律 (x, y) = ({x}, {y}), L = {x+y} 摂動ベンチマーク ===")
    print(f"メルカトルコンマ項 |2^84 - 3^53| の素因数分解: {diff_factors}\n")
    
    # 1. 1点摂動 (±1 シフト)
    print("--- [テスト1] 1点摂動 (a_j -> a_j ± 1) ---")
    for idx in range(1, x):
        for delta in [-1, 1]:
            pert_a = list(base_a)
            pert_a[idx] += delta
            # 単調非減少条件 (a_{j-1} <= a_j) を満たすもののみ有効軌道
            if pert_a[idx] < pert_a[idx - 1] or (idx + 1 < x and pert_a[idx] > pert_a[idx + 1]):
                continue
            
            Sx = sum((3**(x - 1 - j)) * (2**pert_a[j]) for j in range(x))
            g = sympy.gcd(Sx, diff_exact)
            if g > 1:
                g_factors = sympy.factorint(g)
                irreg_info = {p: is_irregular_prime(p) for p in g_factors}
                print(f"  [共鳴ヒット] j={idx}, delta={delta:+d}: gcd={g} ({g_factors}), 不規則素数B_2m={irreg_info}")

    # 2. 2点交換摂動 (総シフト数 y=84 を保存した局所ゆらぎ)
    print("\n--- [テスト2] 増分スワップ摂動 (総シフト y=84 保存) ---")
    for idx in range(1, x - 1):
        pert_a = list(base_a)
        # a_idx を +1 または -1 して総和を保たず局所段差を反転
        for delta in [-1, 1]:
            pert_a[idx] = base_a[idx] + delta
            if pert_a[idx] < pert_a[idx - 1] or pert_a[idx] > pert_a[idx + 1]:
                continue
            # このパターンはテスト1と重複するため、2箇所同時摂動 (idx と idx+1 を逆方向にずらす) を検証
            pert_a2 = list(base_a)
            pert_a2[idx] += delta
            pert_a2[idx + 1] -= delta
            if (pert_a2[idx] >= pert_a2[idx - 1] and 
                pert_a2[idx + 1] >= pert_a2[idx] and 
                (idx + 2 >= x or pert_a2[idx + 2] >= pert_a2[idx + 1])):
                Sx = sum((3**(x - 1 - j)) * (2**pert_a2[j]) for j in range(x))
                g = sympy.gcd(Sx, diff_exact)
                if g > 1:
                    g_factors = sympy.factorint(g)
                    irreg_info = {p: is_irregular_prime(p) for p in g_factors}
                    print(f"  [スワップ共鳴] j={idx},{idx+1}, delta={delta:+d}: gcd={g} ({g_factors}), 不規則素数B_2m={irreg_info}")

if __name__ == "__main__":
    benchmark_perturbed_53edo()
