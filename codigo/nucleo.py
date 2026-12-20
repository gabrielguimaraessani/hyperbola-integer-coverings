"""Primitivas exatas, sem ler código da coleção do projeto. Módulo de apoio dos verificadores."""
import csv
import json
from math import gcd, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Execute o Python sem -O nem -OO. As verificações usam assert.")

DADOS = Path(__file__).resolve().parents[1] / "dados"
PARAM = json.loads((DADOS / "parametros.json").read_text(encoding="utf-8"))
REF = PARAM["referencia"]


def linhas(arquivo):
    with (DADOS / arquivo).open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yield {k: int(v) if v.isdecimal() else v for k, v in row.items()}


def teto_div(n, d):
    return -(-n // d)


def raiz(n, k):
    """Piso da raiz de ordem k, via busca binária."""
    assert n >= 0 and k >= 1
    lo, hi = 0, 1 << teto_div(n.bit_length(), k)
    while hi - lo > 1:
        m = (hi + lo) // 2
        if m**k <= n:
            lo = m
        else:
            hi = m
    return lo


def dominio(n, superior=False):
    if superior:
        return isqrt(n - 1) + 1, isqrt(2 * n)
    return isqrt((n - 1) // 2) + 1, isqrt(n)


def teto(n, L):
    # Primeiro t com t^4 h^2 >= 32 N, acrescido de 2 (R=2).
    h = 2 * (L - 1)
    return 3 + isqrt(isqrt((32 * n - 1) // (h*h)))


def alinhado(s, a, b):
    return s + ((a + b - s) % 2)


def limites(n, L, a, b):
    """Subnível no vértice, sem recortar ao domínio."""
    delta = 4 * a * b * n
    s = alinhado(isqrt(delta - 1) + 1, a, b)
    u = s + 2 * (L - 1)
    r = isqrt(u*u - delta)
    return teto_div(u - r, 2*b), (u + r) // (2*b), s


def janela(n, A, B, a, b):
    """Mínimo pela diferença H(k+1)-H(k), máximo pelo sinal da secante."""
    assert 1 <= A <= B and min(a, b) >= 1
    an = a * n
    k = isqrt(an // b)
    if b * k * (k + 1) < an:
        k += 1
    k = min(B, max(A, k))
    ponta = B if b * A * B >= an else A
    s = alinhado(b*k + teto_div(an, k), a, b)
    topo = b*ponta + an // ponta
    return s, max(0, (topo - s) // 2 + 1)


def admissivel(n, a, b, W):
    """Apenas os filtros efetivamente utilizados nos certificados."""
    assert W in (1, 5, 35) and gcd(n, W) == 1
    if W == 1:
        return True
    x = n * a * b
    return x % 5 in (2, 3) and (W == 5 or x % 7 in (3, 5, 6))


def convergentes(num, den, cap):
    """Inclui os dois denominadores 1 quando presentes. Nível inicial 1."""
    numeradores = (0, 1)
    denominadores = (1, 0)
    nivel = 0
    while den:
        q, resto = divmod(num, den)
        nivel += 1
        a = numeradores[0] + q*numeradores[1]
        b = denominadores[0] + q*denominadores[1]
        if b > cap:
            break
        if a:
            yield a, b, nivel
        numeradores = numeradores[1], a
        denominadores = denominadores[1], b
        num, den = den, resto


def caminhada(n, L, superior=True, crescente=True):
    """B2 e especificação de empate de fonte 61. A saída recorta a parte já coberta."""
    A, B = dominio(n, superior)
    cap = teto(n, L)
    z = A if crescente else B
    while A <= z <= B:
        opcoes = []
        for a, b, nivel in convergentes(z*z, n, cap):
            esquerda, direita, s = limites(n, L, a, b)
            if esquerda <= z <= direita:
                fim = min(B, direita) if crescente else max(A, esquerda)
                opcoes.append((abs(fim-z), -b, a, nivel, fim, s))
        assert opcoes, (n, L, z)
        _, negb, a, nivel, fim, s = max(opcoes)
        yield min(z, fim), max(z, fim), a, -negb, nivel, s
        z = fim + (1 if crescente else -1)


def cobrem(n, L, z, cap):
    """Enumeração completa no vértice pela estimativa do determinante (fonte 200, §2)."""
    g = 2*L  # h+2
    rad = 4*g*z**3
    quadrado = z*z
    centro = 0
    for b in range(1, cap + 1):
        centro += quadrado
        # |aN-bz²| inteiro. Pode-se tomar o piso da raiz de 4 b (h+2) z³.
        erro = isqrt(rad*b) + g*z
        minimo = max(1, teto_div(centro-erro, n))
        maximo = (centro+erro)//n
        for a in range(minimo, maximo+1):
            if gcd(a, b) == 1:
                lo, hi, _ = limites(n, L, a, b)
                if lo <= z <= hi:
                    yield a, b, lo, hi
