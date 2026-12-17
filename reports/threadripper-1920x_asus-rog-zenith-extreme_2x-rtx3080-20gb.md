# Two RTX 3080 20GB on an ASUS ROG Zenith Extreme, Threadripper 1920X (works)

**In short:** two memory-modded RTX 3080 20GB cards, each on its own PCIe root controller of a first-generation
Threadripper. With P2P, a 27B model in vLLM with tensor parallel 2 read long prompts 71 to 115 % faster than the stock
setup, and P2P alone added up to 70 % over the reporter's other unlock. Copies between the cards went from about 4.6
to 21.7 GB/s both ways at once. The board needed a fix of its own for a firmware bug in its PCIe tables.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen Threadripper 1920X |
| Board | ASUS ROG Zenith Extreme (AMD X399) |
| Cards | 2x RTX 3080 20GB, memory-modded (`10de:2206`, vBIOS 94.02.27.00.14), each in a PCIe 3.0 x16 slot wired to the CPU, on two different root controllers; BAR1 32 GiB each |
| Switches, splitters, cables | none |
| Software | Proxmox VE 9.2 (Debian 13), kernel 6.14.11-9-pve; the original patch's driver 615.71.09, boot install; `iommu=pt pci=realloc pcie_acs_override=downstream,multifunction`; the workload in an LXC container; both cards capped at 240 W |
| Who, when | [pro100vald](https://github.com/pro100vald), [geforce-dynbar1-p2p#1](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/1) (the original repository of the patch), 2026-10-25; not reproduced here |

**Result.**

- `p2p-check.sh --integrity`: ALL PASS.
- `p2pBandwidthLatencyTest`, P2P off against on: one way about 10.0-10.3 GB/s with P2P; both ways at once 4.6 ->
  **21.7 GB/s**; start of a copy 14-16 -> **1.2-1.3 µs**.
- vLLM 0.32.0, Swift-1.5-Qwen3.8-27B AWQ INT4, tensor parallel 2, MTP: single-stream prompt speed, stock against the
  reporter's gpu-unlock against gpu-unlock + P2P: 8,192 tokens 967 / 1,168 / **2,080** tokens/s; 65,536 tokens
  825 / 1,021 / **1,598**; 261,900 tokens 562 / 723 / **962**.

**On the way:** the board's firmware lists the second PCIe root controller wrongly in its ACPI tables; the reporter
worked around it (details in the issue). ACS was overridden on the kernel command line.

**Not tested:** this guide's fork and driver 620.73.04.
