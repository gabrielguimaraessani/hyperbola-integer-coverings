"""Verificação direta por marcas incompatíveis, sem importar os geradores."""
import csv
from math import gcd, isqrt
from pathlib import Path

if not __debug__:
    raise RuntimeError("Execute sem -O e sem -OO.")

DADOS = Path(__file__).resolve().parent / "dados"
N, L, T, TC = 52940715996878791, 33, 4512, 871804
A, B = 162697136, 230088496
H = 2*(L-1)


def linhas(nome, cabecalho):
    with (DADOS/nome).open(encoding="utf-8", newline="") as f:
        leitor = csv.reader(f)
        assert next(leitor) == cabecalho.split(",")
        for linha in leitor:
            assert len(linha) == 1+cabecalho.count(",")
            yield tuple(map(int, linha))


def passa(a, b):
    return pow(N*a*b, 2, 5) == 4 and pow(N*a*b, 3, 7) == 6


def paridade(t, a, b):
    return t + (a+b-t) % 2


def vertice(a, b):
    return paridade(1+isqrt(4*N*a*b-1), a, b)


def intervalo(a, b):
    u = vertice(a, b)+H
    r = isqrt(u*u-4*N*a*b)
    return max(A, -((r-u)//(2*b))), min(B, (u+r)//(2*b))


def no_ponto(z, teto):
    """O limite no determinante vem de b(z-c)^2 < (h+2)z."""
    g = H+2
    for b in range(1, teto+1):
        e = isqrt(4*g*b*z**3)+g*z
        for a in range(max(1, -((e-b*z*z)//N)), (b*z*z+e)//N+1):
            if gcd(a, b) == 1 and b*z*z+a*N <= (vertice(a, b)+H)*z:
                yield a, b


def excecoes():
    pts = list(linhas("testemunhas.csv", "i,z,brutos,maximais,u,v,z_lo,z_hi"))
    marcas = [r[1] for r in pts]
    assert len(marcas) == 46 and marcas == sorted(set(marcas), reverse=True)
    reps, total = set(), 0
    for i, (j, z, n, k, u, v, lo, hi) in enumerate(pts, 1):
        assert i == j and A <= z <= B
        opcoes = list(no_ponto(z, T))
        total += len(opcoes)
        assert len(opcoes) == n and k == 1 and (u, v) in opcoes
        assert (lo, hi) == intervalo(u, v)
        assert sum(lo <= t <= hi for t in marcas) == 1
        for a, b in opcoes:
            x, y = intervalo(a, b)
            assert lo <= x <= z <= y <= hi and not passa(a, b)
        reps.add((u, v))
    assert len(reps) == 46 and total == 278
    print(f"Testemunhas={len(reps)}, opções={total}, admissíveis=0, um máximo por ponto.")
    return reps


def topo(x, z, a, b):
    p = z if b*x*z >= a*N else x
    return b*p*p+a*N, p


def inviavel(x, z, a, b, modo):
    """Decisão negativa para a dupla de marcas pela quadrática do topo."""
    n, d = topo(x, z, a, b)
    if modo == "fixa":
        return n > (vertice(a, b)+H)*d
    # m > U-G é necessário e suficiente. A igualdade reprova.
    if modo == "fechada":
        limiar = paridade((n+d-1)//d, a, b) - H - 2
    else:
        limiar = paridade(n//d+1, a, b) - H - 4
    k = limiar//(2*b)
    for t in (k, k+1):
        j = max(x, min(z, t))
        if b*j*j+a*N <= limiar*j:
            return True
    return False


def excluir(y, z, modo, W, teto, reps):
    """Enumera todos os pares possíveis, permitindo mudar de tangente."""
    w = z-y
    g = H+4 if modo == "movel" else H+2
    if modo == "fixa":
        teto = min(teto, (4*g*z-1)//(w*w))
    elif w >= 2:
        teto = min(teto, (g*((y+z)//2)-1)//(w*w//4))
    passo = y*z
    erro = (g*passo-1)//w
    centro = 0
    for b in range(1, teto+1):
        centro += passo
        a = (centro+erro)//N
        while a > 0 and a*N >= centro-erro:
            if gcd(a, b) == 1 and (W == 1 or passa(a, b) or (a, b) in reps):
                assert inviavel(y, z, a, b, modo), (modo, W, y, z, a, b)
            a -= 1


def positivo(x, z, a, b, s, modo, K):
    """Para a prova positiva usa os inteiros vizinhos do vértice de H."""
    if modo == "fixa":
        assert s == vertice(a, b)
    else:
        c = isqrt(a*N//b)
        pontos = {x, z} | {k for k in (c, c+1) if x <= k <= z}
        assert s == paridade(min(b*k+(a*N+k-1)//k for k in pontos), a, b)
    maximo = max(b*k+a*N//k for k in (x, z))
    if modo == "movel":
        assert K == max(0, 1+(maximo-s)//2) <= L
    else:
        assert all(b*k*k+a*N <= (s+H)*k for k in (x, z))


def minimo(modo, W, teto, alvo, reps=frozenset()):
    if teto == TC:
        dados = list(linhas("minimo_teto.csv", "z,u,v,S0"))
    elif modo == "movel":
        dados = [(z, a, b, s, x, k) for f, x, z, a, b, s, k in
                 linhas("movel.csv", "W,lo,hi,a,b,S,K") if f == W]
    else:
        arq, coluna = ("fixa.csv", "S0") if modo == "fixa" else ("movel_fechada.csv", "S")
        dados = [r[1:] for r in linhas(arq, "W,z,a,b,"+coluna) if r[0] == W]
    assert len(dados) == alvo and dados[0][0] == B
    usadas = set()
    for i, (z, a, b, s, *resto) in enumerate(dados):
        y = dados[i+1][0] if i+1 < len(dados) else A-1
        assert A-1 <= y < z <= B and a > 0 and 1 <= b <= teto and gcd(a, b) == 1
        if W == 35 and not passa(a, b):
            assert (a, b) in reps
            usadas.add((a, b))
        if resto:
            assert resto[0] == y+1
        positivo(y+1, z, a, b, s, modo, resto[1] if resto else None)
        if y >= A:
            excluir(y, z, modo, W, teto, reps)
    assert usadas == reps
    print(f"{modo} W={W} T={teto} E={len(usadas)} B={len(dados)} duplas excluídas={len(dados)-1}")


def controles():
    for teto, n, e in ((T, 8360, 46), (TC, 8868, 0)):
        cursor, total, falhas = B, 0, 0
        for t, z, x, a, b, s, f in linhas("vertice.csv", "teto,z,esquerda,u,v,S0,excecao"):
            if t != teto:
                continue
            assert z == cursor and z >= A and a > 0 and 1 <= b <= t and gcd(a, b) == 1
            assert s == vertice(a, b) and f == int(not passa(a, b))
            assert x == -((isqrt((s+H)**2-4*a*b*N)-s-H)//(2*b))
            positivo(max(A, x), z, a, b, s, "fixa", None)
            cursor = x-1
            total += 1
            falhas += f
        assert cursor < A and (total, falhas) == (n, e)
        print(f"Cobertura de controle T={teto} B={total} falhas={falhas}")


def verificar():
    assert 2*(A-1)**2 < N <= 2*A*A and B*B <= N < (B+1)**2
    assert (T-3)**4*H**2 < 32*N <= (T-2)**4*H**2 and gcd(N, 35) == 1
    print(f"N={N} L={L} h={H} domínio=[{A},{B}] inteiros={B-A+1} T0={T}")
    reps = excecoes()
    primeira = next((a, b) for a, b in no_ponto(B, TC) if passa(a, b))
    assert primeira == (TC-1, TC)
    print(f"Em {B}, primeiro par admissível={TC-1}/{TC}.")
    controles()
    minimo("fixa", 1, T, 3735)
    minimo("fixa", 35, T, 7821, reps)
    minimo("fixa", 35, TC, 8342)
    minimo("movel", 1, T, 3603)
    minimo("movel", 35, T, 8608)
    minimo("fechada", 1, T, 3679)
    minimo("fechada", 35, T, 8801)


if __name__ == "__main__":
    verificar()
