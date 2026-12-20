#!/usr/bin/env python3
"""Controles de borda de M5, M8, B2, B3, M9 e H1. Só inteiros e frações exatas."""
import argparse
import json
from collections import Counter
from fractions import Fraction
from math import ceil, floor, gcd, isqrt

from extensoes import maior_que
from nucleo import (DADOS, REF, admissivel, caminhada, cobrem, convergentes, dominio,
                    janela, limites, raiz, teto)

totais = Counter()


def altura(n, a, b, z):
    return b*z + Fraction(a*n, z)


def conferir_janela(n, A, B, a, b, L):
    valores = [altura(n, a, b, z) for z in range(A, B+1)]
    m, topo = min(valores), max(valores)
    s = ceil(m)
    s += (a+b-s) % 2
    k = len(range(s, floor(topo)+1, 2))
    assert janela(n, A, B, a, b) == (s, k)
    assert m <= s < m+2 and (k <= L) == (topo < s+2*L)
    if k <= L:
        assert topo-m < 2*(L+1)
        w = B-A
        meio = (A+B)//2
        assert b*(meio-A)*(B-meio) <= 2*(L+1)*meio-1
        assert w*abs(b*A*B-a*n) <= 2*(L+1)*A*B-1
    if topo-m <= 2*(L-1):
        assert k <= L
    totais["janelas"] += 1
    totais["origem_igual_minimo"] += int(m == s)
    totais["primeira_excedente_igual_maximo"] += int(topo == s+2*L)
    totais["sem_camadas"] += int(k == 0)
    return topo-m


def pontos_e_larguras():
    for n in (65, 75, 77, 85, 91, 99, 143, 147, 221, 323):
        for superior in (False, True):
            lo, hi = dominio(n, superior)
            for z in range(lo, hi+1):
                for w in range(min(hi-z, 2)+1):
                    for a in range(1, 10):
                        for b in range(1, 6):
                            if gcd(a, b) == 1:
                                conferir_janela(n, z, z+w, a, b, 2)
                if gcd(n, 35) == 1:
                    # Um ponto isolado é gratuito nessa convenção se não for divisor.
                    a = next(j for j in range(1, 35*z+1)
                             if gcd(j, z) == 1 and admissivel(n, j, 1, 35))
                    assert janela(n, z, z, a, 1)[1] == int(n % z == 0)
                    totais["unitarios_filtrados"] += 1
    # Teste independente das igualdades do topo no N usado por extensoes.py.
    n = REF["N"]
    for a, b in ((1, 1), (3, 5), (11, 7)):
        for z in (REF["p"], REF["q"], REF["lo"], REF["hi"]):
            for w in (0, 1, 2, 7):
                m = min(altura(n, a, b, x) for x in range(z, z+w+1))
                for s in (floor(m)-1, floor(m), ceil(m)):
                    assert maior_que(z, z+w, a, b, s) == (m > s)
                    totais["quadratica_topo"] += 1


