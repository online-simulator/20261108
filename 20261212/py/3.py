import time
import sympy

def benchmark_ultra_high_approx(max_prime=10_000_000):
    # 資料2の log2_3_xy_via_equal_temperament 最終項 (第17近似)
    x = 53715833
    y = 85137581
    L = x + y
    
    t0 = time.time()
    primes = list(sympy.primerange(5, max_prime + 1))
    if sympy.isprime(L) and L > max_prime:
        primes.append(L)
        
    # 1次スクリーニング: |2^y - 3^x| ≡ 0 (mod p)
    resonant_candidates = [p for p in primes if pow(2, y, p) == pow(3, x, p)]
    t1 = time.time()
    print(f"=== 超高次近似 (x, y) = ({x}, {y}), L = {L} ===")
    print(f"1次スクリーニング完了 ({t1 - t0:.2f} 秒): {len(primes)} 素数中、|2^y - 3^x| の約数は {resonant_candidates}")
    
    # 2次検証: ヒットした約数のみ S_x mod p^2 を計算
    for p in resonant_candidates:
        t_p = time.time()
        p2 = p * p
        S_mod_p2 = 0
        prev_a = ((x - 1) * y) // x
        pow2_curr = pow(2, prev_a, p2)
        inv2_p2 = pow(2, -1, p2)
        inv4_p2 = (inv2_p2 * inv2_p2) % p2
        num = (x - 1) * y
        
        for j in range(x - 1, -1, -1):
            S_mod_p2 = (S_mod_p2 * 3 + pow2_curr) % p2
            if j > 0:
                num -= y
                curr_a = num // x
                diff_a = prev_a - curr_a
                pow2_curr = (pow2_curr * (inv2_p2 if diff_a == 1 else inv4_p2)) % p2
                prev_a = curr_a
                
        print(f"  -> 素数 p={p} ({time.time() - t_p:.2f}秒): v_p>=1? {S_mod_p2 % p == 0}, v_p>=2? {S_mod_p2 == 0}")

if __name__ == "__main__":
    benchmark_ultra_high_approx(max_prime=10_000_000)
