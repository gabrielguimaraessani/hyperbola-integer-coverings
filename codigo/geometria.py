#!/usr/bin/env python3
"""Controles de B1–B3, B5–B6, R3, R4 e R6. Nenhum número em ponto flutuante."""
from itertools import combinations
from math import gcd, isqrt

from nucleo import (PARAM, REF, caminhada, cobrem, dominio, janela,
                    linhas, raiz, teto_div)


def inicio_seguro(n, u, v, A, B):
    """Teto do mínimo contínuo e mínimo universal, antes da paridade."""
    base = 1 + isqrt(4*u*v*n-1)
    if v*A*A >= u*n:
        return v*A + teto_div(u*n, A), base
    if v*B*B <= u*n:
        return v*B + teto_div(u*n, B), base
    return base, base


def perdas(n, p, q, u, v, A, B):
    assert n == p*q and A <= q <= B
    minimo, base = inicio_seguro(n, u, v, A, B)
    s = v*q+u*p
    numerador = v*A*A+u*n
    E = (q-A)*(u*p-v*A)
    assert numerador - A*s == E
    pelo_teto = teto_div(numerador, A) > s
    pelo_piso = max(base, numerador//A) > s
    assert pelo_teto == (E > 0) and pelo_piso == (E >= A)
    inicio, k = janela(n, A, B, u, v)
    assert inicio <= s <= inicio + 2*(k-1) and (s-inicio) % 2 == 0
    assert minimo <= s
    return pelo_teto, pelo_piso, minimo > s


def censo():
    assert perdas(77, 7, 11, 3, 2, 10, 11) == (True, False, False)
    assert 77//10 == 7 and 77//7 == 11 and 77 % 7 == 0
    primos = [p for p in range(7, 80) if all(p % d for d in range(2, isqrt(p)+1))]
    pares = [(u, v) for v in range(1, 6) for u in range(v, 2*v+1) if gcd(u, v) == 1]
    semiprimos = casos = teto = piso = minimo = 0
    cursores = adiante = 0
    for p, q in combinations(primos, 2):
        if q >= 2*p:
            continue
        n = p*q
        semiprimos += 1
        lo, hi = dominio(n, True)
        for A in range(lo, hi+1):
            d = n//A
            fim = min(hi, n//d)
            diretos = [z for z in range(A, fim+1) if n % z == 0]
            previsto = [n//d] if n % d == 0 and A <= n//d <= fim else []
            assert diretos == previsto
            cursores += 1
            adiante += int(bool(diretos) and diretos[0] > A)
            if A > q:
                continue
            for B in range(q, hi+1):
                for u, v in pares:
                    t, f, m = perdas(n, p, q, u, v, A, B)
                    casos += 1
                    teto += t
                    piso += f
                    minimo += m
    assert (semiprimos, casos, teto, piso, minimo) == (88, 76197, 47549, 37793, 0)
    assert (cursores, adiante) == (1652, 88)
    print("fonte 23 e fonte 43 | N=77, teto perde 43, piso preserva 43, platô contém 11")
    print(f"fonte 43 | semiprimos={semiprimos}, faixas={casos}, omissões "
          f"teto/piso/mínimo={teto}/{piso}/{minimo}")
    print(f"fonte 45 | cursores={cursores}, divisores adiante={adiante}, divergências=0")


def amostra():
    totais = [0, 0, 0]
    blocos = base_total = retiradas = 0
    com_fator = set()
    for r in linhas("pouso.csv"):
        n, p, q, u, v, A, B = (r[k] for k in ("N", "p", "q", "u", "v", "a", "b"))
        assert n == p*q and p < q and A <= B
        lo, sm = inicio_seguro(n, u, v, A, B)
        assert (lo, sm) == (r["s_min"], r["sM"])
        blocos += 1
        base_total += r["s_max"]-sm+1
        retiradas += lo-sm
        if A <= q <= B:
            assert n not in com_fator
            com_fator.add(n)
            for j, perda in enumerate(perdas(n, p, q, u, v, A, B)):
                totais[j] += perda
    assert (blocos, len(com_fator), totais) == (3444, 128, [57, 57, 0])
    assert (base_total, retiradas) == (126187663, 113267)
    print(f"fonte 44 | blocos={blocos}, com fator={len(com_fator)}, omissões hipotéticas "
          f"teto/piso/mínimo={totais}, retiradas={retiradas} de {base_total}")


def largura_fixa():
    dados = PARAM["largura_fixa"]
    n, w = dados["N"], dados["w"]
    A = isqrt(n)+1
    B = A+dados["tamanho"]-1
    corte = raiz(n, 3)
    assert corte == 5814009618430
    # Limite estrito de fonte 21. O termo à direita é majorado para fora.
    piso_y = n//B
    separacao = min(A, piso_y-isqrt(corte)*(B-piso_y))
    assert separacao > 0 and separacao**2 > 4*w*(isqrt(corte*n)+1)+w*w
    t = 1+isqrt(4*n-1) + w-1
    R = (t + isqrt(t*t-4*n))//2
    assert A <= R < B and R*R+n <= t*R and (R+1)**2+n > t*(R+1)
    resultado = R-A+1, B-R, n//(R+1)-n//B+1
    assert resultado == (29765618683, 970234381317, 970234310048)
    print(f"fonte 21 | cobertos, descobertos, platôs na lacuna={resultado}")


def cobre_duas_pontas(n, L, A, B):
    # Um intervalo contendo A e B tem v*(B-A)^2 <= 4*(h+2)*B.
    if A == B:
        d = gcd(A*A, n)
        return A*A//d, n//d
    cap = 8*L*B // (B-A)**2
    for a, b, _, direita in cobrem(n, L, A, cap):
        if direita >= B:
            return a, b
    return None


def inversoes():
    for n, L, inf, sup in PARAM["inversoes"]["casos"]:
        obtidos = []
        for lado in (False, True):
            A, B = dominio(n, lado)
            par = cobre_duas_pontas(n, L, A, B)
            if par:
                obtidos.append(1)
            else:
                # A inexistência já foi testada para o intervalo completo.
                # Tente a divisão mais equilibrada antes das outras.
                for y in sorted(range(A, B), key=lambda z: abs(2*z-A-B)):
                    if (cobre_duas_pontas(n, L, A, y) and
                            cobre_duas_pontas(n, L, y+1, B)):
                        obtidos.append(2)
                        break
                else:
                    raise AssertionError((n, L, A, B))
        assert obtidos == [inf, sup]
        print(f"fonte 316 | N={n}, L={L}, mínimos inferior/superior={inf}/{sup}, sem teto")


def estatica():
    # Lei histórica de B1, limiar inteiro conservador, sem arredondar para paridade.
    for n, esperado in ((3308799957117667, 23826462), (REF["N"], 95305775)):
        inicio, fim = dominio(n, True)
        Y = 1 + raiz(n-1, 3)
        cobertura = []
        for v in range(1, isqrt(Y)+1):
            for u in range(v, min(Y//v, 2*v)+1):
                if gcd(u, v) > 1:
                    continue
                k = u*v
                extra = raiz((n-1)//k**3, 6)+1
                limite = isqrt(4*k*n) + extra
                r = isqrt(limite**2-4*k*n)
                cobertura.append((teto_div(limite-r, 2*v), (limite+r)//(2*v)))
        cursor = inicio
        for A, B in sorted(cobertura):
            if cursor > fim:
                break
            assert A <= cursor
            cursor = max(cursor, B+1)
        assert cursor > fim and fim-inicio+1 == esperado
        print(f"fonte 51 | N={n}, malha superior={esperado}, descobertos=0")


def direcao():
    n = PARAM["reversao"]["N"]
    esperados = {(129, True): 842, (129, False): 171,
                 (513, True): 846, (513, False): 184}  # décimos de porcento de fonte 316
    for L in PARAM["reversao"]["L"]:
        for crescente in (True, False):
            total = pares = terminais = 0
            for A, B, a, b, nivel, _ in caminhada(n, L, crescente=crescente):
                z = A if crescente else B
                erro = a*n-b*z*z
                terminais += erro == 0
                if erro:
                    assert (erro > 0) == (nivel % 2 == 0)
                    pares += nivel % 2 == 0
                # B5 na célula 1/1, 2/1. Identidade inteira da base unimodular.
                if b < a < 2*b:
                    m, j = 2*b-a, a-b
                    assert (m+2*j, m+j) == (a, b) and gcd(m, j) == 1
                total += 1
            decimos = (2000*pares+total)//(2*total)
            assert decimos == esperados[L, crescente] and terminais == 0
            sentido = "crescente" if crescente else "decrescente"
            print(f"fonte 316 | N={n}, L={L}, {sentido}, pares estritos={pares}/{total}, "
                  f"terminais={terminais}, percentual arredondado={decimos//10},{decimos%10}%")
    n = 199887798178694803  # fonte 236 e inventário interno B6, controle distinto do painel histórico
    niveis = [r[4] for r in caminhada(n, 9)]
    assert (len(niveis), sum(x % 2 == 0 for x in niveis)) == (17223, 14431)
    print(f"fonte 236 | controle L=9, blocos={len(niveis)}, "
          f"níveis pares={sum(x % 2 == 0 for x in niveis)}")


if __name__ == "__main__":
    censo()
    amostra()
    largura_fixa()
    inversoes()
    estatica()
    direcao()