def grade(n, L, superior, crescente):
    h = 2*(L-1)
    lo, hi = dominio(n, superior)
    largura = raiz(n*h**4//81, 6)
    assert 81*largura**6 <= n*h**4 < 81*(largura+1)**6
    cursor = lo if crescente else hi
    vistos = []
    while lo <= cursor <= hi:
        if crescente:
            A, B = cursor, min(hi, cursor+largura)
            cursor = B+1
        else:
            A, B = max(lo, cursor-largura), cursor
            cursor = A-1
        w = B-A
        vistos.extend(range(A, B+1))
        if w < largura:
            assert not lo <= cursor <= hi
            totais["ultima_truncada"] += 1
        if w == 0:
            totais["grade_unitaria"] += 1
            a, b = 1, 1
        else:
            Q = 1 + isqrt(isqrt((n-1)//(w*w)))
            assert Q >= 2 and (Q-1)**4*w*w < n <= Q**4*w*w
            a, b, nivel = list(convergentes(A*B, n, Q))[-1]
            erro = b*A*B-a*n
            assert 1 <= b <= Q and a >= 1 and abs(erro)*Q <= n
            totais["secante_"+("positiva" if erro > 0 else "negativa" if erro < 0 else "nula")] += 1
            totais["grade_largura_um"] += int(w == 1)
        osc = conferir_janela(n, A, B, a, b, L)
        assert osc**4*n <= 81*w**6 and osc <= h
        totais["faixas_grade"] += 1
    assert sorted(vistos) == list(range(lo, hi+1))
    totais["grades"] += 1


def malhas():
    for n in range(65, 516, 2):
        if isqrt(n)**2 == n:
            continue
        for superior in (False, True):
            lo, hi = dominio(n, superior)
            for z in range(lo, hi):
                k = 2*z+1
                assert (4*n <= k*k <= 8*n) if superior else (2*n <= k*k <= 4*n)
                totais["espacamentos"] += 1
            for L in range(2, isqrt(n)//8+2):
                for crescente in (False, True):
                    grade(n, L, superior, crescente)


def convergentes_e_inversao():
    assert list(convergentes(1, 2, 2)) == [(1, 2, 2)]
    assert list(convergentes(1, 1, 2)) == [(1, 1, 1)]
    assert list(convergentes(2, 1, 2)) == [(2, 1, 1)]
    assert list(convergentes(5, 3, 1)) == [(1, 1, 1), (2, 1, 2)]
    assert list(convergentes(3, 4, 2)) == [(1, 1, 2)]
    for den in range(1, 40):
        for num in range((den+1)//2, 2*den+1):
            expansao = list(convergentes(num, den, den))
            assert expansao[-1][0]*den == expansao[-1][1]*num
            for i, (u, v, nivel) in enumerate(expansao[:-1]):
                u1, v1, _ = expansao[i+1]
                assert abs(u*v1-v*u1) == 1
                assert abs(v*num-u*den)*v1 <= den
                assert (u*den > v*num) == (nivel % 2 == 0)
                totais["erro_igual_limite"] += int(abs(v*num-u*den)*v1 == den)
            for Q in (2, 3, 5, 9):
                a, b, _ = list(convergentes(num, den, Q))[-1]
                assert abs(b*num-a*den)*Q <= den
                totais["cortes_convergentes"] += 1
    # Um terminal atingível com N não livre de quadrados.
    assert list(convergentes(10**2, 75, teto(75, 2)))[-1][:2] == (4, 3)
    for n in (75, 77, 99, 143, 713, 28321):
        for z in range(dominio(n)[0], dominio(n, True)[1]+1):
            for u, v in ((1, 1), (1, 2), (2, 3), (2, 1), (4, 3)):
                y = Fraction(n, z)
                assert altura(n, u, v, z) == altura(n, v, u, y)
                lo, hi, s = limites(n, 2, u, v)
                assert (lo <= z <= hi) == (altura(n, v, u, y) <= s+2)
                totais["inversoes"] += 1
                totais["inversoes_na_borda"] += int(altura(n, v, u, y) == s+2)
    # Em ambos os lados de 1/1, força a falha da âncora rasa de B2.
    n, L = REF["N"], REF["L"]
    h = 2*(L-1)
    Vbaixo = raiz(isqrt(n)//h, 3)
    for sinal in (-1, 1):
        z = isqrt(n)+sinal*(isqrt(n)//(6*(Vbaixo+1)))
        lista = list(convergentes(z*z, n, teto(n, L)))
        i = max(i for i, (_, v, _) in enumerate(lista) if v**6*h*h <= 64*n)
        u, v, _ = lista[i]
        assert (u, v) == (1, 1)
        a, b, _ = lista[i+1]
        assert b**6*h*h > 64*n and b <= teto(n, L)
        esquerda, direita, _ = limites(n, L, u, v)
        assert not esquerda <= z <= direita
        esquerda, direita, _ = limites(n, L, a, b)
        assert esquerda <= z <= direita
        totais["falhas_com_sucessor"] += 1


def bezout(u, v, sinal):
    # Resolução independente por busca de d, inclusive nos extremos 0 e v.
    for d in range(v+1):
        c, resto = divmod(u*d+sinal, v)
        if not resto and c >= 0:
            return c, d
    raise AssertionError("Sem solução não negativa")


def caracteres():
    for p in (5, 7, 11):
        quadrados = {x*x % p for x in range(1, p)}
        for u in range(1, 16):
            for v in range(1, 16):
                if gcd(u, v) != 1:
                    continue
                for sinal in (-1, 1):
                    c, d = bezout(u, v, sinal)
                    assert v*c-u*d == sinal
                    residuos = [71*(c+t*u)*(d+t*v) % p for t in range(p)]
                    negativos = sum(r != 0 and r not in quadrados for r in residuos)
                    if u*v % p == 0:
                        assert len(set(residuos)) == p and negativos == (p-1)//2
                        totais["lineares"] += 1
                    else:
                        chi = 1 if 71*u*v % p in quadrados else -1
                        assert residuos.count(0) == 2 and negativos == (p-2+chi)//2
                        totais["quadraticos"] += 1
                    totais["bezout_v_um"] += int(v == 1)


def bandas(n, L, A, B, a, b):
    """Percorre ponto a ponto só nos exemplos pequenos. Compara o corte com janela."""
    h = 2*(L-1)
    k = isqrt(a*n//b)
    vistos = []
    for lo, hi in ((A, min(B, k)), (max(A, k+1), B)):
        if lo > hi:
            totais["ramo_vazio"] += 1
            continue
        valores = [altura(n, a, b, z) for z in range(lo, hi+1)]
        m = min(valores)
        grupos = {}
        for z, valor in enumerate(valores, lo):
            grupos.setdefault((valor-m)//h, []).append(z)
        for pontos in grupos.values():
            assert pontos == list(range(pontos[0], pontos[-1]+1))
            assert janela(n, pontos[0], pontos[-1], a, b)[1] <= L
            vistos.extend(pontos)
            totais["bandas"] += 1
        totais["maximo_na_divisoria"] += int(max(valores) > m and (max(valores)-m) % h == 0)
        totais["ramo_unitario"] += int(lo == hi)
    assert sorted(vistos) == list(range(A, B+1))
    totais["vertice_inteiro"] += int(A <= k <= B and k*k*b == a*n)


def trocas():
    bandas(75, 2, 9, 18, 3, 1)  # vértice inteiro, máximo na divisória
    bandas(99, 2, 9, 10, 10, 11)  # dois mínimos iguais, um por ramo
    bandas(99, 2, 9, 9, 10, 11)
    for W in (1, 5, 35):
        C, L = 4*(W+1)**2, 2
        n0 = (4*C*2)**2
        for lado_limiar in (-1, 1):
            n = n0+lado_limiar
            while gcd(W, n) > 1:
                n += 2*lado_limiar
            for superior in (False, True):
                lo, hi = dominio(n, superior)
                if n < n0:
                    a = next(a for a in range(1, W+1) if admissivel(n, a, 1, W))
                    bandas(n, L, lo, hi, a, 1)
                    totais["casos_limitados"] += 1
                    continue
                Lbase = 1+C*(L-1)
                assert 2*(Lbase-1) % 2 == 0 and (8*(Lbase-1))**2 <= n
                assert (W+1)*teto(n, Lbase) <= teto(n, L)
                usadas = set()
                cursor = lo
                for A, B, u, v, _, _ in caminhada(n, Lbase, superior=superior):
                    assert A == cursor and (u, v) not in usadas
                    usadas.add((u, v))
                    cursor = B+1
                    for sinal in (-1, 1):
                        c, d = bezout(u, v, sinal)
                        t = next(t for t in range(1, W+1) if admissivel(n, c+t*u, d+t*v, W))
                        a, b = c+t*u, d+t*v
                        assert gcd(a, b) == 1 and 1 <= b <= (W+1)*v <= teto(n, L)
                        for z in range(A, B+1):
                            assert v*altura(n, a, b, z) == b*altura(n, u, v, z)+Fraction(sinal*n, z)
                        assert Fraction(n*(B-A), v*A*B) <= Fraction(2*(B-A), v)
                        bandas(n, L, A, B, a, b)
                        totais["trocas_positivas" if sinal > 0 else "trocas_negativas"] += 1
                assert cursor == hi+1


def ancoras():
    # mu pelo somatório nos divisores. A contagem direta usa apenas o MDC.
    mu = [0, 1]
    for k in range(2, 129):
        mu.append(-sum(mu[d] for d in range(1, k) if k % d == 0))
    for p in (5, 7):
        for Y in range(1, 129):
            direta = sum(gcd(a, b) == 1 for b in range(1, Y+1, p)
                         for a in range(p, b, p) if 6*b <= 10*a <= 9*b)
            soma = 0
            for k in range(1, Y+1):
                if k % p and mu[k]:
                    # a=k*x, b=k*y. Contam-se os x múltiplos de p entre as bordas.
                    for y in range(pow(k, -1, p), Y//k+1, p):
                        soma += mu[k] * ((9*y)//(10*p) - (6*y-1)//(10*p))
            assert soma == direta
            totais["mobius"] += 1
    n, L, T = REF["N"], REF["L"], REF["T"]
    for a, b in ((5, 6), (7, 8), (20, 31), (21, 29)):
        k = isqrt(a*n//b)
        z = min((k, k+1), key=lambda j: abs(b*j*j-a*n))
        erro = abs(b*z*z-a*n)
        assert erro**2 <= 4*b*b*n and not admissivel(n, a, b, 35)
        opcoes = {(u, v) for u, v, _, _ in cobrem(n, L, z, T)}
        assert (a, b) in opcoes
        assert (len(opcoes) == 1) == (b <= 8)
        totais["centros_arredondados"] += 1
        for u, v in opcoes-{(a, b)}:
            assert n <= n*abs(b*u-a*v) <= b*abs(v*z*z-u*n)+v*erro
            totais["determinantes_alternativos"] += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gerar", action="store_true", help="emite contagens em JSON")
    args = parser.parse_args()
    pontos_e_larguras()
    malhas()
    convergentes_e_inversao()
    caracteres()
    trocas()
    ancoras()
    assert all(totais.values()), totais
    assert {"secante_nula", "secante_positiva", "secante_negativa"} <= totais.keys()
    if args.gerar:
        print(json.dumps(totais, sort_keys=True, indent=2))
    else:
        assert totais == json.loads((DADOS/"bordas.json").read_text(encoding="utf-8"))
        for chave, quantidade in sorted(totais.items()):
            print(f"{chave}={quantidade}")
        print("Todos os controles de borda passaram.")


if __name__ == "__main__":
    main()
