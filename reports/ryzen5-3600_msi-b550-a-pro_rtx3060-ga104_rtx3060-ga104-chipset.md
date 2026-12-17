<a id="outside-report-two-rtx-3060s-ga104-on-an-msi-b550-a-pro"></a>
# Two RTX 3060s (GA104) on an MSI B550-A PRO, one in the chipset slot (works)

**In short:** two RTX 3060s on the GA104 chip passed this guide's integrity test, one card in the chipset slot and
one in the CPU slot, at the chipset slot's speed of about 3 GB/s. It is the first report for the GA104. In the
reader's HyperQwen server with the model split across both cards, P2P gave 20 % more tokens per second with 96
clients at once.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 5 3600 |
| Board | MSI B550-A PRO (AMD B550) |
| Cards | 2x ZOTAC RTX 3060 12 GB, GA104 (`10de:2487`, subsystem `19da:b617`, vBIOS 94.04.71.00.AD); BAR1 16384 MiB on both as they came. Card A in the chipset slot at PCIe 3.0 x4, card B in the CPU slot at PCIe 4.0 x16; `PHB` |
| Switches, splitters, cables | none |
| Machine | MSI B550-A PRO (MS-7C56), Ryzen 5 3600 |
| Software | Gentoo, kernel 7.3.8; this guide's patched driver 620.73.04 (the fork at `cfcccdc`), trial load with `P2P_ENABLE=1`, then installed for every boot; CUDA 13.0; `iommu=pt`; Secure Boot off |
| Who, when | [EmilienIT](https://github.com/EmilienIT), [geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5), 2026-12-14; not reproduced here |

**Result:**

- **Integrity test** on the trial load: 264 of 264 cases, 1,403.6 GiB byte-exact both ways. After the install and a
  reboot, a shorter run (256 MiB at most): 192 of 192. No Xid, AER or DMAR lines.
- **Copies** (256 MiB x 20, checked): 3.28 GB/s from A to B, 2.70 GB/s from B to A, 5.21 GB/s both ways at once. The
  chipset slot's PCIe 3.0 x4 link sets the speed.
- NCCL 2.30.7 chose P2P (`P2P/CUMEM`) both ways by itself after the reboot.
- **HyperQwen**, two cards in tensor parallel, NCCL at `NCCL_P2P_LEVEL=PHB`, P2P off against on: 96 clients with short
  prompts and 512 tokens out each, 1,157 -> 1,384 tokens/s (+20 %); Vision at 8 clients, 381 -> 438 tokens/s
  (+15 %, retries counted). The reader's numbers:
  [syv-ai/HyperQwen#575](https://github.com/syv-ai/HyperQwen/issues/575).

**On the way:** on this kernel the build needed `-mfunction-return=thunk-extern` for the main NVIDIA module.

**Not tested:** llama.cpp; more than two cards.
