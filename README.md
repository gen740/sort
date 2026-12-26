# 100-input sorting networks in 26 and 28 layers

> [!NOTE]
> I (gen740) used Astra 6.3 for this work. I have not yet reviewed every part of the circuit, code, and proofs myself.

| Comparators | Layers | Circuit | Proof | Single deletions |
|---:|---:|---|---|---|
| **1,025** | 28 | [JSON](Sort_100_1025_28.json) | [LRAT](Sort_100_1025_28.lrat.gz) | [Witnesses](Sort_100_1025_28.witnesses) |
| 1,029 | **26** | [JSON](Sort_100_1029_26.json) | [LRAT](Sort_100_1029_26.lrat.gz) | [Witnesses](Sort_100_1029_26.witnesses) |

[Construction](reproduce.py) · [Direct verification](verify.py) · [Proof checker](proof.py) · [Run the checks](#reproduce-and-check)

The 28-layer construction gives **S(100) ≤ 1,025**. It saves **6 comparators and 4 layers** relative to the [1,031-comparator, 32-layer network](https://github.com/iwiwi/algorithm-proofs/blob/0fc79fc323bea0cfd62cad432a3cd0c9507f429f/02-Smaller-sorting-networks-for-23-input-sizes/networks/small/Sort_100_1031_32.json) in [*Smaller sorting networks for 23 input sizes*, Table 1, 22 December 2026](https://hexagonmath.org/pdf/2612.05751v1#page=2). The comparison concerns these two explicit circuits. The minimum possible size for 100 inputs remains open here.

> [!TIP]
> **December 24 follow-up · [Nine sorting networks, from 100 to 524,288 inputs](networks/README.md#december-24-archive)**
> The December 24 collection includes this 100-input circuit and eight more. Each uses fewer comparators at equal or lower depth than its entry in Table 1 of the paper above. For example, the [4,096-input construction](networks/PROOF.md#4096-inputs) goes from 133,119 comparators in 90 layers to **133,111 in 86**. [Check the circuits and proofs](networks/README.md#verify-the-results) with Python.

## December 26 update

The [current collection of verified sorting networks](networks/README.md) now contains 25 non-dominated size/depth points across 21 input sizes. It adds **226/15 (35 inputs), 240/15 (36 inputs), 374/18 (49 inputs)** and 15 larger circuits, including **43,848,909/212 (524,288 inputs)**. The [new circuit files, sources and proof instructions](networks/updates/2026-12-26/README.md) distinguish the search methods and verification. The original 100-input constructions below are unchanged.

## 26-layer variant

**December 24, 2026.** The 26-layer network trades four extra comparators for two fewer layers. Each of the four columns uses [Dobbelaere’s 131-comparator, 13-layer sorter](https://bertdobbelaere.github.io/sorting_networks.html#N25L131D13) in place of the 130-comparator, 15-layer sorter. The last 505 comparisons are identical in both networks. The total is $4 \times 131 + 505 = 1{,}029$.

## Circuit versions

Updates 1 and 2 were published on **December 24, 2026**. Each link pins the circuits, proofs and verification code to the same commit.

| Version | Commit | What changed |
|---|---|---|
| Update 3 | [December 26 results](networks/updates/2026-12-26/README.md) | Added 18 circuits; collected 25 non-dominated points across 21 widths. |
| Update 2 | [`5008daf`](https://github.com/gen740/sort/tree/5008daf8b9f3458ebbc4ce3ef3a9305645a21dd2/networks) | [Three further reductions](networks/README.md#three-further-reductions) at unchanged depths. The 524,288-input network now uses 43,850,445 comparators in 214 layers. |
| Update 1 | [`06b50b1`](https://github.com/gen740/sort/tree/06b50b1f7b63199bd0ff75e90ceb8ab43967d8e8/networks) | Added eight input sizes. The first 524,288-input network used 43,850,457 comparators in 214 layers. |
| Original | [`cc0af96`](https://github.com/gen740/sort/tree/cc0af965612c1688956d47c0bd573498fa4b2dc8) | Published the 100-input network with 1,025 comparators in 28 layers. |

## 28-layer construction

![Four 25-input sorters feed two grid mergers and a final 97-comparator join.](construction.svg)

## Circuit diagram

[![All 1,025 comparisons on 100 wires in 28 parallel layers.](network.svg)](https://raw.githubusercontent.com/gen740/sort/main/network.svg)

[Open the full-resolution SVG](https://raw.githubusercontent.com/gen740/sort/main/network.svg) to inspect individual wires. Read left to right. Each vertical line compares the two wires marked by dots. Other crossings have no effect. Each band is one parallel layer. The top row gives its layer number and the bottom row its comparator count. The four colors match the construction above.

## Reproduce and check

Run these commands in the repository root with Python 3.9 or later. All three scripts use only the standard library.

```sh
python3 -B reproduce.py | cmp - Sort_100_1025_28.json
python3 -B verify.py
python3 -B proof.py

python3 -B reproduce.py --depth 26 | cmp - Sort_100_1029_26.json
python3 -B verify.py --depth 26
python3 -B proof.py --depth 26
```

The default is 28 layers. In each group, the first command regenerates the JSON byte for byte. The second reads the published circuit directly and checks the construction, the bound on the final join, and every single deletion. The third checks the compressed proof independently of the decomposition. To generate the full SAT instance for an external solver, run `python3 -B proof.py --cnf > sort100.cnf`.

The JSON field `nw` lists pairs of zero-based wire indices in execution order. For each pair $(i,j)$ with $i<j$, write the minimum to $i$ and the maximum to $j$. Start all wire depths at zero. For each comparison, assign both wires one plus the larger of their previous depths. The maximum is 28 for 1,025 comparisons and 26 for 1,029.

## Construction

Start with four independent 25-input sorters. In each sorted column, split the zero-based ranks into even and odd positions. This produces a group $A$ of four columns of length 13 and a group $B$ of four columns of length 12. In each group, sort every row of four with five comparisons. Sorting the rows preserves column order because every order statistic is monotone in every argument.

The two resulting grids are sorted along both axes. Merge each grid into row-major order. In the 12-row grid, first group rows by their index modulo four. Each group is a three-row grid with a 12-comparator merger. The first comparator can run while the middle wires of the row sorters are still busy. Join these four groups with 85 comparisons.

| Part | Comparators in the 28-layer network |
| --- | ---: |
| Four 25-input sorters | 4 × 130 = 520 |
| Even ranks | 13 × 5 + 150 = 215 |
| Odd ranks | 12 × 5 + 4 × 12 + 85 = 193 |
| Final join | 48 + 48 + 1 = 97 |
| **Total** | **1,025** |

The 28-layer network uses the [25-input sorter from Bert Dobbelaere's table](https://bertdobbelaere.github.io/sorting_networks_extended.html#N25L130D15), the [13-row grid merger](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/M4_C4_13_150_8.json), and the 85-comparator join from [SortForge's 96-input network](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/Sort_96_959_28.json). The 12-comparator cell was selected using SAT with wire arrival constraints. The construction uses sorting-specific structure and public components.

## Correctness

Thresholding commutes with minimum and maximum. If an output contains an inversion, thresholding between the two unequal values leaves a binary inversion. It therefore suffices to check binary inputs.

**Finite verification.** In each 25-input sorter, the first 12 comparators are disjoint and leave one wire untouched. Their image is exactly $2 \cdot 3^{12}=1{,}062{,}882$ words. The verifier checks the remaining comparisons on each of these words for each column. It checks that the four columns partition the inputs. Each sorted column is determined by its zero count, so only $26^4=456{,}976$ tuples reach the remaining 505 comparators. The verifier checks every tuple, using a bit of a Python integer for each case.

**Whole-circuit certificate.** The SAT instance has 100 free input variables. Two new variables encode the AND and OR at each comparator. The final constraint requires at least one adjacent pair of outputs to be 1, 0. CaDiCaL 2.1.3 produced the original 28-layer certificate. [proof.py](proof.py) checks each LRAT certificate by reverse unit propagation, including the final empty clause.

| Layers | SAT variables | Clauses | Checked derivations |
|---:|---:|---:|---:|
| 28 | 2,249 | 6,448 | 50,779 |
| 26 | 2,257 | 6,472 | 50,693 |

## Why the final 97 comparisons suffice

Interleave the first 48 entries of $A$ and $B$, starting with $A$, and append the four remaining entries of $A$. For $i=0,\ldots,47$, compare $B_i$ with $A_{i+2}$. Then compare $B_i$ with $A_{i+1}$ for the same indices. Finally compare $A_{49}$ with $A_{50}$.

Suppose $B$ has $b$ zeros. Each column contributes either the same number of zeros to both groups or one extra to $A$. Hence $A$ has $b+d$ zeros for some $0\le d\le4$. If $b\le46$, the first $2b$ positions are zero. The other zeros occupy $A_b$ through $A_{b+d-1}$. For $d=0,1$ the word is sorted. For $d=2$ the second pass moves one zero. For $d=3,4$ the first pass moves one or two zeros respectively, completing the order. If $b=48$ the word is already sorted. For $b=47$ the only extra case is $d=4$, where there is no $B_{48}$. The last comparison fixes the inversion on wires 97 and 98.

## A matching lower bound for this join

Fix the prefix (928 comparisons for 28 layers or 932 for 26 layers) and the physical wire order. Allow any number of layers of ascending comparators. **Every correct completion needs at least 97 comparisons.**

For any $b$ from 0 to 47, choose four integers between 0 and 12 summing to $b$. Give column $j$ twice its chosen integer in zeros, plus one more zero in each of any $d$ columns. This realizes all cases below. Leading zeros and trailing ones cannot move under ascending comparisons. Write $p=2b+1$.

| Reachable case | Necessary comparison | Count |
| --- | --- | ---: |
| $d=2$, all 48 values of $b$ | The only disorder is `10` on $p,p+1$, forcing that pair. | 48 |
| $d=3$, $0\le b\le46$ | The active interval is `1010`. A zero must move from its right half to its left half. | 47 |
| $b=47,d=3$ | The active interval is `100` on wires 95–97. Wire 97 must receive a one. | 1 |
| $b=47,d=4$ | The active interval is `1000` on wires 95–98. Wire 98 must receive a one. | 1 |

In the second row each cut requires a left endpoint in $\{p,p+1\}$ and a right endpoint in $\{p+2,p+3\}$. The left endpoint sets are disjoint for distinct $b$. The only adjacent pair that crosses each cut starts at an even index, so none of the first row's odd-starting pairs can serve. Neither row reaches beyond wire 96. The last two requirements have distinct right endpoints. Thus these 97 sets of candidate comparisons are pairwise disjoint. The verifier checks the disjointness and reachability directly.

**Single deletions.** Each witness file in the table at the top gives one failing input for each comparator removed in isolation. Each line contains a zero-based comparator index and a hexadecimal word with wire 0 in the least significant bit. These witnesses and the fixed-prefix bound leave open the possibility of a smaller circuit with different wiring.

<details>
<summary>Notices for the reused SorterHunter and SortForge components</summary>

```text
MIT License

Copyright (c) 2017 bertdobbelaere
Copyright (c) 2026 totomanov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
