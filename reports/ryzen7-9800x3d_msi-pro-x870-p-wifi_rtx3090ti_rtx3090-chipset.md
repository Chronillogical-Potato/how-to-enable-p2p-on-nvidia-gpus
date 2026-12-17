# RTX 3090 Ti + RTX 3090 on an MSI PRO X870-P WIFI, one behind the chipset (works with limits)

**In short:** an RTX 3090 Ti on the CPU's x16 slot and an RTX 3090 behind the chipset at x4. The
[integrity test](../docs/glossary.md#integrity-test) passed every case. But the link is lopsided: copies into the
chipset card ran at 2.24 GB/s, against 6.42 GB/s out of it, and the slow direction is slower than copies through
system RAM on the stock driver (4.65 GB/s). On such a board, compare P2P with system RAM in both directions before you
rely on it.

| | |
|---|---|
| Result | works with limits: byte-exact, slow in one direction |
| CPU | AMD Ryzen 7 9800X3D |
| Board | MSI PRO X870-P WIFI (AMD X870) |
| Cards | RTX 3090 Ti 24 GB in the CPU slot, PCIe 4.0 x16; RTX 3090 24 GB in a chipset slot, PCIe 4.0 x4 (the bridges above it advertise x4). BAR1 32 GiB on both from Resizable BAR; `PHB` |
| Switches, splitters, cables | none |
| Software | Ubuntu, kernel 7.0.0-44, `iommu=pt`; the patched driver 615.71.09; Secure Boot left on, the modules signed with the machine's MOK key |
| Who, when | [MEsfits](https://github.com/MEsfits), [geforce-dynbar1-p2p#10](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/10) (the original repository of the patch), 2026-11-27; not reproduced here |

**Result:** `RESULT PASS`, 264 of 264 cases, 1403.6 GiB byte-exact, no `Xid`, `AER` or `DMAR` line. Bandwidth
(`cudaMemcpyPeerAsync`, 256 MiB x 20): 3090 Ti -> 3090 **2.24 GB/s**, 3090 -> 3090 Ti **6.42 GB/s**, both ways at once
4.35 GB/s. Every case showed the same split, so it is the link, not noise.

**On the way:** nothing failed. A one-direction benchmark toward the chipset card alone would make P2P look broken.

**Not tested:** programs (llama.cpp, vLLM) with and without P2P on this board.
