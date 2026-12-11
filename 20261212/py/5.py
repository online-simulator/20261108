import math

def trace_collatz_quality(n, sign=1, max_steps=500000):
    """
    n から出発する 3n + sign 軌道の到達最大値 n_max と
    quality = ln(n_max) / ln(n) を多倍長整数で厳密計算する。
    """
    curr = n
    n_max = n
    # 3n+1 と 3n-1 の既知の基底サイクル
    stop_set = {1} if sign == 1 else {1, 5, 17}
    
    for _ in range(max_steps):
        if curr in stop_set:
            break
        if curr % 2 == 0:
            curr //= 2
        else:
            curr = 3 * curr + sign
            if curr > n_max:
                n_max = curr
                
    # 多倍長整数の自然対数を bit_length() を用いてオーバーフローなく高精度計算
    def big_log(val):
        bl = val.bit_length()
        if bl <= 500:
            return math.log(val)
        # 上位53ビットを取り出して仮数部として計算
        shift = bl - 53
        mantissa = val >> shift
        return math.log(mantissa) + shift * math.log(2)

    return big_log(n_max) / big_log(n)

if __name__ == "__main__":
    log2_3 = math.log2(3)
    q_shannon = 1.0 + 1.0 / log2_3
    
    print(f"漸近平衡点 log2(3) = {log2_3:.7f}")
    print(f"シャノン限界 q_Shannon(1) = {q_shannon:.7f}\n")
    print(f"{'m0':>5} | {'3n+1 (2^m0-1)':>15} | {'3n-1 (2^m0+1)':>15} | {'理論包絡線 (L=1.6)':>18} | {'Delta_q (3n+1)':>15}")
    print("-" * 80)
    
    m0_list = [10, 15, 20, 22, 30, 50, 56, 100, 200, 500, 1000]
    for m0 in m0_list:
        q_plus = trace_collatz_quality((1 << m0) - 1, sign=1)
        q_minus = trace_collatz_quality((1 << m0) + 1, sign=-1)
        q_env = log2_3 + 1.6 / (m0 * log2_3)
        print(f"{m0:5d} | {q_plus:15.7f} | {q_minus:15.7f} | {q_env:18.7f} | {q_plus - log2_3:+15.7f}")
