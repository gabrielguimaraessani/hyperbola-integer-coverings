#!/usr/bin/env python3
"""H1 e M9. Vizinhos de Bézout e recorte por altura com os parâmetros de fonte 199 e fonte 200."""
from math import gcd, isqrt
from nucleo import (REF, admissivel, caminhada, cobrem, dominio, janela,
                    limites, teto, teto_div)

N, L = REF["N"], REF["L"]
H = 2*(L-1)
T = teto(N, L)


def vizinho(u, v, W, sinal):
    # Uma solução de v*c-u*d=sinal. O caso v=1 não requer inverso.
    if v == 1:
        d = int(sinal == -1)
    else:
        d = (-sinal*pow(u, -1, v)) % v
    c = (u*d+sinal)//v
    assert 0 <= d <= v and c >= 0 and v*c-u*d == sinal
    # Um período inteiro realiza as classes do CRT. Testar também os zeros.
    opcoes = []
    for t in range(1, W+1):
        a, b = c+t*u, d+t*v
        assert v*a-u*b == sinal and gcd(a, b) == 1
        if admissivel(N, a, b, W):
            opcoes.append((a, b))
    assert opcoes
    a, b = opcoes[0]
    assert a > 0 and 1 <= b <= (W+1)*v
    assert all(pow(N*a*b, (p-1)//2, p) == p-1 for p in (5, 7) if W % p == 0)
    return a, b


def cortar_ramo(a, b, inicio, fim, direcao):
    """Do menor valor para o maior. Limite H(y) <= H(z)+H com denominador z."""
    z = inicio
    pecas = 0
    while direcao*(fim-z) >= 0:
        U = b*z*z+a*N+H*z
        r = isqrt(U*U-4*a*b*N*z*z)
        if direcao == 1:
            y = min(fim, (U+r)//(2*b*z))
        else:
            y = max(fim, teto_div(U-r, 2*b*z))
        assert direcao*(y-z) >= 0
        assert (b*y*y+a*N)*z <= U*y
        assert janela(N, min(z, y), max(z, y), a, b)[1] <= L
        z = y+direcao
        pecas += 1
    assert z == fim+direcao
    return pecas


def testar_bandas(A, B, a, b):
    k = isqrt(a*N//b)
    partes = 0
    if A <= k:
        partes += cortar_ramo(a, b, min(k, B), A, -1)
    if k < B:
        partes += cortar_ramo(a, b, max(k+1, A), B, 1)
    assert partes >= 1


def cobrir(W, superior):
    # Versão finita da escolha de h'. Tome o primeiro múltiplo de h para o
    # qual o pior teto da troca cabe em T. Não é uma busca de custo mínimo.
    Lbase = L
    while (W+1)*teto(N, Lbase) > T:
        Lbase += L-1
        if (8*(Lbase-1))**2 > N:
            return pequeno(W, superior)
    inicio, fim = dominio(N, superior)
    cursor = inicio
    usadas = set()
    for A, B, u, v, _, s0 in caminhada(N, Lbase, superior=superior):
        assert A == cursor and (u, v) not in usadas
        usadas.add((u, v))
        lo, hi, origem = limites(N, Lbase, u, v)
        assert lo <= A <= B <= hi and s0 == origem
        for sinal in (-1, 1):
            a, b = vizinho(u, v, W, sinal)
            assert b <= T
            for z in (A, B):
                assert v*(b*z*z+a*N) == b*(v*z*z+u*N)+sinal*N
            # Ambas as escolhas foram examinadas. Uma só é usada na cobertura.
            if sinal == 1:
                testar_bandas(A, B, a, b)
        cursor = B+1
    assert cursor == fim+1
    print(f"M9 | W={W}, lado={'superior' if superior else 'inferior'}, "
          "ambos os sinais, pares de base distintos, teto e faixas conferidos")


def pequeno(W, superior):
    a = next(i for i in range(1, W+1) if admissivel(N, i, 1, W))
    testar_bandas(*dominio(N, superior), a, 1)
    print(f"M9 | W={W}, cobertura por denominador 1 conferida")


def ancora():
    # fonte 200 §5. O arredondamento minimiza |5z²-4N|.
    k = isqrt(4*N//5)
    z = min((k, k+1), key=lambda j: abs(5*j*j-4*N))
    assert z == 205797407
    assert [(a, b) for a, b, _, _ in cobrem(N, L, z, T)] == [(4, 5)]
    for W, u, v in ((5, 38987, 48734), (35, 39103, 48879)):
        primeiro = next((a, b) for a, b, _, _ in cobrem(N, L, z, v)
                        if admissivel(N, a, b, W))
        assert primeiro == (u, v)
        print(f"fonte 200 | z={z}, única no teto {T} é 4/5, primeiro par W={W} é {u}/{v}")


if __name__ == "__main__":
    ancora()
    for filtro in (5, 35):
        for lado in (False, True):
            cobrir(filtro, lado)
