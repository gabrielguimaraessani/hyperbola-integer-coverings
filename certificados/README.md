# Covering certificates · v20261216

Standalone local package for §6 of *Integer Coverings of the Hyperbola with Fixed and Moving Origins* and §C of the supplement. There is no permanent deposit of this revision yet.

## Reproduction

In the folder containing this index, run `python3 -B todos.py`. Python 3 with the standard library is enough, without the optimizations `-O` or `-OO`. The session used integer arithmetic and exact fractions. The command reads the local data, checks the 13 files listed in [SHA256SUMS](SHA256SUMS) and compares two outputs in full with what is expected. It does not write to the CSV files. The manifest associates names and bytes of this version. It does not authenticate authorship or date.

* [verificar.py](verificar.py) checks the certificates in the table below. The complete expected output is in [saidas/verificar.txt](saidas/verificar.txt).
* [parecer_20261216.py](parecer_20261216.py) sweeps the heights in the examples of the review, enumerates the layers, computes the convergents and redoes the six grid controls and the percentages. Check [saidas/parecer_20261216.txt](saidas/parecer_20261216.txt). The percentages use the totals audited by `verificar.py`.
* [gerar.py](gerar.py) is optional. `python3 -B gerar.py fixa` and `python3 -B gerar.py fechada` print to standard output the two new traces `fixa.csv` and `movel_fechada.csv`, respectively. To compare them without writing files, append `| cmp - dados/fixa.csv` or `| cmp - dados/movel_fechada.csv` to the corresponding command. The proof of the minima does not need this generator.

## Index of statements and outputs

Fix \(N=52\,940\,715\,996\,878\,791\), \(L=33\), \(h=64\), lower sector of ratio 2 with both endpoints included, from 162,697,136 to 230,088,496. There are 67,391,361 integers. The short cap is \(T_0=4\,512\). The critical cap is \(T_c=871\,804\). One requires \(a,b\ge1\), \(\gcd(a,b)=1\), \(b\le T\). With \(W=35\), a violation of the condition \(\chi_5(Nab)=\chi_7(Nab)=-1\) is an exception. For \(W=1\) the filter is empty. The cost \(B\) includes ranges without layers. At the fixed origin, \(E\) counts distinct exceptional tangents. Each letter in the data column identifies the file and its full SHA-256 in the next table.

| Finite statement | W | T | Data | Routine in `verificar.py` | Expected output |
|---|---:|---:|---|---|---|
| Original free moving minimum | 1 | 4,512 | M | `minimo("movel", …)` | 3,603 blocks, 3,602 excluded pairs |
| Original moving minimum without exceptions | 35 | 4,512 | M | `minimo("movel", …)` | 8,608 blocks, 8,607 pairs |
| Free fixed minimum | 1 | 4,512 | F | `minimo("fixa", …)` | 3,735 blocks, 3,734 pairs |
| Minimum of exceptions at the vertex | 35 | 4,512 | P, F | `excecoes` and `minimo` | 46 witnesses, 278 options, zero admissible, 46 representatives used |
| Lexicographic fixed minimum in \((E,B)\) | 35 | 4,512 | P, F | `excecoes` and `minimo` | (46, 7,821), 7,820 pairs |
| Smallest fixed cap for \(E=0\) | 35 | 871,804 | C | `no_ponto` and `minimo` | first pair at the right endpoint 871803/871804 and full covering |
| Fixed minimum without exceptions at the critical cap | 35 | 871,804 | C | `minimo("fixa", …)` | 8,342 blocks, 8,341 pairs |
| Closed free moving minimum | 1 | 4,512 | J | `minimo("fechada", …)` | 3,679 blocks, 3,678 pairs |
| Closed moving minimum without exceptions | 35 | 4,512 | J | `minimo("fechada", …)` | 8,801 blocks, 8,800 pairs |
| Sufficiency controls at the vertex | 35 | both | V | `controles` | 8,360 with 46 failures and 8,868 with no failures, respectively |

