# Integer Coverings of the Hyperbola with Fixed and Moving Origins

**Author:** Gabriel Magalhães Nunes Guimarães · ORCID [0000-0001-6289-2233](https://orcid.org/0000-0001-6289-2233)  
**License:** CC-BY-4.0  
**Repository:** https://github.com/gabrielguimaraessani/hyperbola-integer-coverings  
**Status:** published on Zenodo (DOI: 10.5281/zenodo.25437004, https://zenodo.org/records/25437004).

Separation, under the same denominator cap, between the minimum number of tangents violating a Legendre filter with a fixed origin at the vertex (order V^(3/2)) and with a moving origin at the minimum of each range (zero), both constructions using O_W(V^2) ranges.

The manuscript (English version) is in [manuscrito/main.pdf](manuscrito/main.pdf). The supplement and code are also deposited on Zenodo: [10.5281/zenodo.25437004](https://zenodo.org/records/25437004).

## Contents

- `manuscrito/`: `main.tex`, `main.bbl`, `main.pdf` (15 pages), `referencias.bib`, `numerico.bst`, and the supplement `suplemento.pdf` (12 pages) with its sources `suplemento.tex`, `suplemento.bbl` and `figuras/pacote.tex`.
- `codigo/`: portable verification programs and reference outputs; see [codigo/README.md](codigo/README.md).
- `certificados/`: finite certificates and reference outputs; see [certificados/README.md](certificados/README.md).
- `dados/`: minimal data for the verification programs.

Notes on this public copy: internal project locators were replaced in the copies of code, outputs and `dados/parametros.json` by neutral labels, without changing any computation. The internal provenance manifest is not distributed, and the `--origens` option of `integridade.py` (which depended on it) was removed from this copy. The supplement included here is the English version, without internal project locators.

## Reproduce the verifications

Requires Python 3.11 or later, standard library only. Do not use `-O`.

```sh
cd codigo && python3 -B reproduzir.py
```

Expected output: each verification program reports that its output is identical to the reference, and the run ends with `Todas as verificações portáteis passaram.` (program messages are in Portuguese).

Additional certificates of §6 (standalone package in `certificados/`):

```sh
cd certificados && python3 -B todos.py
```

The expected output ends with `As duas saídas coincidem com as referências.`

The checks are finite verifications. They do not replace checking the proofs.

## Compile the manuscript

```sh
cd manuscrito
pdflatex -no-shell-escape main.tex        # run three times in total; main.bbl is included with the sources
pdflatex -no-shell-escape suplemento.tex  # supplement; suplemento.bbl is included
```

## Integrity

`MANIFESTO.sha256` lists the SHA-256 of every file in this repository:

```sh
sha256sum -c MANIFESTO.sha256
```

## Resources

The development, writing and programs were assisted by AI. Reproduction requires neither AI nor network access. Independent human mathematical review is still pending.

## License

This material is licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).
