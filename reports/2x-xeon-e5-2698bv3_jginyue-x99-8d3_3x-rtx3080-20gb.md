# Three RTX 3080 20GB on a two-socket JGINYUE X99-8D3, Xeon E5-2698B v3 (works with limits)

**In short:** three memory-modded RTX 3080 20GB cards on a two-socket X99 server board, two cards on one socket and
one on the other. P2P worked between the two cards on the same socket: 6.6 GB/s one way and 10.3 GB/s both ways at
once, against 5.7 without it. CUDA gave no peer access to the card on the other socket.

| | |
|---|---|
| Result | works with limits: only the two cards on the same socket |
| CPU | 2x Intel Xeon E5-2698B v3 (two sockets) |
| Board | JGINYUE X99-8D3/2.5G Server (Intel X99) |
| Cards | 3x RTX 3080 20GB, memory-modded (vBIOS 94.02.27.00.14): GPU0 at x8 and GPU1 at x16 on root ports of socket 0 (`PHB` between them), GPU2 on socket 1 (`NODE` to the others) |
| Switches, splitters, cables | none |
| Software | Debian, kernel 6.1.0-54; the original patch's driver 615.71.09; `intel_iommu=on iommu=pt` |
| Who, when | [rankaiyx](https://github.com/rankaiyx), [geforce-dynbar1-p2p#6](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/6) (the original repository of the patch), 2026-11-15; not reproduced here |

**Result:** the integrity test passed. `p2pBandwidthLatencyTest`: GPU0 <-> GPU1 "CAN Access Peer", one way 6.59 /
5.21 GB/s, both ways at once **10.30** against 5.74 GB/s with P2P off. Every pair with GPU2: "CANNOT Access Peer",
copies through system RAM (both ways at once 5.7-8.8 GB/s).

**On the way:** nothing reported.

**Not tested:** programs; P2P across the two sockets (on [a four-socket server](4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md)
it was slower than system RAM).
