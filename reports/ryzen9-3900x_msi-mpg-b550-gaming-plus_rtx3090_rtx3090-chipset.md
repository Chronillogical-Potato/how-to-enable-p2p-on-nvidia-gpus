# Two RTX 3090s on an MSI MPG B550 GAMING PLUS, one in the chipset slot (works)

**In short:** the machine this guide was written on. Two RTX 3090s, one of them in the board's slow chipset slot.
P2P passed the [integrity test](../docs/glossary.md#integrity-test), which compares every byte that crosses, and
everything that moves data both ways between the cards got 46 to 74 % faster. The start of a copy went from about
19 µs to 1-2 µs. The chipset slot's PCIe 3.0 x4 link caps every speed here. The whole procedure was also run once more
by a fresh agent on a freshly installed Ubuntu, with only this repository to go by.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | GPU0: ASUS RTX 3090 24 GB (`10de:2204`, subsystem `1043:87b5`), the B550 [chipset slot](../docs/glossary.md#cpu-slot-cpu-lanes-chipset-slot), PCIe 3.0 x4, BAR1 32 GiB from [Resizable BAR](../docs/glossary.md#resizable-bar-above-4g-decoding) |
| | GPU1: the same model, the CPU slot, PCIe 4.0 x16, BAR1 32 GiB; `nvidia-smi topo -m`: `PHB` |
| Switches, splitters, cables | none |
| Software | Ubuntu 26.04.1, kernel 7.0.0-44; Ubuntu's `nvidia-driver-615-open` 615.71.09 and this guide's patched build of it; CUDA 13.5; `iommu=pt` |
| Who, when | my test rig, 2026-11-22 and 2026-11-23 ([the session log](../docs/results/test-rig-session.md)) |

**Result.** P2P off (through system RAM) against P2P on, NVIDIA's own tools and NCCL
([benchmarks.md](../docs/benchmarks.md)):

| | P2P off | P2P on |
|---|---|---|
| Start of a copy, GPU0 -> GPU1 / GPU1 -> GPU0 | 18.2 / 19.6 µs | **1.90 / 1.06 µs** |
| Copy one way | 2.80 / 2.47 GB/s | 3.27 / 2.96 GB/s |
| Both ways at once | 3.49 GB/s | **5.52 GB/s** |
| NCCL all-reduce, 1 GiB | 1.88 GB/s | **2.75 GB/s** |
| NCCL all-gather / reduce-scatter, 1 GiB | 1.61 / 1.60 GB/s | **2.74 / 2.72 GB/s** |
| NCCL all-reduce, 8 KiB / 512 KiB | 19.5 / 320 µs | **14.6 / 214 µs** |
| Integrity test, 264 cases, 1.4 TiB | | **ALL PASS** (3.27 / 2.96 / 5.53 GB/s) |

- Tiny NCCL messages (8-512 bytes) took 10-12 µs either way: NCCL's own overhead.
- The boot install (step 16) loaded the patched driver at every boot, over two reboots, with Ubuntu's default udev
  rules and `nvidia-persistenced`.
- The blind run on a fresh install: steps 1-16 by a new agent, every deviation logged. Steps 6 and 16 failed and step
  11c printed something else than the page said; all three are fixed in the procedure since
  ([the log](../docs/results/test-rig-session.md#blind-run-on-a-fresh-ubuntu-26041-install-2026-11-23)).

**On the way:** the driver kept reloading every few seconds after the first swap, about 1000 times in an hour: Ubuntu's
udev rules unloaded the patched driver and loaded the stock one again. Procedure step 12 exists because of it
([troubleshooting](../docs/troubleshooting.md#the-driver-keeps-reloading-every-few-seconds)).

**Not tested:** driver 620.73.04, which the procedure installs now, on this pair (it ran on three RTX 3090s on
[another machine](ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md)); both cards on CPU lanes
(this board has one CPU slot for a graphics card).
