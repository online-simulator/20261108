import math

def kl_divergence_collatz(M, N=2):
    """
    底 N の幾何分布 mu_Haar(m) = (N-1)*N^(-m) (期待値 N/(N-1) = 2 for N=2) を基準とし、
    平均勾配 alpha = log_N(M) を持つ最大エントロピー分布の KL レート I(alpha) を計算する。
    """
    alpha = math.log(M, N)
    # e^(-theta) = 1 - 1/alpha
    p = 1.0 / alpha
    q = 1.0 - p
    # mu_theta(m) = p * q^(m-1), mu_Haar(m) = (1/2) * (1/2)^(m-1) = 2^(-m)
    # D_KL = sum_{m=1}^inf p * q^(m-1) * ln( (p * q^(m-1)) / 2^(-m) )
    #      = ln(2*p) + (q / p) * ln(2*q)
    kl = math.log(2.0 * p) + (q / p) * math.log(2.0 * q)
    drift = alpha - (N / (N - 1.0))
    return alpha, drift, kl

def simulate_generalized_map(n0, M, sign=1, max_steps=2000):
    """
    一般化写像 Mn + sign の軌道を追跡し、到達最大ビット長・quality・収束/発散状態を返す。
    """
    curr = n0
    n_max = n0
    visited = {n0: 0}
    
    for step in range(1, max_steps + 1):
        if curr % 2 == 0:
            curr //= 2
        else:
            curr = M * curr + sign
            if curr > n_max:
                n_max = curr
        if curr in visited:
            loop_len = step - visited[curr]
            q = math.log(n_max) / math.log(n0)
            return f"ループ帰着 (周期 {loop_len}, 終点 {curr})", q, n_max.bit_length()
        visited[curr] = step
        
    q = math.log(n_max) / math.log(n0)
    return f"発散継続 ({max_steps}ステップ到達)", q, n_max.bit_length()

if __name__ == "__main__":
    print("=== 1. 一般化 Mn+1 写像の第一原理情報量とKLレート比較 ===")
    print(f"{'モデル':>8} | {'平衡勾配 log2(M)':>16} | {'1step平均増減':>14} | {'KLレート I(alpha)':>17} | {'相状態'}")
    print("-" * 78)
    for M in [3, 5, 7, 9]:
        alpha, drift, kl = kl_divergence_collatz(M)
        phase = "収束相 (縮小優勢)" if drift < 0 else "発散相 (膨張優勢)"
        print(f"{f'{M}n+1':>8} | {alpha:16.7f} | {drift:+14.7f} | {kl:17.7f} | {phase}")

    print("\n=== 2. 初期値 n0 = 7 および n0 = 2^20 - 1 における実測軌道対比 ===")
    for n0 in [7, (1 << 20) - 1]:
        print(f"\n[初期値 n0 = {n0} (ビット長 m0 = {n0.bit_length()})]")
        for M in [3, 5, 7]:
            status, q, max_bits = simulate_generalized_map(n0, M, sign=1, max_steps=1000)
            print(f"  {M}n+1 -> {status:<32} | quality = {q:8.4f} | 最大ビット長 = {max_bits}")
