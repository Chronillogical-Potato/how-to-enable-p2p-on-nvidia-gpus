<a id="outside-report-rtx-2070--rtx-3060-on-an-x570"></a>
# RTX 2070 + RTX 3060 on an ASUS X570 board, two generations (works)

**In short:** an RTX 2070 and an RTX 3060 are cards of two [generations](../docs/glossary.md#card-generations), which
CUDA does not pair by itself. With a [patched copy of `libcuda`](../docs/glossary.md#the-shim-the-patched-copy-of-libcuda),
route 1 of [mixed-generations.md](../docs/mixed-generations.md), they got P2P: a second pair of cards and a second board
for that route. In llama.cpp it changed generation very little: 91.6 tokens per second through system RAM, 92.1 with
P2P. The big step there was tensor split itself (65.8 for the best layer split). Copies between the cards rose from
4.07 / 3.91 to 6.59 GB/s. The machine needed `iommu=pt`.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 7 5800X |
| Board | ASUS TUF GAMING X570-PRO (AMD X570) |
| GPU 0 | RTX 3060 12 GB (GA106, Ampere), X570 chipset slot, PCIe 4.0 x4, Resizable BAR 16 GiB |
| GPU 1 | RTX 2070 8 GB (TU106, Turing), CPU slot, PCIe 3.0 x16; memory window grown to 8 GiB by geforce-bar1-resize after the card's USB-C controller was removed ([turing.md T2](../docs/procedure.md#t2-add-the-usb-c-pre-step)) |
| Switches, splitters, cables | none |
| Machine | ASUS TUF GAMING X570-PRO, Ryzen 7 5800X, Ubuntu 26.04, kernel 7.0.0-44 |
| Software | driver 615.71.09 with the fork, a patched copy of `libcuda` ([M2](../docs/procedure.md#m2-patch-a-copy-of-libcuda)), NCCL 2.32.6 (the build from [nccl-vramshare](https://github.com/Cinderella-Man/nccl-vramshare), which acts as stock NCCL when CUDA offers peer access), kernel options `amd_iommu=on iommu=pt pcie_aspm=off` |
| Who, when | [Gavinbombay](https://github.com/Gavinbombay), [#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6), 2026-11-28; not reproduced here |

**Result:** llama.cpp, Qwen3-8B Q4_K_M with `-sm tensor`: 91.6 tokens/s generated with NCCL through system RAM, 92.1
with P2P, against 65.8 for the best layer split; for generation the step to tensor split was the big one, not P2P.

The copies: medians of 7 runs; the reporter checked every copy with SHA-256 (this guide's integrity test was not
reported); no Xid, AER or DMAR lines:

| | Stock driver (through system RAM) | Route 1 |
|---|---|---|
| `nvidia-smi topo -p2p r` | `NS` both ways | `OK` both ways |
| Copy 256 MiB, 3060 -> 2070 / 2070 -> 3060 | 4.07 / 3.91 GB/s | **6.59 / 6.59 GB/s** |
| 4-byte copy, 3060 -> 2070 / 2070 -> 3060 | 19.9 / 20.5 µs | 8.5 / 5.7 µs |
| PyTorch 2.11 all-reduce, 64 MiB fp16 | 3.97 GB/s | 6.47 GB/s |
| NCCL's route in llama.cpp | `via SHM/direct` | `via P2P/direct pointer` |

- 6.59 GB/s is about the limit of the [chipset slot](../docs/glossary.md#cpu-slot-cpu-lanes-chipset-slot)'s PCIe 4.0 x4
  link: an RTX 3090 in the X570 chipset slot of another board here moved 6.60 GB/s ([boards.md](../docs/boards.md)).
- P2P and the 8 GiB window were back after a cold reboot.

**On the way:**

- With Ubuntu's default IOMMU mode the kernel logged `IO_PAGE_FAULT` under load from both cards, and NVMe drives
  dropped off during heavy writes; both stopped with `iommu=pt`
  ([troubleshooting](../docs/troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia)).
- Qwen3-30B-A3B ran out of memory on the 8 GB card with `-sm tensor` at its even split: on cards with different
  memory, split by memory with `-ts` ([procedure step 15](../docs/procedure.md#llamacpp-build-it-with-nccl), step 3 of
  the llama.cpp build).

**Not tested:**

- Prompt speed with and without P2P was not compared.
- This guide's integrity test was not reported: the byte-exact check is the reporter's own, with SHA-256.
