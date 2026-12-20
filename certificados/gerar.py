"""Gera os dois novos CSV em stdout. Uso descrito no README."""
import argparse
import csv
from math import gcd, isqrt
from pathlib import Path
import sys

N, A, B, T, H = 52940715996878791, 162697136, 230088496, 4512, 64
G = H + 2


def aceita(a, b, W):
    return W == 1 or (a*b*N % 5 in (2, 3) and a*b*N % 7 in (3, 5, 6))


def fixa(z, W, reps):
    """Busca no ponto z pela distância ao vértice. Desempate por b e a."""
    melhor = None
    rad, centro, passo = 4*G*z**3, 0, z*z
    for b in range(1, T+1):
        centro += passo
        erro = isqrt(rad*b) + G*z
        a = (centro + erro)//N
        while a > 0 and a*N >= centro - erro:
            if gcd(a, b) == 1 and (aceita(a, b, W) or (a, b) in reps):
                delta = 4*a*b*N
                s = isqrt(delta-1)+1
                s += (a+b-s) % 2
                if b*z*z + a*N <= (s+H)*z:
                    r = isqrt((s+H)**2-delta)
                    inicio = max(A, -((r-s-H)//(2*b)))
                    opcao = inicio, b, a, s
                    if melhor is None or opcao < melhor:
                        melhor = opcao
            a -= 1
    if melhor is None:
        raise ArithmeticError(z)
    return melhor


def camada(x, z, a, b):
    an = a*N
    k = isqrt(an//b)
    if b*k*(k+1) < an:
        k += 1
    k = min(z, max(k, x))
    s = b*k + (an+k-1)//k
    s += (a+b-s) % 2
    if b*x*x+an <= (s+H)*x and b*z*z+an <= (s+H)*z:
        return s
    return None


def opcoes(x, z, W):
    w = z-x
    if w == 0:
        # Um único ponto sempre serve. Há uma classe admissível módulo 35.
        yield next(a for a in range(1, 36) if aceita(a, 1, W)), 1
        return
    teto = T if w < 2 else min(T, (G*((x+z)//2)-1)//(w*w//4))
    erro = (G*x*z-1)//w
    for b in range(1, teto+1):
        centro = b*x*z
        a = (centro+erro)//N
        while a > 0 and a*N >= centro-erro:
            if gcd(a, b) == 1 and aceita(a, b, W):
                yield a, b
            a -= 1


def fechada(z, W, _):
    """Para cada par que cobre a largura de partida, estende até o limite."""
    w = min(z-A, 8192 if W == 1 else 4096)
    while True:
        melhor = None
        for a, b in opcoes(z-w, z, W):
            lo, hi = A-1, z-w
            if camada(hi, z, a, b) is None:
                continue
            while hi-lo > 1:
                meio = (lo+hi)//2
                if camada(meio, z, a, b) is None:
                    lo = meio
                else:
                    hi = meio
            opcao = hi, b, a, camada(hi, z, a, b)
            if melhor is None or opcao < melhor:
                melhor = opcao
        if melhor is not None:
            return melhor
        if w == 0:
            raise ArithmeticError(z)
        w //= 2


def gerar(modo):
    with (Path(__file__).parent/"dados/testemunhas.csv").open(encoding="utf-8") as f:
        reps = {(int(r["u"]), int(r["v"])) for r in csv.DictReader(f)}
    proximo = fixa if modo == "fixa" else fechada
    saida = csv.writer(sys.stdout, lineterminator="\n")
    saida.writerow(("W", "z", "a", "b", "S0" if modo == "fixa" else "S"))
    for W in (1, 35):
        z = B
        while z >= A:
            inicio, b, a, s = proximo(z, W, reps)
            saida.writerow((W, z, a, b, s))
            z = inicio-1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("modo", choices=["fixa", "fechada"])
    gerar(p.parse_args().modo)
