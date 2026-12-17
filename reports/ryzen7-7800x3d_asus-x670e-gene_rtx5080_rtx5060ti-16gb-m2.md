# RTX 5080 + RTX 5060 Ti 16 GB on an ASUS X670E Gene, the RTX 5060 Ti on an M.2 adapter (P2P offered, data not checked)

**In short:** two RTX 50 cards, the smaller one in an M.2 slot through an adapter. With a P2P patch for NVIDIA's open
driver (not this guide's build), `nvidia-smi` [offered](../docs/glossary.md#offered-and-verified) P2P both ways where
the stock driver said no. No data was checked and nothing was measured, so this is not a "works" yet: on another
16 GB RTX 5060 Ti the same `OK` came with every copy losing its data until static BAR1 was forced
([troubleshooting](../docs/troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).

| | |
|---|---|
| Result | P2P offered both ways; the data was not checked |
| CPU | AMD Ryzen 7 7800X3D |
| Board | ASUS X670E Gene (AMD X670E) |
| Cards | RTX 5080 16 GB (GB203, Blackwell) in the x16 slot; RTX 5060 Ti 16 GB (GB206) in an M.2 slot through an adapter, PCIe 5.0 x4. BAR1 16384 MiB on both, as large as their memory. Both under the same root complex (`PHB`) |
| Switches, splitters, cables | an M.2-to-PCIe adapter for the RTX 5060 Ti |
| Software | Omarchy (Arch), kernel 7.3.6; Arch's `nvidia-open-dkms` 620.73.04 with the P2P subset of [QuixiAI/open-gpu-kernel-modules](https://github.com/QuixiAI/open-gpu-kernel-modules) applied by a pacman hook ([privacydied/nvidia-p2p-dkms-hook](https://github.com/privacydied/nvidia-p2p-dkms-hook)); no libcuda patch; Above 4G Decoding and Resizable BAR on, `amd_iommu=on iommu=pt` |
| Who, when | [anh8020](https://github.com/anh8020), [issue 4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4), 2026-11-26; not reproduced here: this guide has no RTX 50 card |

**Result:** `nvidia-smi topo -p2p r` said `NS` both ways on the stock driver and `OK` both ways with the patched
modules. The RTX 5080 was serving a model (about 15 GB in use) while it ran, and nothing fell over.

**On the way:** nothing reported.

**Not tested:** whether the data arrives (the [integrity test](../docs/glossary.md#integrity-test) or
`tools/p2p_patterns`); bandwidth over the x4 adapter; whether two different RTX 50 chips need the chip shim here, as
they did in [another report](ryzen5-9600x_asus-proart-b850-creator-wifi-neo_rtx5070ti_rtx5060ti-16gb.md); any program.
