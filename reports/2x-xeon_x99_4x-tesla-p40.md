<a id="outside-report-four-tesla-p40s-on-a-dual-socket-x99"></a>
# Four Tesla P40s on a dual-socket X99, NVIDIA's stock driver (works with limits)

**In short:** Tesla P40s need no patch: NVIDIA's own [driver 580](../docs/glossary.md#driver-580-595-615) offers them
P2P, but only between two cards on the same CPU socket. As found, every copy between them came back wrong without
any error, until the IOMMU was put in passthrough mode (`iommu=pt`). In llama.cpp a pair in tensor split generated
21.6 tokens per second against 12.9 on one card. Most of that gain does not need P2P, which added 4-6 %.

| | |
|---|---|
| Result | works with limits |
| CPU | two Intel Xeon sockets (model not reported) |
| Board | a dual-socket Intel X99 board (model not reported) |
| Cards | 4x Tesla P40 24 GB (GP102), each on PCIe 3.0 x16, 32 GiB BAR1 from the factory |
| Switches, splitters, cables | none |
| Machine | dual-socket Intel X99, VT-d on, two cards on each socket |
| Software | Ubuntu, kernel 7.0, NVIDIA's stock driver 580.178.04 ([closed](../docs/glossary.md#closed-driver-open-kernel-modules), unpatched), CUDA 12.0 |
| Who, when | an outside report, [issue 1](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/1), with a [full write-up](https://gist.github.com/Cavemanmining/896bd4fa826da665525c9d2f9742bcff); not reproduced here |

**Result:** the driver offered P2P inside each socket's pair (`nvidia-smi topo -p2p r`: `OK`, CUDA peer access both
ways) and not across the sockets (`TNS`, topology not supported: P2P does not cross the link between the two CPUs).
Pair cards by socket.

In llama.cpp the pair ran a 32B dense model (Q4_K_M) about two-thirds faster than one card with tensor split
(`-sm tensor`: 12.9 -> 21.6 tokens/s generated), while layer split gave nothing (12.9). Most of that gain does not need
P2P: `GGML_CUDA_P2P=1` (llama.cpp enables peer access only when it is set) added 4-6 % of it (20.8 -> 21.6 tokens/s on
the 32B, 63.9 -> 67.9 on an 8B). Doing that exchange through NCCL (llama.cpp's `GGML_CUDA_ALLREDUCE=nccl`) added
another 6-9 % generation and 14-23 % prompt speed, with `NCCL_P2P_LEVEL=PHB` set: on an Intel board NCCL uses no P2P
between two CPU slots without it
([troubleshooting](../docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

**With `iommu=pt`** ([the fix, in pascal-and-volta.md](../docs/pascal-and-volta.md#the-fix-iommu-passthrough)): 192 of 192
cases byte-exact, 128 GiB copied, no `DMAR` or `Xid` lines. That was the reporter's own test (random buffers from
1 MiB to 4 GiB, each copy compared byte by byte, peer access off and on), not this repository's integrity test, on
one pair. `p2pBandwidthLatencyTest` and the reporter's copies, P2P off (through system RAM) -> **on**:

| | Both directions of the pair |
|---|---|
| Copy latency, GPU-timed | 13.8-14.3 -> **1.0 µs** |
| Copy latency, CPU-timed | 7.3-7.9 -> **2.3-2.4 µs** |
| Both directions at once | 16.1 -> **19.2 GB/s** (+19 %) |
| One direction | 11.6 -> 10.3 GB/s (slower with P2P) |

Passthrough also sped up the copies through system RAM, from 9.90 / 8.72 to 11.7 / 11.6 GB/s.

**On the way:** **as found**, with the IOMMU in Ubuntu's default translated mode (`DMA-FQ`): every peer copy came
back wrong, 12 of 12 cases (1-16 MiB, both directions), while every CUDA call returned success. The only sign was in
the [kernel log](../docs/glossary.md#kernel-log):

```
DMAR: [DMA Write NO_PASID] Request device [xx:00.0] fault addr ... [fault reason 0x05] PTE Write access is not set
```

It is Intel's version of the V100 machine's `IO_PAGE_FAULT`
([pascal-and-volta.md](ryzen7-5700x_asus-tuf-gaming-b450-plus-ii_tesla-v100-32gb_tesla-v100-32gb-chipset.md)): the IOMMU blocks the writes into
the other card. Here both directions were lost, and on PCIe 3.0 x16 links the speed gave nothing away. Copies with
peer access off, through system RAM, were byte-exact.

**Not tested:**

- This repository's integrity test: the 192 cases were the reporter's own test, on one pair.
- `tools/p2p_patterns` was not run.
