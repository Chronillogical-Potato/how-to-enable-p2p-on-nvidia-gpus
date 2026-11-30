# Results per setup

The numbers behind [turing.md](../turing.md), [mixed-generations.md](../mixed-generations.md) and [three-cards.md](../three-cards.md).

## Turing pair: RTX 2060 + GTX 1650 SUPER

Same rig, same two slots as the RTX 3080 pair in [benchmarks.md](../benchmarks.md) (GPU0 in the B550 chipset slot, PCIe 3.0
x4, which caps every transfer; GPU1 in a CPU slot); every CUDA program ran with the shim.
Without P2P (through host RAM) -> **with P2P**:

| | Turing pair | RTX 3080 pair |
|---|---|---|
| Delay for one GPU to send a copy to the other, average of both directions | 29 -> **1.5 µs** | 19 -> 1.4 µs |
| Both GPUs sending to each other at the same time | 3.26 -> **5.49 GB/s** | 3.50 -> 5.46 GB/s |
| NCCL all_reduce (syncing a model split across both GPUs), 512 MiB | 1.89 -> **2.74 GB/s** | 1.85 -> 2.72 GB/s |
| NCCL all_gather (each GPU collects the other's data), 512 MiB | 1.53 -> **2.73 GB/s** | 1.56 -> 2.69 GB/s |
| NCCL send/recv, 512 MiB | 1.86 -> **2.49 GB/s** | 1.79 -> 2.72 GB/s |
| Errors in 1.3 TB of GPU-to-GPU test copies (two integrity runs) | **0** | 0 |

P2P on Turing is as fast as on the RTX 3080s here: GPU0's x4 chipset link sets the pace for both pairs. NCCL's
largest size is 512 MiB because of the 4 GB card. All numbers, how they were measured, and how repeatable they are:
[benchmarks.md](../benchmarks.md#turing-pair-rtx-2060--gtx-1650-super).

## What did not work, and why

All of these were tried on the test rig, so you do not have to:

| Tried | What happened |
|---|---|
| The resize tool alone | `resize failed (No space left on device)` for both cards: the GPUs' own USB-C functions sat in the windows. Fixed by T2. |
| The tool's layout module (`--layout dryrun`) | Plan only. It would refuse anyway: the chipset's USB and SATA controllers and the GPUs' USB-C functions already have drivers when it runs, and it never touches the boot VGA card. Upstream has not tested it on real switch hardware, and on this board it would hold the network card. |
| Arm `0x610`, then a warm reboot, hoping the firmware sizes the window | The firmware still assigned 256 MB. |
| Remove the whole chipset root port and rescan, with the BAR1 size set by hand | **Hard freeze**, power cycle needed; not even a software reboot timer fired. Do not. |
| Smaller windows | No help: the patch needs BAR1 at least as large as VRAM, and the firmware's 289 MB windows had no room above 256 MB anyway. |

The cmp50hx-unlock project solved the same window problem on TU102 cards differently, with the kernel options
`pci=realloc,hpmemsize=8G` plus a firmware or kernel ReBAR patch. Not tried here.

For experiments like these, arm the AMD chipset's hardware watchdog first, so a frozen machine resets itself
(runtime only, gone after a reboot):

```bash
sudo modprobe sp5100_tco
sudo mkdir -p /run/systemd/system.conf.d
printf '[Manager]\nRuntimeWatchdogSec=60s\n' | sudo tee /run/systemd/system.conf.d/90-watchdog.conf
sudo systemctl daemon-reexec
```

## Two generations: RTX 2060 + RTX 3060

Both routes are as fast as P2P between two cards of the same generation in these slots
([benchmarks.md](../benchmarks.md)): the PCIe 3.0 x4 chipset slot sets the pace. Copies and 4-byte copies are medians of
the same `p2p_iomem` runs for all three columns (route 1 timed with the copy from M2, as above).

| | Through host RAM | Route 1 (CUDA peer access) | Route 2 (I/O memory) |
|---|---|---|---|
| Copy one way, 2060 -> 3060 / 3060 -> 2060 | 2.78 / 2.48 GB/s | 3.28 / 2.93 GB/s | 3.28 / 2.93 GB/s |
| Both ways at once | | 5.49 GB/s | 5.62 GB/s |
| 4-byte copy, 2060 -> 3060 / 3060 -> 2060 | 18.0 / 13.5 µs | 2.07 / 2.06 µs | 1.78 / 1.77 µs |
| NCCL all-reduce, 64 MiB (PyTorch's NCCL 2.30.7) | 1.83 GB/s | **2.72 GB/s** | not usable |
| NCCL all-reduce, 1 GiB (`nccl-tests`, NCCL 2.32.6) | 1.92 GB/s | **2.74 GB/s** | not usable |
| Runs as | | your normal user | root |
| Byte-exact checks | | 264 cases, 1.4 TiB | 62 GiB in 30 runs, both ways |

## Three RTX 3090s

### Integrity test

`p2p-check.sh --integrity`, the build at `b70b69c`, all three pairs (264 cases each, both directions, 1.4 TiB
byte-exact each):

| Pair | Path | One way | Both ways at once | Result |
|---|---|---|---|---|
| GPU0 <-> GPU1 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.75 GB/s | **PASS** |
| GPU0 <-> GPU2 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.76 GB/s | **PASS** |
| GPU1 <-> GPU2 | CPU x8 <-> CPU x8 | 13.12 / 13.17 GB/s | 16.65 GB/s | **PASS** |

The kernel log had no `Xid`, `AER` or IOMMU lines. The chipset card's x4 link sets the pace for its two pairs.

### Peer memory, old and new build

[`tools/p2p_peermap`](../../tools/p2p_peermap.cu) turns on peer access between all three cards, then allocates the same
size on each card in turn, so each allocation is mapped into the other two. Then every card writes into the end of
every other card's allocation, and the owner checks it word by word:

```bash
nvcc -O2 -arch=native tools/p2p_peermap.cu -o tools/p2p_peermap -lnvidia-ml
```

```bash
./tools/p2p_peermap 20480
```

| MiB per card | Old build (`25c929e`) | New build (`b70b69c`) |
|---|---|---|
| 15000, 16000 | all three ok, data exact | |
| 16352 | all three ok, data exact | |
| 16400 | **GPU1: out of memory** (23.9 GB free) | all three ok, data exact |
| 17408, 20480 | **GPU1: out of memory** | all three ok, data exact |
| 22528, 23552 | | all three ok, data exact |

16352 MiB is exactly what the old check allowed: each card may map 32768 - 64 MiB of the other two cards together,
so 16352 MiB of each. With the new build each card can map the whole of the others' memory. Each card's BAR1 holds
its own allocation once, however many cards map it (`BAR1 used` 23.5 of 32 GiB per card at 23552 MiB), so 24 GB cards
with 32 GiB windows have room to spare. An outside report with three RTX 3090s on an EPYC 7302 got the same at
23552 MiB: all six peer writes right, `BAR1 used` 23555 of 32768 MiB on each card ([geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)).
