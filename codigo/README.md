# Reproducing the finite verifications

The manuscript provides the arguments for all \(N\) under the stated hypotheses. The programs in this folder check instances and certificates by exact arithmetic. They require no network, AI, compiler, external libraries, additional private files, or execution of the original programs.

## Execution

Use **Python 3.11 or later**, standard library, with `assert` checks enabled. The recorded run used Python 3.12.3. The `-B` option avoids writing cache. Do not use `-O`, `-OO` or `PYTHONOPTIMIZE`. The common module stops if the checks are disabled.

Enter the folder containing this README and run

```sh
python3 -B reproduzir.py
```

The command starts the verification programs below and compares the output of each one, line by line, with [saidas/](saidas/). It exits with an error if an assertion fails or the text differs. It does not modify the references. The expected result is in [saidas/reproduzir.txt](saidas/reproduzir.txt). To reproduce a single computation, use the first column.

| Command | What it checks | Recorded output |
|---|---|---|
| `python3 -B integridade.py` | SHA-256 of the data package in `../dados/`. | [integridade.txt](saidas/integridade.txt) |
| `python3 -B geometria.py` | B1, B2, B3, B5, B6, R3, R4 and R6. Static union, two inversions without cap, alternation and direction, safe start, plateaus and fixed width. | [geometria.txt](saidas/geometria.txt) |
| `python3 -B movel.py` | M5, M7 and M8. Extrema, enumeration, two moving minima, factors, packages with preserved borders and grid on both sides. | [movel.txt](saidas/movel.txt) |
| `python3 -B extensoes.py` | M7. Second decision for all ranges and extensions, by a quadratic from the top. | [extensoes.txt](saidas/extensoes.txt) |
| `python3 -B vertice.py` | Blocks at the vertex. Free minimum, witnesses, lexicographic minimum and smallest cap without exceptions. | [vertice.txt](saidas/vertice.txt) |
| `python3 -B teto_critico.py` | H4. Covering and exclusion of consecutive pairs of marks at the cap 871,804. | [teto_critico.txt](saidas/teto_critico.txt) |
| `python3 -B filtro.py` | H1 and M9. Anchor 4/5, neighbors of both signs, bands and denominator limits for 5 and 35. | [filtro.txt](saidas/filtro.txt) |
| `python3 -B bordas.py` | M5, M8, B2, B3, M9 and H1. Equalities, widths, inversion, signs, heights, bands and primitive count. | [bordas.txt](saidas/bordas.txt) |
| `python3 -B painel.py` | B6. Three 58-bit controls, comparison with source 237 and ambiguity of the historical percentages. | [painel.txt](saidas/painel.txt) |
| `python3 -B algebra.py` | B4, M1, M2 and M6. Local injectivity, degenerate gcd, maximum single step and three evaluations of the product. | [algebra.txt](saidas/algebra.txt) |

[nucleo.py](nucleo.py) is the local library of computation routines; it is not run on its own.

To regenerate the three new files without modifying the references, run the commands below in the folder of this README. `cmp` is optional and only compares bytes on Unix. The verification programs themselves use only Python.

```sh
python3 -B teto_critico.py --gerar | cmp - ../dados/minimo_teto.csv
python3 -B painel.py --gerar | cmp - ../dados/painel_58.csv
python3 -B bordas.py --gerar | cmp - ../dados/bordas.json
```

## How each certificate is checked

**Extrema and oracle.** Instead of traversing the long range, the computation uses the sign of \(H(k+1)-H(k)=b-aN/[k(k+1)]\) to decide which neighbor of the vertex minimizes the height. The larger endpoint is decided by the sign of \(bAB-aN\). In the short controls, `Fraction` allows every point to be compared. The 320 endpoint tests and the 160 enumeration tests use the draws specified in source 72, seed 592. The direct test covers all numerators up to a common bound, without pruning by the midpoint. Cases in which \(N\) and \(W\) have a common factor are negative controls. The values \(w=0,1,2\) are also tested, including with cap 1.

**Moving minima.** Each row is validated, and the extension attempt allows the tangent to change. Of the 3,603 and 8,608 ranges, only the last one of each covering ends at the boundary of the domain. The other extensions fail after the complete enumeration. A gcd with \(g=2\) recovers the factors, and the true layer is checked separately. The program validates the feasibility of the 4,566 and 8,210 packages of old borders without assigning them the minimum for free borders.

