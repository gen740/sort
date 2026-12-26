# Third-party material

The small components and comparator lists draw on [Bert Dobbelaere's SorterHunter tables](https://github.com/bertdobbelaere/SorterHunter/blob/9b1b79ba22746e79b4d3b95e0f0df19e3431f264/sorting_networks_extended.html), [Anton Totomanov's SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) and [Syed Ahsan Ghaffar's Young Merge v1.0.0](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/sorting/README.md). In particular, the two prior components, the 96-input list and the parity joins use SortForge material. The 8 × 8 and 16 × 16 mergers and the 24-wire patch use Young Merge material. The new 128-input sorter retains the line sorters and most of the merger of the [Young Merge reference](https://github.com/iwiwi/algorithm-proofs/blob/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes/networks/reference/Sort_128_1405_29.json). It replaces both terminal blocks. Other changes include new group mergers, specialized joins, different rectangle dimensions and terminal replacements. See the paper for the exact decompositions.

The account of packet merging in Section 5 adapts the [packet proof](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/series/PROOF.md) and [finite argument](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/series/FINITE.md) of Syed Ahsan Ghaffar, *Young Merge* v1.0.0, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The presentation and finite check are revised, and the new square edit is added. The software and computational files of Young Merge have separate [terms](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/LICENSE.md). The following MIT notices for Young Merge, SortForge and SorterHunter are preserved from the [upstream licenses](https://github.com/Syed-ghaffar/young-merge/tree/49c62d67e1736aeb998a0eb6917d4d989a1a2550/licenses).

## Young-Merge-MIT

```text
MIT License

Copyright (c) 2026 Syed Ahsan Ghaffar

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

## SortForge

```text
MIT License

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

## SorterHunter

```text
MIT License

Copyright (c) 2017 bertdobbelaere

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
