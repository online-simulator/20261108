import sympy

# 1. log2(3) の連分数展開から最良近似分数 (x, y) を生成
cf = [1, 1, 1, 2, 2, 3, 1, 5, 2, 23]
convergents = []
p_prev2, p_prev1 = 0, 1
q_prev2, q_prev1 = 1, 0

for a in cf:
    p = a * p_prev1 + p_prev2
    q = a * q_prev1 + q_prev2
    convergents.append((q, p)) # (x, y)
    p_prev2, p_prev1 = p_prev1, p
    q_prev2, q_prev1 = q_prev1, q

# 2. 各近似における S_x と |2^y - 3^x| の検証
for x, y in convergents[:7]:
    Sx = sum((3**(x - 1 - j)) * (2**((j * y) // x)) for j in range(x))
    diff = abs(2**y - 3**x)
    factors = sympy.factorint(Sx)
    vp_ge_2 = {p: v for p, v in factors.items() if v >= 2}
    g = sympy.gcd(Sx, diff)
    print(f"(x, y)=({x}, {y}), L={x+y}: v_p>=2 -> {vp_ge_2}, gcd -> {g}")

# 3. 311 が不規則素数（B_{292} の分子の約数）であることの確認
for m in range(1, 155):
    b = sympy.bernoulli(2 * m)
    if b.p % 311 == 0:
        print(f"311 divides numerator of B_{2*m}")
