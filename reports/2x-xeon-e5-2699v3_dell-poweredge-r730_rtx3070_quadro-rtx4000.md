# RTX 3070 + Quadro RTX 4000 in a two-socket Dell R730, two generations (does not work as tried)

**In short:** an RTX 3070 (Ampere) and a Quadro RTX 4000 (Turing), each on its own CPU socket of a Dell server. This
guide's patched driver built, loaded and ran cleanly, but CUDA refused peer access between the two generations, as it
always does without the patched copy of `libcuda` of [the two-generation route](../docs/mixed-generations.md), which
was not tried. Copies through system RAM worked byte for byte, and the patched driver then served the reporter's
llama.cpp for a day with no incident.

| | |
|---|---|
| Result | does not work as tried: CUDA refused the pair (two generations, without the patched `libcuda`) |
| CPU | 2x Intel Xeon E5-2699 v3 (two sockets) |
| Board | Dell PowerEdge R730 (server) |
| Cards | RTX 3070 8 GB (GA104, `10de:2484`) on root port `00:02.0`; Quadro RTX 4000 8 GB (TU104GL, `10de:1eb1`) on root port `80:02.0`, on the other socket: `nvidia-smi topo -m` says `SYS`. BAR1 8192 MiB on both, the Quadro's from geforce-bar1-resize |
| Switches, splitters, cables | none |
| Software | Proxmox VE (Debian trixie), kernel 7.0.14-32-pve, `iommu=pt`; this guide's patched driver 615.71.09 with `RMForceStaticBar1=0;RMDynBar1P2PEnable=1` on both cards; the Quadro normally passed through to a VM, given to the host for the test |
| Who, when | [K80-DEV](https://github.com/K80-DEV), [geforce-dynbar1-p2p#2](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/2), 2026-12-05, with the [full report](https://gist.github.com/K80-DEV/f85be247d38c864dd99fa9114d37047a); not reproduced here |

**Result.**

- `p2p-check.sh --integrity`: every module and setting check passed; the pair `not supported (GA104 + TU104: CUDA
  itself refuses peer access between Ampere and Turing GPUs)`, so its integrity test was skipped by design. No `AER`,
  `DMAR`, start failure or driver refusal in the whole session.
- `cudaDeviceCanAccessPeer` 0 both ways; forcing `cudaDeviceEnablePeerAccess` gave `cudaErrorPeerAccessUnsupported`.
  With CUDA's virtual memory calls, mapping the other card's memory worked and only the access grant
  (`cuMemSetAccess`) was refused (`CUDA_ERROR_INVALID_DEVICE`).
- Copies without peer access (`cudaMemcpyPeerAsync` through system RAM): byte-exact from 1 MiB to 1 GiB, both ways,
  5.8-5.9 GB/s. A 15-round soak of compute and copies on both cards: no new kernel-log line.

**On the way:** nothing.

**Not tested:** the patched copy of `libcuda` that gives CUDA peer access across two generations
([procedure M2](../docs/procedure.md#m2-patch-a-copy-of-libcuda)); even with it, these two cards sit on two CPU sockets,
where P2P was slower than system RAM on [another server](4x-xeon-e7-8890v4_hp-proliant-dl580-gen9_5x-rtx2080ti-22gb.md).
