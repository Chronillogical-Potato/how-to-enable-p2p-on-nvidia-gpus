<a id="two-generations-rtx-2060--rtx-3060"></a>
# RTX 2060 + RTX 3060, two generations (works)

**In short:** an RTX 2060 and an RTX 3060 are cards of two generations, and CUDA does not pair those by itself. The
two routes around that ([mixed-generations.md](../docs/mixed-generations.md)) both ran as fast as P2P between two cards
of the same generation in these slots. Route 1 serves every CUDA program, as your normal user: NCCL's all-reduce
ran at 2.72 to 2.74 GB/s, against 1.83 to 1.92 GB/s through system RAM. Route 2 runs as root, and NCCL cannot use
it.

| | |
|---|---|
| Result | works (experimental) |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | RTX 2060 and RTX 3060 |
| Switches, splitters, cables | none |
| Machine | the test rig; the PCIe 3.0 x4 chipset slot sets the pace |
| Software | route 1: CUDA peer access through a patched copy of `libcuda`; route 2: I/O memory; PyTorch's NCCL 2.30.7, and NCCL 2.32.6 for `nccl-tests` |
| Who, when | my test rig, 2026-11-24 ([mixed-generations.md](../docs/mixed-generations.md), which has the machine's table) |

**Result:** both routes are as fast as P2P between two cards of the same generation in these slots
([benchmarks.md](../docs/benchmarks.md)): the PCIe 3.0 x4 chipset slot sets the pace. Copies and 4-byte copies are medians
of the same `p2p_iomem` runs for all three columns (route 1 timed with the copy from M2, as in
[mixed-generations.md](../docs/mixed-generations.md#m6-build-and-run)).

| | Through system RAM | Route 1 (CUDA peer access) | Route 2 (I/O memory) |
|---|---|---|---|
| Copy one way, 2060 -> 3060 / 3060 -> 2060 | 2.78 / 2.48 GB/s | 3.28 / 2.93 GB/s | 3.28 / 2.93 GB/s |
| Both ways at once | | 5.49 GB/s | 5.62 GB/s |
| 4-byte copy, 2060 -> 3060 / 3060 -> 2060 | 18.0 / 13.5 µs | 2.07 / 2.06 µs | 1.78 / 1.77 µs |
| NCCL all-reduce, 64 MiB (PyTorch's NCCL 2.30.7) | 1.83 GB/s | **2.72 GB/s** | not usable |
| NCCL all-reduce, 1 GiB (`nccl-tests`, NCCL 2.32.6) | 1.92 GB/s | **2.74 GB/s** | not usable |
| Runs as | | your normal user | root |
| Byte-exact checks | | 264 cases, 1.4 TiB | 62 GiB in 30 runs, both ways |
