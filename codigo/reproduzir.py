#!/usr/bin/env python3
"""Executa as verificações portáteis e compara cada linha com a saída conservada."""
import subprocess
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
PROGRAMAS = ("integridade", "geometria", "movel", "extensoes", "vertice",
             "teto_critico", "filtro", "bordas", "painel", "algebra")


def main():
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 ou posterior.")
    for nome in PROGRAMAS:
        resultado = subprocess.run([sys.executable, "-B", "-X", "utf8", str(PASTA/(nome+".py"))],
                                   check=True, stdout=subprocess.PIPE, encoding="utf-8")
        referencia = (PASTA/"saidas"/(nome+".txt")).read_text(encoding="utf-8")
        if resultado.stdout != referencia:
            raise SystemExit(f"{nome}.py divergiu de saidas/{nome}.txt")
        print(f"{nome}.py | saída idêntica à referência", flush=True)
    print("Todas as verificações portáteis passaram.")


if __name__ == "__main__":
    main()
