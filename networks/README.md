# Sorting networks: current collection and earlier archive

**December 26, 2026 update.** The table below collects the non-dominated size/depth points among the verified circuits in this repository, including 18 new circuits across 17 sizes. In particular, 35, 36 and 49 inputs have improvements at the cited shallow depths; larger sizes have additional constructions up to 524,288 inputs. A point is omitted only when another circuit in this collection is no larger and no deeper, and improves at least one metric. The earlier files and proofs are retained. This is a collection of explicit upper bounds, not a claim of global optimality or priority.

[Machine-readable best points (CSV)](best.csv) · [New circuits and proof instructions](updates/2026-12-26/README.md) · [December 24 archive](#december-24-archive)

| Inputs | Comparators | Layers | Circuit | Verification | Added |
|---:|---:|---:|---|---|---|
| 35 | 226 | 15 | [download](updates/2026-12-26/small/networks/Sort_35_226_15.json) | [proof](updates/2026-12-26/small/proofs/Sort_35_226_15.lrat.gz) | New |
| 36 | 240 | 15 | [download](updates/2026-12-26/small/networks/Sort_36_240_15.json) | [proof](updates/2026-12-26/small/proofs/Sort_36_240_15.lrat.gz) | New |
| 49 | 374 | 18 | [download](updates/2026-12-26/small/networks/Sort_49_374_18.json) | [proof](updates/2026-12-26/small/proofs/Sort_49_374_18.lrat.gz) | New |
| 100 | 1,025 | 28 | [download](circuits/Sort_100_1025_28.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 100 | 1,029 | 26 | [download](../Sort_100_1029_26.json) | [proof](../Sort_100_1029_26.lrat.gz) | Dec 24 |
| 112 | 1,193 | 31 | [download](updates/2026-12-26/compositional/circuits/Sort_112_1193_31.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 192 | 2,527 | 37 | [download](updates/2026-12-26/compositional/circuits/Sort_192_2527_37.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 200 | 2,696 | 39 | [download](updates/2026-12-26/compositional/circuits/Sort_200_2696_39.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 208 | 2,815 | 40 | [download](updates/2026-12-26/compositional/circuits/Sort_208_2815_40.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 240 | 3,375 | 40 | [download](updates/2026-12-26/compositional/circuits/Sort_240_3375_40.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 761 | 16,045 | 62 | [download](updates/2026-12-26/compositional/circuits/Sort_761_16045_62.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 761 | 16,046 | 59 | [download](circuits/Sort_761_16046_59.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 768 | 16,161 | 62 | [download](updates/2026-12-26/compositional/circuits/Sort_768_16161_62.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 1,024 | 23,031 | 57 | [download](updates/2026-12-26/compositional/circuits/Sort_1024_23031_57.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 1,536 | 39,639 | 75 | [download](updates/2026-12-26/compositional/circuits/Sort_1536_39639_75.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 1,536 | 39,651 | 69 | [download](circuits/Sort_1536_39651_69.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 2,048 | 55,911 | 72 | [download](updates/2026-12-26/compositional/circuits/Sort_2048_55911_72.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 3,072 | 95,145 | 91 | [download](updates/2026-12-26/compositional/circuits/Sort_3072_95145_91.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 3,072 | 95,153 | 86 | [download](updates/2026-12-26/compositional/circuits/Sort_3072_95153_86.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 4,096 | 133,099 | 83 | [download](updates/2026-12-26/compositional/circuits/Sort_4096_133099_83.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 16,384 | 731,727 | 119 | [download](circuits/Sort_16384_731727_119.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 32,768 | 1,683,911 | 136 | [download](circuits/Sort_32768_1683911_136.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 131,072 | 8,715,143 | 165 | [download](circuits/Sort_131072_8715143_165.u32le.xz) | [proof](PROOF.md) | Dec 24 |
| 262,144 | 19,615,339 | 190 | [download](updates/2026-12-26/compositional/circuits/Sort_262144_19615339_190.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |
| 524,288 | 43,848,909 | 212 | [download](updates/2026-12-26/compositional/circuits/Sort_524288_43848909_212.u32le.xz) | [proof](updates/2026-12-26/README.md#compositional-proofs) | New |

A smaller comparator count and a smaller depth are separate objectives, so the 100-, 761-, 1,536- and 3,072-input trade-offs are retained. Circuit counts and depths do not imply a particular CPU speedup.

## December 24 archive

This collection adds eight networks to the [original 100-input example](../README.md). Each row below uses fewer comparators and has equal or lower depth than the **This work** columns of [Takuya Akiba, *Smaller sorting networks for 23 input sizes*, Table 1, v1 (22 December 2026)](https://hexagonmath.org/pdf/2612.05751v1#page=2). The table covers the nine improved sizes out of the paper's 23. It makes no claim of optimality or priority over other work.

> [!NOTE]
> I (gen740) used Astra 6.3 for this work. I have not yet reviewed every part of the circuits, code, and proofs myself. Independent checks and reports of earlier or smaller constructions are welcome.

[Proof and worked example](PROOF.md) · [Complete comparator lists](circuits/) · [Replay report](proofs/replay.json) · [Checksums](SHA256SUMS)

| Inputs and circuit | Paper size | New size | Saved | Paper depth | New depth |
|---:|---:|---:|---:|---:|---:|
| [100](circuits/Sort_100_1025_28.u32le.xz) | 1,031 | **1,025** | 6 | 32 | 28 |
| [761](circuits/Sort_761_16046_59.u32le.xz) | 16,052 | **16,046** | 6 | 60 | 59 |
| [1,536](circuits/Sort_1536_39651_69.u32le.xz) | 39,653 | **39,651** | 2 | 73 | 69 |
| [4,096](circuits/Sort_4096_133111_86.u32le.xz) | 133,119 | **133,111** | 8 | 90 | 86 |
| [16,384](circuits/Sort_16384_731727_119.u32le.xz) | 731,731 | **731,727** | 4 | 119 | 119 |
| [32,768](circuits/Sort_32768_1683911_136.u32le.xz) | 1,683,915 | **1,683,911** | 4 | 138 | 136 |
| [131,072](circuits/Sort_131072_8715143_165.u32le.xz) | 8,715,151 | **8,715,143** | 8 | 165 | 165 |
| [262,144](circuits/Sort_262144_19616363_192.u32le.xz) | 19,616,373 | **19,616,363** | 10 | 193 | 192 |
| [524,288](circuits/Sort_524288_43850445_214.u32le.xz) | 43,850,475 | **43,850,445** | 30 | 215 | 214 |

Size counts compare-exchange operations. Depth counts parallel layers respecting the order on each wire. These are circuit metrics. Execution time also depends on the machine and implementation.

## Three further reductions

**December 24, 2026.** Three of the nine networks now use fewer comparators at the same depths. The column links open each version with its matching proofs and verification code. See [all circuit versions](../README.md#circuit-versions).

| Inputs | Update 1 · [`06b50b1`](https://github.com/gen740/sort/tree/06b50b1f7b63199bd0ff75e90ceb8ab43967d8e8/networks) | Update 2 · [`5008daf`](https://github.com/gen740/sort/tree/5008daf8b9f3458ebbc4ce3ef3a9305645a21dd2/networks) | Further savings | Depth |
|---:|---:|---:|---:|---:|
| 16,384 | 731,729 | 731,727 | 2 | 119 |
| 262,144 | 19,616,369 | 19,616,363 | 6 | 192 |
| 524,288 | 43,850,457 | 43,850,445 | 12 | 214 |

The [revised merger](PROOF.md#the-third-row) saves six comparators at 262,144 inputs. The largest network uses it twice, once reflected, so the saving doubles.

## Verify the results

Run these commands from the **repository root** with Python 3.10 or later, including the standard `lzma` and `gzip` modules. No solver, network access, or package installation is needed.

```sh
# Start with the 4,096-input example.
python3 -B -S networks/verify.py 4096

# Replay all nine proofs and compare every pair with the saved files.
python3 -B -S networks/verify.py
```

A successful run prints a `PASS` line for each requested size, including the number of comparators, depth and SHA-256 of the decoded stream. The verifier reconstructs the networks from [components](parts/blocks.json) and [edits](parts/edits.json) and compares all 74,787,422 pairs in order. It checks the end of each file as well. It does not read the recorded pass results.

The 100-input case has a [standalone LRAT proof](proofs/S100.lrat.gz). The eight larger networks have **compositional proofs**. They use checked LRAT proofs for smaller sorters, exhaustive checks of restricted inputs, and mathematical arguments including [the paper's packet lemma](https://hexagonmath.org/pdf/2612.05751v1#page=10). The [proof guide](PROOF.md) explains which step establishes each claim.

To regenerate the networks without reading the compressed comparator lists, choose an output directory that does not yet exist. To repeat the recorded verification and check the distributed files, run the other two commands separately.

```sh
python3 -B -S networks/verify.py --rebuild rebuilt
python3 -B -S networks/verify.py --json | cmp - networks/proofs/replay.json
(cd networks && shasum -a 256 -c SHA256SUMS)
```

## Read a network

The filename `Sort_N_L_D.u32le.xz` gives the width, size and depth. Each XZ stream expands to exactly `8 * L` bytes. There is no header. Each record consists of two zero-based unsigned 32-bit little-endian wire indices. Put the smaller key on the first wire and the larger key on the second. The largest stream expands to 350,803,560 bytes. The example below processes one chunk at a time.

```python
import lzma
import struct

def apply_network(path, keys):
    with lzma.open(path, "rb") as stream:
        while chunk := stream.read(8 * 65536):
            for a, b in struct.iter_unpack("<II", chunk):
                if keys[a] > keys[b]:
                    keys[a], keys[b] = keys[b], keys[a]

data = list(range(4096, 0, -1))
apply_network("networks/circuits/Sort_4096_133111_86.u32le.xz", data)
assert data == list(range(1, 4097))
```

The 100-input stream contains the same pairs in the same order as the [original JSON](../Sort_100_1025_28.json). The original [diagram](../network.svg), [construction](../reproduce.py) and [direct verifier](../verify.py) remain available.

## Sources and scope

The constructions use sorting-specific structure, including sorted grids and reflected subcircuits. This archive contains the circuits, proof data and deterministic reconstruction. It does not reproduce the search that found the edits.

- We adapted components, constructions and verification arguments from [Akiba's source at the revision linked by v1](https://github.com/iwiwi/algorithm-proofs/tree/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes). The 761-input circuit uses the [41-input network](https://bertdobbelaere.github.io/sorting_networks_extended.html#N41L281D18) from Bert Dobbelaere's tables. The [proof guide](PROOF.md) describes changes to the component wiring, decomposition and end circuits.
- The 100-input proof is identical to the one at the repository root. CaDiCaL 2.1.3 produced the other LRAT files. [rup.py](rup.py) checks their positive-hint derivations directly.
- See the [upstream Apache 2.0 license](parts/LICENSE) and [third-party credits and license notices](parts/THIRD_PARTY.md) for Young Merge, SortForge and SorterHunter.
