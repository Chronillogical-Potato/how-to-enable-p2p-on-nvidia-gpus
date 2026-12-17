<a id="outside-report-four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650"></a>
# Four RTX 3060s behind a PEX8749 switch on an ASUS B650, three of one chip (works with limits)

**In short:** three RTX 3060s on the GA106 chip passed this guide's integrity test on every pair, behind a PCIe 3.0
switch card. The fourth RTX 3060 is a GA104, a different chip: CUDA gave it no peer access with the others, before
the driver was even asked. The chip shim, which made such a pair work on another reader's machine
([below](ryzen5-3600_gigabyte-x570-ud_rtx3060-ga104_rtx3060-ga106-chipset_rtx3060-ga104-chipset.md)), was not tried here. On the patched driver the RTX 3060 is opt-in: each card needs
`RMDynBar1P2PEnable=1`.

| | |
|---|---|
| Result | works with limits |
| CPU | AMD Ryzen 5 9600 |
| Board | ASUS PRIME B650-PLUS (AMD B650) |
| Cards | 4x RTX 3060 12 GB: three GA106 (`10de:2504`, LHR; Gigabyte, Peladn, NVIDIA reference), one GA104 (`10de:2487`, NVIDIA reference); each at PCIe 3.0 x8 behind the switch; BAR1 16384 MiB each, from geforce-bar1-resize |
| Switches, splitters, cables | a PEX8749 PCIe 3.0 switch card in the CPU x16 slot, x8 to each of the four cards |
| Machine | ASUS PRIME B650-PLUS, Ryzen 5 9600, 128 GB RAM; a PEX8749 PCIe 3.0 switch card (one x16 link to the CPU slot shared by four cards) in the CPU's x16 slot, x8 to each card |
| Software | Arch Linux, kernel 6.18.66-1-lts; this guide's patched driver 615.71.09 (the fork at `13533a2e`), built as a DKMS package; per card `RMForceStaticBar1=0;RMDynBar1P2PEnable=1` at every boot; kernel options `amd_iommu=on iommu=pt pcie_aspm=off pci=realloc`; Secure Boot off |
| Who, when | [ffr31mr](https://github.com/ffr31mr), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3), 2026-12-06; not reproduced here |

**Result:**

- **The three GA106 pairs:** the integrity test passed on each, 264 cases and 1,403.6 GiB byte-exact both ways.
  6.59 GB/s each way and 12.4 GB/s both ways at once, what PCIe 3.0 x8 carries. No Xid, AER or DMAR lines.
- **The three pairs with the GA104:** `nvidia-smi topo -p2p r` said `OK`, and the driver logged no refusal, but
  `cudaDeviceCanAccessPeer` was 0 both ways. CUDA refuses two different chips of one generation, so the test did not
  run them.
- llama.cpp in layer split on all four cards generated 61.3-61.6 tokens/s with a 35B Q8 model. Nothing was run with
  P2P off, so that number says nothing about P2P.

**On the way:** `p2p-check.sh` printed two `FAIL` lines for `.ko` files that an earlier manual build had left in the
build folder. The modules loaded were the DKMS ones, and they were right.

**Not tested:** the chip shim on the GA104 pairs; anything with P2P off for comparison; NCCL.