| Key | File | SHA-256 |
|---|---|---|
| M | [dados/movel.csv](dados/movel.csv) | `cfd7351cb9c1a63e805d0b0e5353236b8e8c739c0ae958cef0aa02efe7646f51` |
| F | [dados/fixa.csv](dados/fixa.csv) | `da5ee8bd717b04ae4ffd015abb98613fc749d965a0a61474f2847979a8c32233` |
| P | [dados/testemunhas.csv](dados/testemunhas.csv) | `10c230f47748da7b0f26d5b2dfac0624f93a0ed284639584ae709ccbeb259bb7` |
| C | [dados/minimo_teto.csv](dados/minimo_teto.csv) | `0b424cdb2da708bcf2005c0246687c9c476b8d2923c25e190c29b818dde93a76` |
| J | [dados/movel_fechada.csv](dados/movel_fechada.csv) | `c89aac7568f8f6542168a16a078c867ddf8a78e4f472da9a3932c71bc017035e` |
| V | [dados/vertice.csv](dados/vertice.csv) | `361a70c8306f464bf11aeea4399a7024e1bf5fca20b798c4dd437533e29903e9` |

The SHA-256 hashes of the programs and of the two outputs are in the [same manifest](SHA256SUMS). M, P, C and V are byte-for-byte copies of the CSV files with the same names in the article's `dados/` directory. F was produced in this revision and J records an additional control. The names \(u,v\) and \(a,b\) denote the numerator and the denominator, respectively.

## Why the check decides the minimum

For \(H(z)=bz+aN/z\), round \(2\sqrt{abN}\) or \(\min H\) up to the parity of \(a+b\), obtaining \(S_0\) or \(S\). The fixed rule requires \(\max H\le S_0+h\). The original moving rule requires \(\max H<S+h+2\). The closed moving rule requires \(\max H\le S+h\). In M the columns `lo,hi` are inclusive. In F, C and J, each `z` is the right endpoint still pending, in decreasing order within each mode. The left endpoint is the next mark plus 1, or the boundary of the domain at the end. The program recomputes the extrema, the parity, the endpoint conditions and, in M, the inclusive count of levels.

To certify the lower bound, given consecutive \(y<z\) and \(w=z-y\), write \(G=h+2\) for the fixed and closed moving rules, \(G=h+4\) for the original moving rule. The absolute difference of heights is less than \(G\). Hence \(w|byz-aN|<Gyz\). At the vertex, the two points are less than \(\sqrt{Gz/b}\) away from the center. Thus \(bw^2<4Gz\). For the moving rules, the chord at the midpoint gives \(b\lfloor w^2/4\rfloor<G\lfloor(y+z)/2\rfloor\), with no reduction of the cap when \(w=1\). Integer divisions use the strict bound decreased by one. All possible numerators are enumerated for each remaining denominator.

The exclusion at the vertex tests the two endpoints. For the moving rules, \(U\) is the smallest integer with the prescribed parity above the maximum, equality being allowed only for the closed moving rule. Serving the pair is equivalent to \(\min H>U-G\). Multiplying by \(x>0\) reduces the test to an integer convex quadratic at the two clipped neighbors of the axis. Since any interval that reaches two marks reaches two consecutive ones and clipping preserves feasibility, each mark needs a block. The exclusion allows the tangent to change.

For P, a fixed tangent serving a point \(z\) satisfies \(|bz^2-aN|\le\lfloor\sqrt{4bGz^3}\rfloor+Gz\) by difference of squares. The complete enumeration gives, at each witness, an interval containing all the others after clipping and no other witness. All of them violate the filter. Thus \(E\ge46\). The covering F attains the bound. Among coverings with \(E=46\), replacing each exception by its representative only enlarges the union. The exclusion of the pairs for 7,821 is done in this reduced family, including all filtered pairs. The same enumeration at the maximum point of the domain gives the necessity of \(T_c\), and C gives its sufficiency.

In the small test \(N=617,L=2,W=1,I_+=[25,35]\), \(T_0=11\). The tangent \(1/1\) gives \(S_0=S=50\) and maximum \(1842/35\). The original moving rule passes and the two closed rules fail. The fixed selector uses two blocks, while \(3/2\) gives one. The two equality controls use \(N=435,1431\). The grid controls traverse the odd non-squares from 65 to 515, all allowed even heights, both sides and directions.

This is a finite verification prepared with AI assistance. It does not certify the asymptotic analysis, the algorithmic integration or bibliographic priority. Independent human review is still pending.
