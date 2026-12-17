# Three RTX A2000 12GB on an Intel Z390, two of them behind the chipset (works with limits)

**In short:** three RTX A2000 cards, one in the CPU slot and two behind the Z390 chipset. NVIDIA's own driver offers
P2P on these cards with no patch, and `nvidia-smi topo -p2p r` said `OK` for every pair. Every pair with the CPU-slot
card was byte-exact. Between the two chipset cards **every write was lost**, with no error at all: llama.cpp across
them printed only zeros. Two cards behind one Intel chipset cannot exchange data this way.

| | |
|---|---|
| Result | works with limits: only the pairs with the CPU-slot card |
| CPU | Intel Core i3-9100F |
| Board | an Intel Z390 board (model not reported) |
| Cards | 3x RTX A2000 12GB (Ampere): one on the CPU's x16 root port; two on Z390 chipset root ports, one in an x4 slot, one on an x1 riser |
| Switches, splitters, cables | an x1 riser for one chipset card |
| Software | Linux 6.8, NVIDIA's stock driver 580.178.04 (no patch: P2P is on by default on these professional cards); IOMMU off |
| Who, when | [Cavemanmining](https://github.com/Cavemanmining), [issue 5](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/5), 2026-11-27, with a [write-up and the data checker](https://gist.github.com/Cavemanmining/f8b12d6ab30dfa992309bfed3b661db2); not reproduced here |

**Result.**

- Every pair that includes the CPU-slot card: byte-exact (103 GiB checked).
- The two chipset cards: 100 % of writes never arrived, from the copy engines and from kernel stores, at every size
  from 4 KiB to 1 GiB, both directions. No `Xid`, `NVRM`, `AER` or `DMAR` line. `p2pBandwidthLatencyTest` showed only
  a "latency" of about 49 ms for that pair. llama.cpp with `GGML_CUDA_P2P=1` across those two cards printed
  `0000000...` with no error.

**On the way:** nothing pointed at the problem except the data check: `OK` from `nvidia-smi` is not proof
([compatibility](../docs/compatibility.md#ok-is-not-proof)). This is not the IOMMU problem of the reporter's
[Tesla P40 report](2x-xeon_x99_4x-tesla-p40.md): the IOMMU was already off.

**Not tested:** this guide's patched driver (not needed for these cards); a program between the CPU-slot card and one
chipset card.
