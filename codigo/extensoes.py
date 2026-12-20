#!/usr/bin/env python3
"""Segunda verificação de M7. Sem chamar o oráculo de movel.py ou a janela de nucleo.py."""
import csv
from math import gcd
from pathlib import Path

if not __debug__:
    raise RuntimeError("Execute sem -O ou -OO")

N, L, T = 52940715996878791, 33, 4512
BASE, TOPO = 162697136, 230088496
DADOS = Path(__file__).resolve().parents[1] / "dados"


def maior_que(A, B, a, b, s):
    """H > s em todos os inteiros. A quadrática z(H-s) tem eixo s/(2b)."""
    k = s//(2*b)
    for j in (k, k+1):
        z = max(A, min(j, B))
        if (b*z-s)*z+a*N <= 0:
            return False
    return True


def omitida(A, B, a, b):
    topo = max(b*A+a*N//A, b*B+a*N//B)
    return topo+1+(a+b-topo-1) % 2


def serve(a, b, W):
    return gcd(a, b) == 1 and (W == 1 or
            (pow(N*a*b, 2, 5) == 4 and pow(N*a*b, 3, 7) == 6))


def excluir(A, B, W):
    """Varre todos os b. Nenhum corte pelo ponto médio ou pela tangente da linha."""
    w = B-A
    erro = (2*(L+1)*A*B-1)//w
    passo = A*B
    centro = 0
    contagem = 0
    for b in range(1, T+1):
        centro += passo
        a = (centro+erro)//N
        while a > 0 and a*N >= centro-erro:
            if serve(a, b, W):
                contagem += 1
                U = omitida(A, B, a, b)
                assert not maior_que(A, B, a, b, U-2*(L+1)), (A, B, a, b)
            a -= 1
    return contagem


def verificar():
    assert 2*(BASE-1)**2 < N <= 2*BASE**2 and TOPO**2 <= N < (TOPO+1)**2
    assert (T-3)**4*(2*L-2)**2 < 32*N <= (T-2)**4*(2*L-2)**2
    anterior = {1: TOPO+1, 35: TOPO+1}
    faixas, testes = {1: 0, 35: 0}, {1: 0, 35: 0}
    with (DADOS/"movel.csv").open(encoding="utf-8", newline="") as f:
        leitor = csv.reader(f)
        assert next(leitor) == ["W", "lo", "hi", "a", "b", "S", "K"]
        for linha in leitor:
            W, A, B, a, b, S, K = map(int, linha)
            assert BASE <= A <= B == anterior[W]-1
            assert 1 <= b <= T and a >= 1 and serve(a, b, W) and 0 < K <= L
            U = omitida(A, B, a, b)
            # Os limites de cima e de baixo fixam simultaneamente S e K exatos.
            assert U-2*K == S
            assert maior_que(A, B, a, b, S-2) and not maior_que(A, B, a, b, S)
            if A > BASE:
                testes[W] += excluir(A-1, B, W)
            anterior[W] = A
            faixas[W] += 1
    assert faixas == {1: 3603, 35: 8608}
    for W, k in faixas.items():
        assert anterior[W] == BASE
        print(f"M7 | W={W}, faixas={k}, extensões excluídas={k-1}, "
              f"denominadores={(k-1)*T}, testes de quadrática={testes[W]}")


if __name__ == "__main__":
    verificar()
