#!/usr/bin/env python3
"""M1, M2, B4 e M6. Produtos literais independentes de aritmética rápida."""
from itertools import combinations, islice
from math import gcd, isqrt
from random import Random
from nucleo import caminhada, linhas


def produto(valores, n):
    acumulado = 1
    for valor in valores:
        acumulado = acumulado*valor % n
    return acumulado


def injetividade(n, beta, L):
    """Testa os subprodutos pela avaliação direta do polinômio de raízes inversas."""
    d = 1+isqrt(L-2)
    q = (L-1)//d
    raizes = [pow(beta, -i, n) for i in range(1, d+1)]
    grupos = []
    for t in range(q):
        x = pow(beta, t*d, n)
        grupos.append(produto((x-r for r in raizes), n))
    cauda = [pow(beta, j, n)-1 for j in range(q*d+1, L)]
    total = gcd(produto(grupos+cauda, n), n)
    if total != n:
        return total, False
    for valor in cauda:
        f = gcd(valor, n)
        if 1 < f < n:
            return f, False
    for t, valor in enumerate(grupos):
        f = gcd(valor, n)
        if 1 < f < n:
            return f, False
        if f == n:
            for j in range(t*d+1, (t+1)*d+1):
                fator = gcd(pow(beta, j, n)-1, n)
                if 1 < fator < n:
                    return fator, True
    raise AssertionError("Ordem insuficiente para o bloco degenerado")


def folhas():
    # Domínio de fonte 88. A triagem é a condição global mais fraca ord_N(beta) >= L.
    casos = descidas = 0
    primos = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p, q in combinations(primos, 2):
        n = p*q
        for g in range(2, min(n, 61)):
            if gcd(g, n) != 1:
                continue
            beta = g*g % n
            for L in (2, 3, 4, 5, 7, 9, 12, 17):
                lista = [pow(beta, j, n) for j in range(L)]
                if len(set(lista)) < L:
                    continue
                local = all(len({x % r for x in lista}) == L for r in (p, q))
                fator, desceu = injetividade(n, beta, L)
                assert (fator == 1) == local
                assert fator in (1, p, q)
                casos += 1
                descidas += desceu
    assert (casos, descidas) == (15753, 317)
    print(f"fonte 88 | pré-teste, casos={casos}, descidas a folhas={descidas}")
    # Exemplos de fonte 51 e fonte 316. O MDC de um produto pode valer o módulo inteiro.
    assert [s*s-4*2*209 for s in (41, 49)] == [3**2, 27**2]
    assert gcd(4**3-1, 91) == 7
    assert gcd(produto((56-4**j for j in range(4)), 143), 143) == 143
    assert (gcd(56-1, 143), gcd(56-4, 143)) == (11, 13)
    print("fonte 51 e fonte 316 | dois discriminantes em 209, ordem curta em 91 e MDC 143 conferidos")


def passos():
    contagem = 0
    for m in range(2, 241):
        unidades = [(x, pow(x, -1, m)) for x in range(1, m) if gcd(x, m) == 1]
        for n in (143, 391, 1009):
            if gcd(n, m) > 1:
                continue
            for a in range(1, 8):
                for b in range(1, 8):
                    if gcd(a, b) > 1:
                        continue
                    imagem = {(b*x+a*n*inv) % m for x, inv in unidades}
                    # Maior divisor válido por enumeração direta de todos os divisores.
                    s = max(d for d in range(1, m+1) if m % d == 0
                            and len({y % d for y in imagem}) == 1)
                    assert s == gcd(m, 24, 2*(b+a*n))
                    contagem += 1
    assert contagem == 22925
    print(f"fonte 80 | teste do maior passo, casos={contagem}")


def produto_fatiado(xs, n, beta, L, d):
    k, s = divmod(L, d)
    potencias = [pow(beta, i, n) for i in range(d)]
    expoente = len(xs)*(d*d*k*(k-1)//2+d*k*s)
    valor = pow(beta, expoente, n)
    for t in range(k+int(s > 0)):
        escala = pow(beta, -d*t, n)
        tamanho = d if t < k else s
        for x in xs:
            y = x*escala % n
            valor = valor*produto((y-p for p in potencias[:tamanho]), n) % n
    return valor


def verificar_produto(xs, n, beta, L, d):
    potencias = [pow(beta, j, n) for j in range(L)]
    direto = produto((x-p for x in xs for p in potencias), n)
    transposto = (-1)**(L*len(xs)) * produto(
        (produto((p-x for x in xs), n) for p in potencias), n)
    assert direto == transposto % n == produto_fatiado(xs, n, beta, L, d)
    return direto


def lotes():
    # Controles de sobra, orientação e sinal com a semente e o domínio de fonte 70.
    rng = Random(3278)
    for _ in range(180):
        n = rng.choice([91, 143, 221, 10403])
        g = rng.choice([2, 3, 5])
        if gcd(n, g) != 1:
            continue
        J = rng.randrange(1, 13)
        L = rng.randrange(1, 42)
        d = rng.randrange(1, L+1)
        verificar_produto([rng.randrange(n) for _ in range(J)], n, g*g % n, L, d)
    print("fonte 70 | controles com sobra e sinal conferidos")
    tabelas = list(linhas("produto.csv"))
    assert [r["L"] for r in tabelas] == [256, 1024, 4096, 16384]
    for r in tabelas:
        n, L, d, J = (r[chave] for chave in ("N", "L", "d", "J"))
        # Primeiro leque de J pares com a-b constante e de módulo um.
        grupo = []
        for i, (_, _, a, b, _, s) in enumerate(islice(caminhada(n, L), 500)):
            if abs(a-b) != 1:
                grupo = []
                continue
            if grupo and a-b != grupo[-1][0]-grupo[-1][1]:
                grupo = []
            grupo.append((a, b, s))
            if len(grupo) == J:
                break
        assert len(grupo) == J and i-J+1 == r["primeiro_indice"]
        xs = [pow(2, b*n+a-s, n) for a, b, s in grupo]
        valor = verificar_produto(xs, n, 4, L, d)
        assert (valor, gcd(n, valor)) == (r["produto"], r["gcd"])
        print(f"fonte 56 | N={n}, L={L}, J={J}, d={d}, primeiro índice={i-J+1}")
        print("a/b, S0 e x (na ordem da caminhada superior crescente)")
        for (a, b, s), x in zip(grupo, xs):
            print(f"{a}/{b} {s} {x}")
        print(f"direto = transposto = fatiado = CSV = {valor}, MDC={gcd(n, valor)}")
        if L == 16384:
            prosa = 17226431590302767018  # fonte 199, §2, e fonte 76, p. 3
            assert valor != prosa
            print(f"Divergência preservada | fonte 199 imprime {prosa}. Não reproduzido.")


if __name__ == "__main__":
    folhas()
    passos()
    lotes()
