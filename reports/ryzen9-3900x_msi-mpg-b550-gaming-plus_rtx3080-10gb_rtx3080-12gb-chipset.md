# RTX 3080 12 GB + RTX 3080 10 GB on an MSI MPG B550 GAMING PLUS, one in the chipset slot (works)

**In short:** two different RTX 3080s, a 12 GB and a 10 GB card, swapped in for the two RTX 3090s in the same slots,
with nothing rebuilt or reconfigured. P2P came on at boot, the [integrity test](../docs/glossary.md#integrity-test)
passed twice, and every number matched the RTX 3090 pair within a few percent: in these slots the chipset slot's
PCIe 3.0 x4 link sets the pace, not the card. A mixed 10 GB + 12 GB pair works.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | GPU0: Zotac RTX 3080 12 GB (`10de:220a`, GA102), the B550 [chipset slot](../docs/glossary.md#cpu-slot-cpu-lanes-chipset-slot), PCIe 3.0 x4, BAR1 16 GiB from [Resizable BAR](../docs/glossary.md#resizable-bar-above-4g-decoding) |
| | GPU1: Zotac RTX 3080 10 GB (`10de:2206`, GA102), the CPU slot, PCIe 4.0 x16, BAR1 16 GiB |
| Switches, splitters, cables | none |
| Software | Ubuntu 26.04.1, kernel 7.0.0-44; this guide's patched driver 615.71.09, the boot install made for the RTX 3090s; CUDA 13.5 |
| Who, when | my test rig, 2026-11-23 ([the session log](../docs/results/test-rig-session.md#rtx-3080-pair-2026-11-23)) |

**Result.** P2P off against on ([benchmarks.md](../docs/benchmarks.md)):

| | P2P off | P2P on |
|---|---|---|
| Start of a copy, GPU0 -> GPU1 / GPU1 -> GPU0 | 18.4 / 19.5 µs | **1.79 / 1.00 µs** |
| Copy one way | 2.80 / 2.48 GB/s | 3.28 / 2.91 GB/s |
| Both ways at once | 3.50 GB/s | **5.46 GB/s** |
| NCCL all-reduce, 1 GiB | 1.85 GB/s | **2.72 GB/s** |
| NCCL all-gather / reduce-scatter, 1 GiB | 1.57 / 1.55 GB/s | **2.71 / 2.69 GB/s** |
| Integrity test, 264 cases, 1.4 TiB | | **ALL PASS**, twice (3.27 / 2.91 / 5.46 GB/s, 10.4 minutes) |

- `nvidia-smi topo -p2p r` said `OK` straight away, with one driver load at boot.
- A second full round of every benchmark matched the first: bandwidth within 2 %, latency within 3.5 %.

**On the way:** nothing.

**Not tested:** programs (llama.cpp, vLLM) on this pair; driver 620.73.04.
