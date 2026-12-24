# Why the nine networks sort

The claim for each row in the [table](README.md) is an upper bound. We exhibit a specific comparator list, show that it sorts every input over a totally ordered set, and compute its depth. The [verifier](verify.py) reconstructs the lists from the components and edit positions and compares every decoded byte with the files in [circuits](circuits/).

For a short example, start with [4,096 inputs](#4096-inputs). The [100-input proof](../README.md) also stands on its own. For the other sizes, the proof below combines mathematical arguments and finite computations. Its main imported mathematical result is Lemma 5.1 of Takuya Akiba's [*Smaller sorting networks for 23 input sizes*, v1](https://hexagonmath.org/pdf/2612.05751v1), abbreviated **[A]** below. The [replay report](proofs/replay.json) gives the observed counts for the finite checks.

## 4096 inputs

Run `python3 -B -S networks/verify.py 4096` from the repository root.

Arrange the inputs in 256 rows and 16 columns. Sort the 16 columns using 3,625 comparators each, then the 256 rows using 60 each. The result is ordered along both axes. Merge the even and odd rows separately, then join them. In the notation of [A], this uses a two-way split at the last level, with two copies of the edited 2,048-wire merger.

| Step | Comparators |
|---|---:|
| Sort columns and rows | 16 × 3,625 + 256 × 60 = 73,360 |
| Merge two groups | 2 × 25,789 = 51,578 |
| Join with offsets 8, 4, 2 and 1 | 4 × 2,048 − 15 = 8,177 |
| Replace eight comparisons near the ends with four | −4 |
| **Total** | **133,111** |

Before the last replacement, the new split already saves four comparators relative to the 133,119 in [Table 1](https://hexagonmath.org/pdf/2612.05751v1#page=2). The remaining four come from the [conditional edit](#conditional-edits). At each end there are just 17 cases where the affected comparisons might matter. That count follows from the two-dimensional order forced by the earlier steps. Testing 17 arbitrary input vectors would give no such guarantee.

## Binary inputs and small sorters

Each comparator sends the minimum to the lower numbered wire and the maximum to the higher numbered wire. It preserves the multiset. A threshold map to bits commutes with both minimum and maximum. An adjacent output inversion would survive the map that sends all keys at most the smaller member of the inversion to zero and all other keys to one. It therefore suffices to rule out inversions on binary inputs.

The files `proofs/S*.lrat.gz` certify the complete 100-wire sorter and auxiliary sorters with 15, 16, 32, 41, 48, 64, 96 and 128 wires. For each list, [rup.py](rup.py) reconstructs the following formula.

1. Give each primary input its own variable. For each comparison allocate two new variables. Six clauses equate the outputs with the AND and OR of the input variables.
2. For each adjacent pair of final values, introduce a variable equivalent to the left value being 1 and the right value 0.
3. Require at least one such variable to be true.

A satisfying assignment would describe a counterexample. For each clause addition, the checker assumes the clause is false and follows the listed unit-propagation hints to a conflict. It requires a derivation of the empty clause. The small sorters are therefore valid on arbitrary inputs, including inputs produced by other parts of the construction.

## Sorted grids

On binary data, sorting each column puts its zeros at the top. Row zero counts consequently decrease weakly from top to bottom. Sorting the rows puts their zeros at the left without disturbing column order. The zero set is now a Young diagram. A merger only has to sort such diagrams.

Reflecting the wires and complementing all bits preserves this input class on a reversible layout. Replace every pair $(a,b)$ by $(N-1-b,N-1-a)$ in its original time order. The resulting comparator network sorts the reflected and complemented inputs. Since both outputs are sorted and preserve the multiset, a reflected sorter for the same input class is interchangeable with the original.

### Base mergers

For the 12 × 16 and 16 × 16 bases, divide the grid into four classes according to row and column parity. Each is again a diagram. The verifier checks both orientations of the 6 × 8 and 8 × 8 mergers on all 3,003 and 12,870 diagrams respectively.

Once a class is sorted, its zero count determines all its bits. The function `joint` enumerates the possible quadruples of counts. Starting above the grid with a length bound of 16, extend the diagram by a row of every length from zero through the current bound. Add its contributions to the four counts and use its length as the new bound. Prefixes with the same bound and counts have identical possible continuations. By induction this enumerates precisely the required count tuples. The checker runs J6 on all 12,495 tuples and J8 on all 24,968 tuples.

The 16 × 16 merger then undergoes a [terminal edit](#terminal-edits) of width 37. To use it in a square recursion, label its physical wires by row-major cell numbers and propagate labels through the comparators, emitting the two incoming labels in increasing order at every step. The final label order is checked to be the identity. For the tall 12-row constructions, `narrow` moves complete 6 × 8 blocks across disjoint gates and reflects selected blocks. It checks the block identities and rejects any move across a dependency.

## Merging by row residues

Divide the rows by their residues modulo $g$, where $g$ is 2 or 4. Merging each subdiagram gives $g$ sorted lists. In each original column, the prefix of zeros contributes either the same number to all residue classes or one extra to an initial segment of classes. Thus the counts in the lists are nonincreasing and their maximum difference is at most the number of columns.

The function `period` uses the periodic construction of [A], §4. Suppose the count difference is bounded by $b$. Deleting common all-zero rows and trailing all-one rows leaves at most $b$ rows. The periodic comparisons translate along the rows and cannot change the common extreme rows. The remaining small cases, padded with ones as needed, can be exhausted. The checker runs all 6 cases for two lists with bound 2, and all 15 and 70 cases for four lists with bounds 2 and 4.

For a bound $bs$, separate each list by index modulo $s$. In each residue the counts are still nonincreasing and the bound is at most $b$. Apply the small construction at stride $s$. The total zero counts of consecutive residue groups decrease weakly and their maximum difference is at most $g$. Distributing those zeros in sorted order within each residue therefore restores sorted lists whose counts differ by at most $s$. Continue to stride one. The final interleaving is sorted.

## Terminal edits

Extract a final circuit confined to the first $w$ wires by commuting comparisons only past disjoint comparisons. Suppose a correct original merger sees at least $w$ zeros. Its first $w$ outputs must be zero, so by conservation its extracted circuit already receives only zeros. Any replacement on these wires leaves them unchanged. All remaining cases can be checked by enumerating every diagram of area less than $w$. Reflection and complementation handle the high end. The two windows are disjoint. This is the argument of [A], Lemma 3.1.

For small mergers, `check_ends` verifies the identical interior and compares both end lists on the corresponding diagram projections. For larger mergers, `replace_stream` delays comparisons confined to either end. Before emitting an exterior comparison it flushes all pending ancestors of its inputs. What remains at the end is a pair of terminal circuits. The checker replaces these and tests the resulting full merger on every small diagram at each end. Width 33 requires 43,820 cases per end on the large square-based rectangles. This check is performed on the destination network even when a replacement came from a different size.

## Square recursion

Split a square of side $2d$ by the two coordinate parities and sort each smaller square by induction. Write $z_0, z_1, z_2, z_3$ for the resulting zero counts in row-parity-major order and let $\Delta=z_0-z_1-z_2+z_3$. The checker uses the packet schedule in [A], §5, treating consecutive wires as a pair.

The mathematical input here is [Lemma 5.1 and its proof](https://hexagonmath.org/pdf/2612.05751v1#page=10). For each spacing $s$, both lanes within each residue group are sorted. At spacing one, any exception to the balance needed for a sorted interleaving would imply $|\Delta|\le |P|-1$, but $P=\Delta$ at this spacing. This rules out both exceptions. The function `packets` implements the lemma's spacing, parity and omission rules. This step relies on the cited lemma.

For the 24-wire replacement in §5.3, the projected bits after spacing eight are all zero when $z_0\ge 32$. Otherwise enumerate $0\le z_3\le z_1,z_2\le z_0<32$ with $\binom{|\Delta|}{2}\le z_3$. Applying the projection in §5.3 to the 39,036 qualifying quadruples gives 237 distinct words, including the zero word. The checker confirms that each old 40-comparator end can be moved without crossing a dependency, then compares all 24 outputs with those of the 36-comparator replacement for all 237 words, separately at each end.

At side 32, the four children and join use 11,263 comparisons before a further terminal edit of width 33. For larger sides, independent child lists may be interleaved because the relative order on each wire is preserved.

## Conditional edits

In the affected layouts, wire 1 is the first cell of the second row. It can only receive a minimum. Its opposite, wire $N-2$, can only receive a maximum. The verifier checks the port directions. The edit schedule in [edits.json](parts/edits.json) replaces comparisons on these two wires and preserves the order of all others. Each entry gives a zero-based insertion position in the merger entering that edit pass and a partner wire. For the high end, the partner is counted from the opposite end.

- If wire 1 starts at zero and wire $N-2$ at one, every affected comparison is an identity operation throughout the merger.
- If wire 1 starts at one, the diagram has no zeros below the first row. For $m$ columns, only the $m+1$ possible zero counts in that row remain.
- If wire $N-2$ starts at zero, reflect and complement to get the same argument at the other end.

The checker runs the actual merger containing both edits on every case in the last two branches. These branches and the identity case cover all possible inputs. They are also used for a preliminary change inside the 1,536-input construction.

### The third row

For the 16,384- and 262,144-input mergers, apply a second pass to the result of the wire 1 edit. Here $N=4m^2$ and the first three rows occupy wires $4j$, $4j+1$ and $4j+2$ for $0 \le j < m$. The entries marked `row3` in [edits.json](parts/edits.json) replace the comparisons on wires $2$ and $N-3$. The verifier checks that wire $2$ only receives minima and wire $N-3$ only receives maxima, both before and after the edit.

If these wires start at zero and one respectively, every removed or inserted comparator acts as the identity. The other comparisons retain their order, so the output agrees with the already verified merger.

If wire $2$ starts at one, the first cell of the third row is one. Row and column order force every cell from the third row onward to be one. The zeros occupy prefixes of the first two rows, of lengths $a$ and $b$ with $0 \le b \le a \le m$. This gives exactly $(m+1)(m+2)/2$ diagrams. The verifier runs the revised merger on all of them and checks that every output is sorted. If wire $N-3$ starts at zero, reflection and complementation give the same test on the reflected merger. This covers every remaining input.

For $m=64$ the checker tests 2,145 diagrams per end, replacing ten comparisons with eight. For $m=256$ it tests 33,153 per end, replacing fourteen comparisons with eight. The 524,288-input construction interleaves two copies of the latter merger, one reflected. Its outer edit uses insertion positions in this revised stream. The verifier rechecks that edit after the join, so the two copies together save twelve comparisons.

## How the pieces fit

| Inputs | Construction and checks |
|---:|---|
| 100 | Check the complete list with LRAT. See also the [separate direct proof](../README.md). |
| 761 | Start with 48 × 16. Fill the bottom seven cells of the last column with sentinels larger than every key. Use fifteen 48-input sorters, one 41-input sorter, forty-one 16-input sorters and seven 15-input sorters. Remove the 24 merger comparisons that see a sentinel. |
| 1,536 | Use 96 × 16, built from the 12 × 16 base by four-way and two-way splits. Check reflected blocks, terminal edits and 17 conditional cases per end. The 96-input sorter has 959 comparisons in 25 layers. |
| 4,096 | Use 256 × 16 with two 2,048-wire mergers and 17 conditional cases per end. |
| 16,384 | Use 256 × 64, four children of side 64, the 33-wire terminal edit and two conditional checks of 65 and 2,145 cases per end. |
| 32,768 | Use 256 × 128, two children of side 128, the 33-wire terminal edit and 129 conditional cases per end. |
| 131,072 | Use 512 × 256 and two children of side 256. Skip the final 33-wire replacement and check 257 conditional cases per end. |
| 262,144 | Use 1,024 × 256 and four children of side 256. Apply the terminal replacement and check 257 then 33,153 conditional cases per end. |
| 524,288 | Use 2,048 × 256 and two copies of the preceding merger, reflecting the even copy. Join the two groups and check 257 conditional cases per end. |

In the 761-input construction, a real key paired with a sentinel has a known route. At a comparison of two real keys the verifier emits the two live labels in increasing order and follows the smaller label through the minimum port. It checks that the real labels finish in identity order followed by the seven sentinels. This accounts for every output wire.

## Connection to the published files

[verify.py](verify.py) assembles the proven components from [blocks.json](parts/blocks.json) and the edits. As it streams the result, it checks endpoint legality and exact byte equality with the decoded comparator lists, including the end of each file. All wires start at time zero. Each comparison sets both wire times to one plus the larger previous time. This is the earliest layer respecting both dependencies. The largest resulting time is the depth reported in the [table](README.md).

The LRAT checks, finite input counts, decoded SHA-256 digests and depths appear in the [replay report](proofs/replay.json). The proof for each large network combines those checks with the arguments above. It does not require enumerating all binary inputs of that network.
