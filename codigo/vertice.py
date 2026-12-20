#!/usr/bin/env python3
"""Certificados no vértice. A enumeração usa apenas o ponto ainda pendente."""
from math import gcd
from nucleo import REF, admissivel, cobrem, dominio, limites, linhas, teto

N, L, T = REF["N"], REF["L"], REF["T"]
A, B = dominio(N)


def verificar_tracado(cap, esperado, excecoes):
    z, total, falhas = B, 0, 0
    for r in linhas("vertice.csv"):
        if r["teto"] != cap:
            continue
        a, b = r["u"], r["v"]
        assert a > 0 and 1 <= b <= cap and gcd(a, b) == 1
        lo, hi, s = limites(N, L, a, b)
        assert z >= A and z == r["z"] and lo <= z <= hi
        assert (lo, s) == (r["esquerda"], r["S0"])
        falha = not admissivel(N, a, b, 35)
        assert falha == r["excecao"]
        falhas += falha
        total += 1
        z = lo - 1
    assert z < A and (total, falhas) == (esperado, excecoes)
    print(f"Traçado fonte 193 | teto={cap}, blocos={total}, exceções={falhas}")


def testemunhas():
    pontos = list(linhas("testemunhas.csv"))
    assert len(pontos) == 46
    representantes = set()
    opcoes = 0
    anterior = B + 1
    for i, r in enumerate(pontos, 1):
        z = r["z"]
        assert r["i"] == i and A <= z < anterior
        anterior = z
        pares = list(cobrem(N, L, z, T))
        opcoes += len(pares)
        assert len(pares) == r["brutos"] and r["maximais"] == 1
        rep = (r["u"], r["v"])
        assert rep in {(u, v) for u, v, _, _ in pares}
        lo, hi, _ = limites(N, L, *rep)
        lo, hi = max(A, lo), min(B, hi)
        assert (lo, hi) == (r["z_lo"], r["z_hi"])
        assert sum(lo <= p["z"] <= hi for p in pontos) == 1
        for u, v, esq, dir_ in pares:
            assert not admissivel(N, u, v, 35)
            assert lo <= max(A, esq) <= z <= min(B, dir_) <= hi
        representantes.add(rep)
    assert len(representantes) == len(pontos) and opcoes == 278
    print(f"fonte 210 | testemunhas distintas={len(pontos)}, opções={opcoes}, "
          "um superintervalo por testemunha")
    return representantes


def minimo(representantes=None):
    """Toda solução de E mínimo pode trocar suas exceções pelos representantes."""
    total = 0
    z = B
    usadas = set()
    while z >= A:
        esquerda = z + 1
        for u, v, lo, _ in cobrem(N, L, z, T):
            if (representantes is None or (u, v) in representantes
                    or admissivel(N, u, v, 35)):
                if lo < esquerda:
                    esquerda, escolha = lo, (u, v)
        assert esquerda <= z, z
        if representantes and escolha in representantes:
            usadas.add(escolha)
        total += 1
        z = esquerda - 1
    if representantes is not None:
        assert usadas == representantes
    return total


def teto_critico():
    assert B == 230088496
    # Primeiro denominador admissível na ponta superior, sem lacunas na enumeração.
    limite = 871804
    candidatos = {(a, b) for a, b, _, _ in cobrem(N, L, B, limite)
                  if admissivel(N, a, b, 35)}
    assert (limite-1, limite) in candidatos and min(b for _, b in candidatos) == limite
    verificar_tracado(limite, 8868, 0)
    print(f"Teto mínimo para E=0 | z={B}, ausência até {limite-1}, "
          f"testemunha {(limite-1)}/{limite}. Mínimo de blocos verificado por teto_critico.py.")


def main():
    assert (A, B, T) == (REF["lo"], REF["hi"], teto(N, L))
    verificar_tracado(T, 8360, 46)
    reps = testemunhas()
    teto_critico()
    livre = minimo()
    assert livre == 3735
    print(f"fonte 201 | mínimo livre={livre}")
    filtrada = minimo(reps)
    assert filtrada == 7821
    print(f"fonte 210 | mínimo lexicográfico=(E={len(reps)}, B={filtrada})")


if __name__ == "__main__":
    main()
