#!/usr/bin/env python3
"""H4. A busca usa determinantes. A prova finita lê a lista e verifica pares de marcas."""
import argparse
import csv
import sys
from math import gcd, isqrt

from nucleo import DADOS, REF, admissivel, convergentes, limites

N, L = REF["N"], REF["L"]
A, B = REF["lo"], REF["hi"]
T = 871804
G = 2 * L  # largura máxima estrita no vértice
ARQUIVO = "minimo_teto.csv"
CAMPOS = ("z", "u", "v", "S0")


def candidatos(z, inicio, fim):
    """Procura apenas. Agrupa os pares possíveis por m = b*u-a*v."""
    # Pelo limite de H1, |v*z²-u*N| <= erro em todo o grupo de denominadores.
    erro = isqrt(4 * fim * G * z**3) + G*z
    # Uma boa aproximação restringe o número de determinantes. Qualquer
    # fração reduzida serviria para a inclusão, inclusive 1/1.
    cap = max(2, isqrt(fim * N // erro))
    a, b, _ = list(convergentes(z*z, N, cap))[-1]
    maximo = (b*erro + fim*abs(b*z*z-a*N)) // N
    inverso = pow(a, -1, b)
    for m in range(-maximo, maximo+1):
        if m == 0:
            if inicio <= b <= fim:
                yield a, b
            continue
        primeiro = inicio + (-m*inverso-inicio) % b
        for v in range(primeiro, fim+1, b):
            u = (a*v+m)//b
            if u >= 1 and gcd(u, v) == 1:
                yield u, v


def construir():
    """Gera um CSV na saída padrão, sem usar o traçado de 8.868 como premissa."""
    saida = csv.writer(sys.stdout, lineterminator="\n")
    saida.writerow(CAMPOS)
    z = B
    while z >= A:
        melhor = None
        inicio, cap = 1, T
        while inicio <= cap:
            fim = min(2*inicio-1, cap)
            for u, v in candidatos(z, inicio, fim):
                if not admissivel(N, u, v, 35):
                    continue
                lo, hi, s = limites(N, L, u, v)
                if lo <= z <= hi:
                    opcao = (max(A, lo), v, u, s)
                    if melhor is None or opcao < melhor:
                        melhor = opcao
            if melhor is not None:
                y = melhor[0]-1
                if y < A:
                    break
                # Melhorar o alcance requer cobrir y e z de uma só vez.
                cap = min(cap, (4*G*z-1)//(z-y)**2)
            inicio = fim+1
        assert melhor is not None
        lo, v, u, s = melhor
        saida.writerow((z, u, v, s))
        z = lo-1


def passa(u, v):
    # Critério de Euler, independente da tabela de resíduos da busca.
    return (gcd(u, v) == 1 and pow(N*u*v, 2, 5) == 4
            and pow(N*u*v, 3, 7) == 6)


def ambas(y, z, u, v, s):
    return max((v*y*y+u*N)*z, (v*z*z+u*N)*y) <= (s+G-2)*y*z


def excluir(y, z):
    """Enumeração direta, sem convergentes, gerador ou escolha gulosa."""
    w = z-y
    assert w > 0
    cap = min(T, (4*G*z-1)//(w*w))
    passo = y*z
    erro = (G*passo-1)//w
    centro = 0
    testes = 0
    for v in range(1, cap+1):
        centro += passo
        # Todos os múltiplos de N no intervalo fechado [centro-erro, centro+erro].
        u = (centro+erro)//N
        while u > 0 and u*N >= centro-erro:
            if passa(u, v):
                testes += 1
                s = isqrt(4*u*v*N-1)+1
                s += (u+v-s) % 2
                assert not ambas(y, z, u, v, s), (y, z, u, v)
            u -= 1
    return cap, testes


def verificar():
    assert (A-1)**2*2 < N <= 2*A**2 and B**2 <= N < (B+1)**2
    with (DADOS/ARQUIVO).open(encoding="utf-8", newline="") as entrada:
        leitor = csv.reader(entrada)
        assert tuple(next(leitor)) == CAMPOS
        lista = [tuple(map(int, linha)) for linha in leitor]
    assert lista and lista[0][0] == B
    somacap = total = 0
    for i, (z, u, v, s) in enumerate(lista):
        y = lista[i+1][0] if i+1 < len(lista) else A-1
        assert A-1 <= y < z <= B and u >= 1 and 1 <= v <= T and passa(u, v)
        assert s >= 2 and (s-u-v) % 2 == 0 and (s-2)**2 < 4*u*v*N <= s*s
        assert ambas(y+1, z, u, v, s)
        if y >= A:
            cap, testes = excluir(y, z)
            somacap += cap
            total += testes
    print(f"H4 | N={N}, L={L}, W=35, teto={T}, domínio fechado=[{A},{B}]")
    print(f"Cobertura positiva={len(lista)}, marcas distintas={len(lista)}, "
          f"pares consecutivos incompatíveis={len(lista)-1}")
    print(f"Denominadores examinados com repetição={somacap}, "
          f"pares filtrados testados com repetição={total}")
    print(f"Mínimo de blocos sem exceção no teto crítico={len(lista)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gerar", action="store_true", help="emite apenas o CSV")
    if parser.parse_args().gerar:
        construir()
    else:
        verificar()
