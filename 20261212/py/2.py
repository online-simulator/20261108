import time
import sympy

def ultra_fast_resonance_scan(x, y, max_prime=10_000_000):
    """
    1000万以下の全素数（約66万個）に対して、まずコンマ項 |2^y - 3^x| ≡ 0 (mod p) を
    0.1秒でスクリーニングし、ヒットした素数だけ S_x mod p^2 を計算する。
    """
    t0 = time.time()
    primes = list(sympy.primerange(5, max_prime + 1))
    special_primes = [27869189]
    for sp in special_primes:
        if sp > max_prime and sympy.isprime(sp):
            primes.append(sp)

    # ステップ1: |2^y - 3^x| を割り切る素数（共鳴候補）だけを高速抽出
    resonant_candidates = [p for p in primes if pow(2, y, p) == pow(3, x, p)]
    t1 = time.time()
    print(f"1次スクリーニング完了 ({t1 - t0:.2f} 秒): {len(primes)} 素数中、|2^y - 3^x| の約数は {resonant_candidates}")

    # ステップ2: ヒットした極少数の候補に対してのみ S_x mod p^2 を計算
    for p in resonant_candidates:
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
                
        print(f"  -> 素数 p={p}: v_p>=1? {S_mod_p2 % p == 0}, v_p>=2? {S_mod_p2 == 0}")

if __name__ == "__main__":
    ultra_fast_resonance_scan(10781274, 17087915, max_prime=10_000_000)
