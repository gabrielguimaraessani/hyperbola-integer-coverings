#!/usr/bin/env python3
"""M5, M7 e M8. Testes de extensão com nova tangente, em aritmética inteira."""
from fractions import Fraction
from math import ceil, floor, gcd, isqrt
from random import Random

from nucleo import (PARAM, REF, admissivel, convergentes, dominio, janela, limites,
                    linhas, raiz, teto)

N, L, T = REF["N"], REF["L"], REF["T"]
BASE, TOPO = dominio(N)


def pares(n, A, B, folhas, cap, W):
    """Enumera as soluções em largura positiva. Para um ponto basta um exemplo."""
    assert 1 <= A <= B and cap >= 1 and folhas >= 2
    if gcd(n, W) > 1:
        return
    w = B-A
    if not w:
        a = next(a for a in range(1, W+1) if admissivel(n, a, 1, W))
        yield a, 1
        return
    h0 = 2*(folhas+1)
    if w >= 2:
        cap = min(cap, (h0*((A+B)//2)-1) // (w*w//4))
    # Para w=1 o teto não é reduzido pelo ponto médio.
    # Ambos os extremos de (bw-H0)AB < aNw < (bw+H0)AB são abertos.
    escala = n*w
    passo = w*A*B
    margem = h0*A*B
    for b in range(1, cap+1):
        centro = b*passo
        ini = (centro-margem)//escala + 1
        fim = (centro+margem-1)//escala
        if ini > fim or fim < 1:
            continue
        for a in range(max(1, ini), fim+1):
            if gcd(a, b) == 1 and admissivel(n, a, b, W):
                if janela(n, A, B, a, b)[1] <= folhas:
                    yield a, b


def lento(n, A, B, a, b):
    """Referência por enumeração de cada inteiro e frações reduzidas."""
    alturas = [b*z + Fraction(a*n, z) for z in range(A, B+1)]
    s = ceil(min(alturas))
    if (s-a-b) % 2:
        s += 1
    return s, len(range(s, floor(max(alturas))+1, 2))


def controles():
    # Especificação dos sorteios de fonte 72. Números compostos não são necessários
    # para o teste geométrico. O sinal de cada primo é testado sem usar a tabela.
    rng = Random(592)
    for _ in range(320):
        n = rng.randrange(1001, 100000, 2)
        a, b = rng.randrange(1, 100), rng.randrange(1, 100)
        A = rng.randrange(10, 400)
        B = A + rng.randrange(30)
        assert janela(n, A, B, a, b) == lento(n, A, B, a, b)
    ntestes = 0
    for _ in range(160):
        n = rng.randrange(5001, 30000, 2)
        z = isqrt(n)
        cap = rng.randrange(3, 25)
        B = rng.randrange(max(12, z//2), z+1)
        A = B-rng.randrange(2, 10)
        folhas, W = rng.randrange(2, 12), rng.choice([1, 35])
        # Se n não for unidade módulo W, nenhum par pode satisfazer o filtro.
        if gcd(n, W) > 1:
            assert all(pow(n*a*b, (p-1)//2, p) != p-1
                       for p in (5, 7) if n % p == 0
                       for a in range(1, cap+1) for b in range(1, cap+1))
            assert not list(pares(n, A, B, folhas, cap, W))
        else:
            confronto(n, A, B, folhas, cap, W)
        ntestes += 1
    # Casos adicionais, incluindo denominador 1, mínimo em extremo e paridade vazia.
    for n, L0, _, _ in PARAM["inversoes"]["casos"]:
        for W in (1, 35):
            for cap in (1, 2, 5):
                B = isqrt(n)
                for w in (0, 1, 2):
                    confronto(n, B-w, B, L0, cap, W)
    print(f"fonte 72 | extremos por frações=320, oráculo={ntestes}, "
          "bordas adicionais w=0,1,2 e tetos 1,2,5 conferidos")


def confronto(n, A, B, folhas, cap, W):
    if A == B:
        obtidos = list(pares(n, A, B, folhas, cap, W))
        assert len(obtidos) == 1
        a, b = obtidos[0]
        assert b == 1 and lento(n, A, B, a, b)[1] <= 1
        assert all(pow(n*a, (p-1)//2, p) == p-1 for p in (5, 7) if W % p == 0)
        return
    # Cota comum arredondada para fora. Não usa a restrição do ponto médio.
    limite_a = ((cap*(B-A)+2*(folhas+1))*A*B)//(n*(B-A)) + 1
    referencia = set()
    for b in range(1, cap+1):
        for a in range(1, limite_a+1):
            if gcd(a, b) > 1:
                continue
            if not all(pow(n*a*b, (p-1)//2, p) == p-1 for p in (5, 7) if W % p == 0):
                continue
            if lento(n, A, B, a, b)[1] <= folhas:
                referencia.add((a, b))
    assert set(pares(n, A, B, folhas, cap, W)) == referencia, (n, A, B, cap, W)


def certificado(r):
    A, B, a, b = (r[k] for k in ("lo", "hi", "a", "b"))
    assert BASE <= A <= B <= TOPO
    assert a >= 1 and 1 <= b <= T and gcd(a, b) == 1
    s, k = janela(N, A, B, a, b)
    assert (s, k) == (r["S"], r["K"]) and 0 <= k <= L
    return s, k


def mdc_consulta(a, b, s, k):
    x = pow(2, b*N+a-s, N)
    produto, folha = 1, 1
    for _ in range(k):
        produto = produto*(x-folha) % N
        folha = 4*folha % N
    return x, gcd(produto, N)


def auditar_coberturas():
    p, q = REF["p"], REF["q"]
    assert p*q == N
    assert all(d > 1 and all(d % j for j in range(2, isqrt(d)+1)) for d in (p, q))
    assert (BASE, TOPO, T) == (REF["lo"], REF["hi"], teto(N, L))
    assert TOPO-BASE+1 == 67391361
    assert all(gcd(pow(4, i, N)-1, N) == 1 for i in range(1, L))
    registros = list(linhas("movel.csv"))
    assert len(registros) == 12211
    for W, total in [(1, 3603), (35, 8608)]:
        cursor, testadas, faixas = TOPO, 0, 0
        fatores = set()
        for r in registros:
            if r["W"] != W:
                continue
            A, B, a, b = (r[k] for k in ("lo", "hi", "a", "b"))
            assert B == cursor and admissivel(N, a, b, W)
            s, k = certificado(r)
            assert k > 0
            if A > BASE:
                extensao = next(pares(N, A-1, B, L, T, W), None)
                assert extensao is None, (W, A, B, extensao)
                testadas += 1
            x, d = mdc_consulta(a, b, s, k)
            if 1 < d < N:
                fatores.update((d, N//d))
            if A <= p <= B:
                i, resto = divmod(b*p+a*q-s, 2)
                assert resto == 0 and 0 <= i < k and x % q == pow(4, i, q)
            cursor, faixas = A-1, faixas+1
        assert cursor == BASE-1 and testadas == total-1 and faixas == total
        assert fatores == {p, q}
        print(f"fonte 57 e fonte 79 | W={W}, mínimo={faixas}, extensões inviáveis={testadas}, "
              f"uma borda final, fatores por MDC={sorted(fatores)}")


def pacotes():
    blocos = [r for r in linhas("vertice.csv") if r["teto"] == T]
    assert len(blocos) == 8360
    for W, total in ((1, 4566), (35, 8210)):
        pos, cursor, vistos, excecoes = 0, TOPO, 0, 0
        for r in linhas("pacotes.csv"):
            if r["W"] != W:
                continue
            i, j = r["inicio"], r["fim"]
            assert (r["N"], r["L"], r["hi"], i) == (N, L, cursor, pos)
            assert i <= j < len(blocos) and r["J"] == j-i+1
            assert blocos[i]["z"] == cursor
            assert r["lo"] == max(BASE, blocos[j]["esquerda"])
            s, k = certificado(r)
            assert k > 0
            a, b = r["a"], r["b"]
            assert r["ex"] == (not admissivel(N, a, b, 35))
            if W == 35:
                sujos = sum(blocos[t]["excecao"] for t in range(i, j+1))
                assert sujos == r["ex"]
                if sujos:
                    assert i == j and (a, b) == (blocos[i]["u"], blocos[i]["v"])
            if W == 1 and i == 1:
                assert (j, a, b, r["lo"], r["hi"]) == (10, 1, 1, 229916840, 229965319)
                assert all(t["u"] == t["v"]-1 for t in blocos[i:j+1])
                assert limites(N, L, a, b)[2] == 460176994
                assert (s, s+2*(k-1), k) == (460177060, 460177120, 31)
                x, d = mdc_consulta(a, b, s, k)
                assert (x, d) == (52641482261707153, 1)
                print(f"fonte 63 | dez blocos, S={s}, K={k}, x={x}, MDC={d}")
            pos, cursor = j+1, r["lo"]-1
            vistos += 1
            excecoes += r["ex"]
        assert cursor == BASE-1 and pos == len(blocos) and vistos == total
        assert W == 1 or excecoes == 46
        print(f"fonte 67 | bordas preservadas, W={W}, consultas viáveis={vistos}")


def grade():
    # fonte 62. Extrair a largura por raiz sexta e Q por raiz quarta evita ponto flutuante.
    for r in linhas("grade.csv"):
        n, L0 = r["N"], r["L"]
        h = 2*(L0-1)
        largura = raiz(n*h**4//81, 6)
        assert r["amplitude"] == largura
        inicio, fim = dominio(n, r["lado"] == "superior")
        pico, faixas = 0, 0
        for A in range(inicio, fim+1, largura+1):
            B = min(fim, A+largura)
            if A == B:
                a, b = 1, 1
            else:
                Q = 1 + isqrt(isqrt((n-1)//(B-A)**2))
                a, b, _ = list(convergentes(A*B, n, Q))[-1]
                assert b <= Q and Q*abs(b*A*B-a*n) <= n
            _, k = janela(n, A, B, a, b)
            assert k <= L0
            pico = max(pico, k)
            faixas += 1
        assert (faixas, pico) == (r["blocos"], r["Kmax"])
        print(f"fonte 62 | N={n}, lado={r['lado']}, L={L0}, w={largura}, "
              f"faixas={faixas}, K máximo={pico}")


if __name__ == "__main__":
    controles()
    auditar_coberturas()
    pacotes()
    grade()
