#!/usr/bin/env python3
"""Confere os SHA-256 dos dados distribuidos."""
import hashlib
from pathlib import Path
from nucleo import DADOS


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def distribuicao():
    manifesto = DADOS / "SHA256SUMS"
    nomes = set()
    for linha in manifesto.read_text(encoding="utf-8").splitlines():
        esperado, nome = linha.split("  ", 1)
        assert nome == Path(nome).name and nome not in nomes
        assert sha256(DADOS / nome) == esperado, f"Conteúdo divergente em {nome}"
        nomes.add(nome)
    assert nomes == {p.name for p in DADOS.iterdir() if p.suffix in (".csv", ".json", ".tsv")}
    print(f"SHA-256 | {len(nomes)} arquivos de dados íntegros")


if __name__ == "__main__":
    distribuicao()