**Second decision of M7.** `extensoes.py` does not import the oracle. It finds the first height of the right parity strictly above the maximum, \(U\), and tests \(z(H(z)-U+2(L+1))>0\) at the two integers neighboring the axis of the quadratic, clipped to the range. To exclude each extension it traverses the 4,512 denominators, using only the endpoint restriction, primitivity and the filter before the decision. The output documents 3,602 and 8,607 excluded extensions and the numbers of final candidates.

**At the vertex.** For each cursor \(z\), all allowed denominators and the required range of numerators of source 200, §2, are traversed. The 46 marks are pairwise incompatible, and at each mark one interval contains all local candidates. This specific property allows the second minimum to be reduced to an interval covering with the representatives fixed. The minimum of 3,735 blocks is recomputed with all pairs. For the cap 871,804, the obstruction at the previous cap and the union of 8,868 blocks at the attained cap are checked. This total is an existence witness.

**Minimum at the critical cap.** The normal run of `teto_critico.py` separately checks the 8,342 positive ranges and the impossibility of covering two consecutive marks. It does not call the generator. For \(y<z\), \(G=66\) and \(w=z-y\), it suffices to traverse \(v\le\min(871804,\lfloor(4Gz-1)/w^2\rfloor)\) and the integers \(u>0\) with \(w|vyz-uN|\le Gyz-1\). The final test uses gcd, Euler's criterion, the parity start and the two endpoints. The 8,341 exclusions suffice by convexity. The `--gerar` option uses dyadic ranges, determinants and downward advance to the smallest reachable endpoint, as in §6. Changing the search does not change the acceptance criterion.

**Borders.** `bordas.py` uses all odd non-squares between 65 and 515 for the grids, both orientations and all allowed \(L\), besides directed cases present in the file. The cap is checked by the fourth-power inequality and the width by the sixth-power one. The tests include values exactly on the dividers and on the closed sublevels. The constant \(4(W+1)^2\) of §5 is tested for \(W=1,5,35\) with \(N\) immediately below and above the threshold, adjusted for coprimality. There are also 256 comparisons of the Möbius inversion with direct enumeration and four rounded centers, including alternatives at the cap.

**Panel.** `painel.py` reconstructs the list by convergents, checks the maximality of each endpoint for the tested pair and computes the SHA-256 of each walk in the convention of the data files in [dados/](../dados/). It sorts \((vz)^3h\) and divides by the common denominator \(N^2\). For a median of odd size, it compares integer cubes at the decimal midpoint to twelve places. The compatibility test of 83.95%, 83.9% and 16.1% uses rational intervals with no possible tie in the candidate denominators. The results do not choose the historical total.

**Filtered swap.** In the instance of source 199, `filtro.py` takes the first multiple of \(h\) for which \((W+1)T(h')\le T(h)\), provided \(h'\le X/4\). If necessary it uses denominator 1. The routine tests the neighbors of both signs and uses the positive one to cover the range. In each monotone branch it starts at the smallest value and clips at the initial height plus \(h\). The clip is obtained by solving the quadratic inequality with an integer square root. Assertions cover extrema, continuity and budget. The choice of the multiple is a test convention of this version. The asymptotic count is proved in the text.

**Landing and inversions.** The census of source 43 uses all primes and the limits specified in the manuscript. The trial in source 44 reapplies alternative rules to the existing trace. It does not recompile the rotor. For B3 it suffices to exclude a window containing the two endpoints and to find a division into two whenever the first search fails. The cap derived from the distance between endpoints avoids imposing an arbitrary cutoff. The reversal walk breaks ties by the smallest denominator and then by the largest numerator after clipping, as in source 61.

**Algebra.** The screening of source 88 requires the first \(L\) values of \(\beta^r\) to be distinct modulo \(N\). This condition is weaker than the hypothesis used to prepare \(g\) in the text. The control directly compares the residues at each known factor. In table source 56, the eight points are recomputed at each height, without using the expected residues to choose the tangent. The routine looks for the first fan of eight blocks among the initial 500, with \(a-b\) constant of modulus one, indices starting at zero, as in source 70. It checks the direct product, the signed transposition and the slicing with the tail. Seed 3278 governs the additional control of remainders. The literal implementation does not measure the cost of fast multiplication, the times in the table, or the cost of a general factorization.

## Limits and transparency

The scripts were written with AI assistance from the statements and conventions of the identified files. They ran locally with integers, directed divisions and exact fractions. No script extracted from the project collection was executed. The second implementation of the extension decisions also had AI assistance. Human review of the proofs and independent auditing of the certificates are still pending. A finite result does not prove an asymptotic order.
