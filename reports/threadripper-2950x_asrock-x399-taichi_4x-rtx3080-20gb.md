# Four RTX 3080 20GB on an ASRock X399 Taichi, Threadripper 2950X (works)

**In short:** four memory-modded RTX 3080 20GB blower cards on a two-die Threadripper. The two pairs that were checked
passed the [integrity test](../docs/glossary.md#integrity-test) at 6.6 GB/s each way and 12.85 GB/s both ways at once.
`nvidia-smi` offered P2P on all six pairs; the four pairs across the two groups were not data-checked.

| | |
|---|---|
| Result | works (two of six pairs checked) |
| CPU | AMD Ryzen Threadripper 2950X (one socket, two dies) |
| Board | ASRock X399 Taichi (AMD X399), BIOS P4.03 |
| Cards | 4x RTX 3080 20GB, memory-modded (`10de:2206`, vBIOS 94.02.27.00.14), PCIe 3.0: two at x8 and two at x16; BAR1 32768 MiB each from geforce-bar1-resize |
| Switches, splitters, cables | none |
| Software | kernel 6.12.115; the original patch's driver 615.71.09 (`.run` installer with DKMS); the workload in Docker |
| Who, when | [RENOxDECEPTION](https://github.com/RENOxDECEPTION), [geforce-dynbar1-p2p#3](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/3) (the original repository of the patch), 2026-11-09, with the [full reports](https://gist.github.com/RENOxDECEPTION/3cfb988d4b62787396d4145a2bd8952c); not reproduced here |

**Result:** both checked pairs `ALL PASS`, 264 cases each, 1403.6 GiB; each 6.60 / 6.59 GB/s one way, 12.85 GB/s both
ways at once. `topo -p2p r` and `-p2p w` `OK` on all six pairs.

**On the way:** the box ran stock 615.78.08 before; it went down to 615.71.09, the version the patch needs.

**Not tested:** the four cross pairs; programs with and without P2P.
