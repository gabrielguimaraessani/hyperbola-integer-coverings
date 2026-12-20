#!/usr/bin/env python3
"""B6. Reconstrução inteira dos controles de 58 bits e teste da ambiguidade histórica."""
from math import gcd, isqrt

from nucleo import PARAM, convergentes, dominio, linhas, raiz, teto


def percurso(n, L, modulo):
    """Somente o setor superior de razão 2, passo máximo permitido por modulo."""
    assert modulo in (2, 24) and gcd(n, modulo) == 1
    z, ultimo = dominio(n, True)
    cap = teto(n, L)
    while z <= ultimo:
        opcoes = []
        for u, v, nivel in convergentes(z*z, n, cap):
            s = gcd(modulo, 2*(v+u*n))
            minimo = isqrt(4*u*v*n-1)+1
            inicio = minimo+(v+u*n-minimo) % s
            U = inicio+s*(L-1)
            if v*z*z+u*n > U*z:
                continue
            fim = min(ultimo, (U+isqrt(U*U-4*u*v*n))//(2*v))
            assert z <= fim and v*fim*fim+u*n <= U*fim
            assert fim == ultimo or v*(fim+1)**2+u*n > U*(fim+1)
            opcoes.append((fim, -v, u, nivel, inicio, s))
        fim, negv, u, nivel, inicio, s = max(opcoes)
        v = -negv
        posicao = u*n-v*z*z
        if posicao:
            assert (posicao > 0) == (nivel % 2 == 0)
        classe = "terminal" if not posicao else ("par" if nivel % 2 == 0 else "impar")
        yield z, fim, u, v, nivel, inicio, s, classe
        z = fim+1
    assert z == ultimo+1


def mediana_impar(n, cubos, casas):
    """Arredonda a raiz cúbica da mediana dos cubos positivos de uma lista ímpar."""
    assert len(cubos) % 2
    num = sorted(cubos)[len(cubos)//2]*10**(3*casas)
    den = n*n
    piso = raiz(num//den, 3)
    return piso+int(8*num >= (2*piso+1)**3*den)


def decimal(valor, casas):
    escala = 10**casas
    return f"{valor//escala}.{valor%escala:0{casas}d}"


def resumo():
    """Uma linha por configuração. O hash fixa inclusive a ordem e os desempates."""
    from hashlib import sha256

    dados = PARAM["painel_58"]
    n = dados["N"]
    assert dados["bits"] == n.bit_length() == 58 and dados["R"] == 2
    assert dominio(n, True) == (dados["lo"], dados["hi"])
    assert dados["W"] == dados["nivel_inicial"] == 1
    assert dados["lado"] == "superior" and dados["sentido"] == "crescente"
    assert dados["origem"] == "vertice" and dados["celula_alpha"] == "1/1..2/1"
    for ensaio in dados["execucoes"]:
        L, mod, h, T = (ensaio[k] for k in ("L", "modulo", "h", "T"))
        assert h == 2*(L-1) and T == teto(n, L)
        blocos = list(percurso(n, L, mod))
        contagem = {c: sum(r[-1] == c for r in blocos) for c in ("par", "impar", "terminal")}
        assert sum(contagem.values()) == len(blocos)
        inteiros, local = [], []
        assinatura = sha256()
        for linha in blocos:
            z, fim, u, v, nivel, inicio, s, classe = linha
            assinatura.update((",".join(map(str, linha))+"\n").encode("ascii"))
            inteiros.append((v*z)**3*h)
            local.append((v*z)**3*s*(L-1))
        yield dict(N=n, L=L, modulo=mod, T=T, blocos=len(blocos), **contagem,
                   eta_fixa=decimal(mediana_impar(n, inteiros, 12), 12),
                   eta_local=decimal(mediana_impar(n, local, 12), 12),
                   sha256_tracado=assinatura.hexdigest())


def conferir(tabela):
    import csv
    from fractions import Fraction
    from nucleo import DADOS

    with (DADOS/"painel_58.csv").open(encoding="utf-8", newline="") as f:
        assert list(csv.DictReader(f)) == [{k: str(v) for k, v in r.items()} for r in tabela]
    assert len(tabela) == 3
    arquivo = list(linhas("controle_58.csv"))
    assert len(arquivo) == 2
    for r in tabela:
        if r["L"] == 9:
            assert (r["blocos"], r["par"], r["impar"], r["terminal"]) == (17223, 14431, 2792, 0)
        else:
            origem = next(a for a in arquivo if a["modulo"] == r["modulo"])
            assert all(origem[k] == r[k] for k in ("N", "L", "modulo", "blocos"))
            assert origem["bits"] == 58 and origem["celula_alpha"] == "1/1..2/1"
            assert origem["terminais"] == r["terminal"] == 0
            porcento = Fraction(100*r["par"], r["blocos"])
            assert abs(porcento-Fraction(origem["perc_par"])) < Fraction(1, 10**11)
            # A referência decimal é histórica. Comparam-se 12 casas, sem usar float.
            original = Fraction(origem["mediana_eta"])
            assert abs(Fraction(r["eta_fixa"])-original) <= Fraction(1, 2*10**12)
            if r["modulo"] == 24:
                assert abs(Fraction(r["eta_local"])-original) > Fraction(1, 5)
        print(f"L={r['L']}, módulo={r['modulo']}, teto={r['T']}, "
              f"blocos={r['blocos']}, pares/ímpares/terminais={r['par']}/{r['impar']}/{r['terminal']}, "
              f"mediana fixa/local={r['eta_fixa']}/{r['eta_local']}")
    historico = PARAM["relato_58"]
    alvo = Fraction(historico["percentual_par"])
    assert historico["total_declarado"] - historico["soma_subtotais"] == 3
    for nome in ("soma_subtotais", "total_declarado"):
        b = historico[nome]
        # 83,95 arredondado ao centésimo de ponto percentual.
        opcoes = [p for p in range(b+1) if abs(100*p*alvo.denominator-b*alvo.numerator)*200
                  < b*alvo.denominator]
        assert opcoes and b != tabela[0]["blocos"]
        print(f"Histórico | denominador hipotético={b}, numeradores compatíveis com 83,95%={opcoes}")
        # Hipótese mais forte. Mesma bipartição e arredondamento também em fonte 184.
        duplas = [(p, b-p) for p in opcoes
                  if abs(Fraction(100*p, b)-Fraction(historico["captura_par"])) < Fraction(1, 20)
                  and abs(Fraction(100*(b-p), b)-Fraction(historico["captura_impar"])) < Fraction(1, 20)]
        assert duplas == [(b-2709, 2709)]
        print(f"Se os arredondamentos de fonte 184 e fonte 316 forem simultâneos | pares/ímpares={duplas[0]}")
    print("Nenhuma escolha de contagem histórica. fonte 237 confere nos dois controles de L=33.")


if __name__ == "__main__":
    import argparse
    import csv
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gerar", action="store_true", help="emite o resumo como CSV")
    tabela = list(resumo())
    if parser.parse_args().gerar:
        saida = csv.DictWriter(sys.stdout, fieldnames=tabela[0].keys(), lineterminator="\n")
        saida.writeheader()
        saida.writerows(tabela)
    else:
        conferir(tabela)
