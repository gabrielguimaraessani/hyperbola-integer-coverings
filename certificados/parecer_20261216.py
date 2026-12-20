#!/usr/bin/env python3
"""Parecer de 16/12/2026. Extremos por varredura direta e contagem inclusiva."""
from fractions import Fraction
from math import gcd, isqrt

if not __debug__:
    raise RuntimeError("Use Python 3 sem -O nem -OO.")


def teto(n, h):
    t = 1
    while (t**4)*h*h < 32*n:
        t += 1
    return t+2


def faixa(n, L, A, B, a, b):
    h = 2*(L-1)
    assert n % 2 and isqrt(n)**2 != n and 2 <= h and 16*h*h <= n
    assert 1 <= A <= B and a > 0 and 1 <= b <= teto(n, h) and gcd(a, b) == 1
    valores = [b*x+Fraction(a*n, x) for x in range(A, B+1)]
    m, M = min(valores), max(valores)
    # S0 por comparação de quadrados. S e camadas por enumeração direta.
    s0 = 1+(a+b+1) % 2
    while s0*s0 < 4*a*b*n:
        s0 += 2
    s = s0
    while s < m:
        s += 2
    assert s-2 < m <= s and (s0-2)**2 < 4*a*b*n <= s0*s0
    camadas = [j for j in range(1, int(M)+1) if m <= j <= M and (j-a-b) % 2 == 0]
    K = len(camadas)
    assert K == max(0, 1+(M-s)//2)
    assert (K <= L) == (M < s+2*L)
    assert (M <= s0+h) == all(y <= s0+h for y in valores)
    return m, M, s0, s, camadas


def fracao_continua(p, q):
    termos, pares = [], []
    antes, atual = (0, 1), (1, 0)
    while q:
        k, r = divmod(p, q)
        p, q = q, r
        termos.append(k)
        antes, atual = atual, (k*atual[0]+antes[0], k*atual[1]+antes[1])
        pares.append(atual)
    return termos, pares


def percentual(fim, inicio):
    x = Fraction(100*(fim-inicio), inicio)
    y = int(100*abs(x)+Fraction(1, 2))
    return f"{x}% = {'+' if x >= 0 else '-'}{y//100},{y%100:02d}%"


def contar_grades():
    """Controles do §5 do parecer só por cardinalidade, sem construir as faixas."""
    n, h = 52940715996878791, 64
    tamanho = isqrt(n)-isqrt((n-1)//2)
    w = 0
    while 81*(w+1)**6 <= n*h**4:
        w += 1
    total = (tamanho+w)//(w+1)
    assert (tamanho, teto(n, h), w, total) == (67391361, 4512, 4713, 14297)
    print(f"Setor inferior de 56 bits inteiros={tamanho} T0={teto(n, h)} largura={w} faixas={total}")
    grades = truncadas = unitarias = 0
    for n in range(65, 516, 2):
        if isqrt(n)**2 == n:
            continue
        lados = (isqrt(n)-isqrt((n-1)//2), isqrt(2*n)-isqrt(n-1))
        for h in range(2, isqrt(n)//4+1, 2):
            w = 0
            while 81*(w+1)**6 <= n*h**4:
                w += 1
            assert w >= 1
            for tamanho in lados:
                resto = tamanho % (w+1)
                grades += 2  # Os dois sentidos têm o mesmo tamanho residual.
                truncadas += 2*(resto != 0)
                unitarias += 2*(resto == 1)
    assert (grades, truncadas, unitarias) == (1384, 870, 526)
    print(f"Grades de borda={grades} finais truncados={truncadas} faixas unitárias={unitarias}")


def conferir():
    n, L, h = 617, 2, 2
    A, B, T = isqrt(n-1)+1, isqrt(2*n), teto(n, h)
    assert (A, B, T) == (25, 35, 11) and 8**4*h*h < 32*n <= 9**4*h*h
    print(f"N={n} L={L} h={h} I+=[{A},{B}] T0={T} W=1")
    m, M, s0, s, cam = faixa(n, L, A, B, 1, 1)
    assert (m, M, s0, s, cam) == (Fraction(1242, 25), Fraction(1842, 35), 50, 50, [50, 52])
    assert s0+h == s+h < M < s+2*L
    print(f"1/1 m={m} M_H={M} S0=S={s} camadas={cam} fixa e móvel fechada reprovam, móvel aprova.")
    for N, x, z, S, limite, K in [(435, 21, 29, 42, 44, 2), (1431, 38, 53, 76, 80, 3)]:
        _, M1, s01, s1, c = faixa(N, L, x, z, 1, 1)
        assert s01 == s1 == S and M1 == limite and len(c) == K and c[-1] == M1
        assert (M1 <= S+h) == (K <= L) == (N == 435)
        print(f"Fronteira N={N} S0=S={S} M_H={limite} K={K} ambas aprovam={K <= L}")
    termos, pares = fracao_continua(A*A, n)
    assert termos == [1, 77, 8] and pares == [(1, 1), (78, 77), (625, 617)]
    assert [(a, b) for a, b in pares if a > 0 and b <= T] == [(1, 1)]
    print(f"625/617 termos={termos} convergentes={pares} sob o teto=[(1, 1)]")
    passos, x = [], A
    while x <= B:
        candidatos = []
        for a, b in fracao_continua(x*x, n)[1]:
            if a <= 0 or b > T:
                continue
            for z in range(x, B+1):
                _, alto, base, _, _ = faixa(n, L, x, z, a, b)
                if alto > base+h:
                    break
                candidatos.append((z, -b, a))
        z, negb, a = max(candidatos)
        passos.append((x, z, a, -negb))
        x = z+1
    assert passos == [(25, 33, 1, 1), (34, 35, 2, 1)]
    print(f"Seletor fixo (início,fim,a,b)={passos}")
    _, M, s0, _, _ = faixa(n, L, A, B, 3, 2)
    assert M == Fraction(3101, 25) == 2*A+Fraction(3*n, A) and M <= s0+h == 125
    assert 121**2 < 4*3*2*n <= 123**2 and s0 == 123
    print(f"3/2 M_H={M} S0={s0} limite={s0+h} mínimo livre=1 seletor={len(passos)}")
    contar_grades()
    # Contagens da tabela, auditadas separadamente por verificar.py.
    for W, fixa, fechada, movel in [(1, 3735, 3679, 3603), (35, 7821, 8801, 8608)]:
        print(f"W={W} variação relativa à fixa {percentual(movel, fixa)} "
              f"diferenças em blocos (origem, fronteira)=({fechada-fixa:+d},{movel-fechada:+d})")


if __name__ == "__main__":
    conferir()
