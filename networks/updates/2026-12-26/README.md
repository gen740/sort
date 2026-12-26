# December 26, 2026: additional verified sorting networks

These are explicit size/depth upper bounds. No claim of minimum size, minimum depth, or priority over every other construction is made. The [current collection](../../README.md) retains incomparable size/depth trade-offs and preserves the December 24 circuits.

> I (gen740) used Astra 6.3 for this work. The work includes independent search experiments and problem-specific constructions; the results must not all be attributed to a single optimization engine.

## Small networks (35, 36, 49 inputs)

| Inputs | Cited prior circuit | New size/depth | Comparator reduction | Verification |
|---:|---:|---:|---:|---|
| 35 | 234/15 | 226/15 | 8 | [LRAT](small/proofs/Sort_35_226_15.lrat.gz) |
| 36 | 243/15 | 240/15 | 3 | [LRAT](small/proofs/Sort_36_240_15.lrat.gz) |
| 49 | 375/18 | 374/18 | 1 | [LRAT](small/proofs/Sort_49_374_18.lrat.gz) |

The 35- and 36-input baselines are from [Akiba, *Shallower sorting networks for 35, 36, 45, and 49 inputs*](https://hexagonmath.org/pdf/2612.05752v1#page=1) and its [public data](https://github.com/iwiwi/algorithm-proofs/tree/main/03-Shallower-sorting-networks-for-35-36-45-and-49-inputs). The 49-input baseline is [Brian Pursley's 375/18 network in Dobbelaere's catalog](https://bertdobbelaere.github.io/sorting_networks_extended.html#N49L375D18). These are fixed-depth comparisons; they are not unrestricted size records.

The 226/15 network was found in a separate Astra control experiment, using local mutations and counterexamples with the public 234/15 seed, without the Algobnn library. The 240/15 network was also obtained in that control experiment; the included circuit is the separately verified 240/15 from the simultaneous reconstruction experiment. The 374/18 network was found by a sorting-specific search followed by joint reconstruction of a 12-wire region, using decision diagrams for the allowed behaviour and SAT to choose a valid replacement. These facts do not establish that one optimizer is necessary or superior.

Replay all three whole-network proofs (Python standard library only), from the repository root:

```sh
python3 -B -S networks/updates/2026-12-26/small/verify.py
```

The verifier rebuilds the inversion CNF from the JSON comparators and checks every LRAT derivation, including the empty clause. By the zero-one principle, all binary inputs being sorted proves the sorting property for any totally ordered keys. The count and dependency depth are also recomputed. The two available dual certificates additionally establish a deletion-only bound for those fixed comparator sequences; they do not establish unrestricted optimality. The 35-input LRAT was generated separately using CaDiCaL 2.1.3.

## Compositional proofs

The 15 additional larger circuits are in [compositional/circuits](compositional/circuits/). They were reconstructed and checked from proven components, not validated only by random tests. Each XZ stream is a sequence of pairs of little-endian unsigned 32-bit wire indices, with the smaller key placed on the smaller index.

| Inputs | Compared size/depth | New size/depth |
|---:|---:|---:|
|112|1,197/31|1,193/31|
|192|2,527/40|2,527/37|
|200|2,698/40|2,696/39|
|208|2,820/42|2,815/40|
|240|3,379/42|3,375/40|
|761|16,046/59|16,045/62|
|768|16,163/60|16,161/62|
|1,024|23,035/61|23,031/57|
|1,536|39,651/69|39,639/75|
|2,048|55,917/75|55,911/72|
|3,072|95,171/91|95,145/91|
|3,072|95,171/91|95,153/86|
|4,096|133,111/86|133,099/83|
|262,144|19,616,363/192|19,615,339/190|
|524,288|43,850,445/214|43,848,909/212|

The comparison sources are [Akiba, *Smaller sorting networks for 23 input sizes*, Table 1](https://hexagonmath.org/pdf/2612.05751v1#page=2) and the [December 24 repository revision](https://github.com/gen740/sort/tree/5008daf8b9f3458ebbc4ce3ef3a9305645a21dd2/networks) for 761, 1,536, 4,096, 262,144 and 524,288 inputs. The 192- and 1,024-input depth targets also have earlier published constructions; the comparisons here concern explicit networks, not depth records.

Most improvements use problem-specific search. For 192 inputs, the two ends were reconstructed using a joint selection procedure, giving a 37-layer circuit without adding comparisons. Large constructions reuse improved child circuits and certified mergers. Their size improvements are not independent discoveries.

Replay the exact proofs and compare every comparator with the distributed files:

```sh
python3 -B -S networks/updates/2026-12-26/compositional/certify.py 112 192 1024
python3 -B -S networks/updates/2026-12-26/compositional/certify.py
```

The verifier certifies the original grid and line sorters using component LRAT proofs and exhaustive checks of the reachable sorted-row/column states. A replacement tail is checked on every relevant zero-one state; for the remaining inputs the tail already contains all zeros (or all ones in the reflected case), so replacement cannot change the result. Recursive embeddings check the wire mapping and use the periodic merge argument from the [original proof guide](../../PROOF.md). The verifier reconstructs the full comparator list, checks its length and dependency depth, and compares its bytes with the XZ stream. The largest proofs may take substantially longer to replay than the small examples.

[Recipes](compositional/recipes/) · [Public source components](compositional/sources/) · [Replay report](compositional/replay.json) · [Checksums](SHA256SUMS)

The reconstruction code relies on the earlier public proof components and retains the relevant historical reference implementation to avoid changing its meaning. See the upstream [Apache 2.0 license](compositional/reference/parts/LICENSE) and [third-party credits](compositional/reference/parts/THIRD_PARTY.md). The public source components are from the [revision linked by Akiba's paper](https://github.com/iwiwi/algorithm-proofs/tree/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes).
