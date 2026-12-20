"""Confere o pacote e compara as duas execuções com as referências UTF-8."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

PASTA = Path(__file__).resolve().parent


def main():
    esperados = {"README.md", "todos.py", "gerar.py", "verificar.py", "parecer_20261216.py",
                 "saidas/verificar.txt", "saidas/parecer_20261216.txt"}
    esperados.update("dados/"+nome+".csv" for nome in
                     ("fixa", "movel", "movel_fechada", "minimo_teto", "testemunhas", "vertice"))
    conferidos = set()
    for linha in (PASTA/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        resumo, nome = linha.split("  ", 1)
        if nome not in esperados or nome in conferidos:
            raise SystemExit("Entrada inesperada no manifesto "+nome)
        if sha256((PASTA/nome).read_bytes()).hexdigest() != resumo:
            raise SystemExit("SHA-256 divergente em "+nome)
        conferidos.add(nome)
    if esperados != conferidos:
        raise SystemExit("Manifesto incompleto")
    print(f"certificados-v20261216 | SHA-256 conferido em {len(conferidos)} arquivos.", flush=True)
    for nome in ("parecer_20261216", "verificar"):
        resultado = subprocess.run([sys.executable, "-B", "-X", "utf8", str(PASTA/(nome+".py"))],
                                   check=True, stdout=subprocess.PIPE, encoding="utf-8")
        if resultado.stdout != (PASTA/"saidas"/(nome+".txt")).read_text(encoding="utf-8"):
            raise SystemExit("Saída divergente de "+nome)
        print(resultado.stdout, end="", flush=True)
    print("As duas saídas coincidem com as referências.")


if __name__ == "__main__":
    main()
