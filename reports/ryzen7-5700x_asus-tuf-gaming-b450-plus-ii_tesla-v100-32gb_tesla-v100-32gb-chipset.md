<a id="volta-two-tesla-v100s"></a>
# Two Tesla V100s on a B450 board: data lost until the IOMMU was in passthrough mode (works)

**In short:** two Tesla V100s get P2P from NVIDIA's own driver with no patch. In Ubuntu's default IOMMU mode the
copies "finished" while the data never arrived, with no error from the driver or from CUDA. With `iommu=pt` every
byte arrived. With any two cards on driver 580, set passthrough mode and run the integrity test before you trust
`OK`.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 7 5700X |
| Board | ASUS TUF GAMING B450-PLUS II (AMD B450) |
| Cards | 2x Tesla V100 PCIe 32 GB (`10de:1db6`, GV100), 32 GiB BAR1 each from the factory (no resizing needed). BAR1 is the [memory window](../docs/glossary.md#bar1-the-memory-window) through which the other card reaches its memory |
| | GPU0: B450 chipset slot, **PCIe 2.0 x4** (B450's chipset lanes are Gen2). GPU1: CPU slot, PCIe 3.0 x16 |
| Switches, splitters, cables | none |
| Machine | ASUS TUF GAMING B450-PLUS II, Ryzen 7 5700X, 32 GB RAM |
| Software | Ubuntu 24.04.5, kernel 7.0.0-43, `nvidia-driver-580` 580.178.04, CUDA 12.9 |
| Who, when | another machine of mine, 2026-11-23 |

V100s are data-center cards, so NVIDIA's driver offers them P2P without any patch: `nvidia-smi topo -p2p r` showed `OK`
and CUDA reported peer access both ways, out of the box.

<a id="results-with-passthrough"></a>
**Result:** with passthrough every byte arrived, and copies in both directions at once got 37 % faster.

That board puts GPU0 in a chipset slot at **PCIe 2.0 x4** (about 1.7 GB/s each way at most) and GPU1 on CPU lanes at
PCIe 3.0 x16: the x4 link sets every speed below ([boards](../docs/boards.md)).

Integrity test (built for Volta, see [step 4](../docs/pascal-and-volta.md#building-the-test-programs-for-pascal-and-volta)):

```
bandwidth (cudaMemcpyPeerAsync, 256 MiB x 20, contents checked): A->B 1.62 GB/s, B->A 1.67 GB/s, both ways at once 2.90 GB/s
RESULT PASS 0000:06:00.0 0000:07:00.0 max-mib 4096 cases 264 transfers 2112 copied 1403.6 GiB
```

17.6 minutes, no IOMMU faults, AER or Xid lines. `p2pBandwidthLatencyTest`, P2P off (through system RAM) -> **on**:

| | GPU0 -> GPU1 / GPU1 -> GPU0 |
|---|---|
| Both directions at once | 2.12 -> **2.90 GB/s** (+37 %) |
| One direction | 1.61 / 1.43 -> 1.62 / 1.67 GB/s |
| Copy latency, GPU-timed | 82.3 / 27.3 -> **2.72 / 2.73 µs** |
| Copy latency, CPU-timed | 6.24 / 7.35 -> **1.66 / 1.66 µs** |

The chipset slot's PCIe 2.0 x4 link caps the bandwidth here. With both cards on CPU lanes the numbers would be far
higher; the latency gain does not depend on it.

<a id="as-found-p2p-works-but-data-is-lost"></a>
**On the way:** as found, P2P "works", but data is lost.

The IOMMU was in Ubuntu's default translated mode (`iommu: Default domain type: Translated`). The copy test then gave:

```
P2P GPU0 -> GPU1: 1.4963 GB/s
P2P GPU1 -> GPU0: 6.63388 GB/s
```

6.6 GB/s into GPU0 is impossible: its PCIe 2.0 x4 link carries at most 2 GB/s (its copies to and from system RAM
measure 1.44 / 1.63 GB/s). The kernel log shows why:

```
nvidia 0000:07:00.0: AMD-Vi: Event logged [IO_PAGE_FAULT domain=0x0012 address=0x7000000000 flags=0x0020]
nvidia 0000:07:00.0: AMD-Vi: Event logged [IO_PAGE_FAULT domain=0x0012 address=0xf3139068 flags=0x0020]
```

The IOMMU blocked GPU1's writes into GPU0's memory (`0x7000000000` is GPU0's BAR1, `0xf3...` its register window). The
copies "finished" without the data arriving, and neither the driver nor CUDA reported an error. Any program using P2P
on this setup would have worked on garbage. See also
[troubleshooting](../docs/troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia). The fix is
[step 2](../docs/pascal-and-volta.md#the-fix-iommu-passthrough).

**Not tested:** both cards on CPU lanes, and `NCCL_P2P_READ_ENABLE=1` on V100s.
