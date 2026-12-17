<a id="the-test-on-a-mining-box-the-driver-said-yes-the-hardware-said-no"></a>
# Nine P106-090s on a mining board: the driver said yes, the board said no (does not work)

**In short:** with the driver's own check overridden, it offered P2P for every pair, and the first copy lost all its
data. The board's switches and chipset do not pass traffic from one card to another. Cards behind a mining board's
PCIe switches get no P2P, whatever the driver says.

| | |
|---|---|
| Result | does not work |
| CPU | Intel Celeron 3865U |
| Board | a mining board, model not recorded (Intel Sunrise Point-LP chipset) |
| Cards | 9x P106-090 (`10de:1c09`, GP106, 6 GB), every one on a **PCIe 1.0 x1** link |
| Switches, splitters, cables | two ASMedia ASM1184e PCIe switches, four cards behind each, every card on a PCIe 1.0 x1 link |
| Machine | mining board with a Celeron 3865U (Intel Sunrise Point-LP chipset), 3 GB RAM. Two ASMedia ASM1184e switches with four GPUs each, one GPU straight on a chipset root port |
| Software | Ubuntu 24.04.5, kernel 7.0.0-42, `nvidia-driver-580` 580.178.04, CUDA 12.9 |
| Who, when | a mining box of mine, 2026-11-23 |

**Result:** with `ForceP2P=0x11` and `iommu=pt`, the driver reported `OK` and CUDA peer access for all 72 pairs. The
integrity test on two GPUs behind the **same** switch then failed on its first copy: none of the 512 words arrived.
The kernel log:

```
pcieport 0000:00:1c.0: AER: Multiple Uncorrectable (Non-Fatal) error message received from 0000:00:1c.0
pcieport 0000:00:1c.0: AER:   TLP Header: 0x40701002 0x030000ff 0xdc139068 0x00000000
```

The header is a memory write from GPU0 (`03:00.0`) to `0xdc139068`, inside GPU1's register window
(`dc000000-dcffffff`), and the chipset root port `00:1c.0` logged it as an Unsupported Request. The driver addressed the
write correctly; the ASM1184e switch passed it up to the chipset instead of across to its neighbour port, and the
chipset does not send traffic back down the port it came from. So this board cannot carry P2P at all, as NVIDIA's `CNS`
verdict said.

**On the way:** the four GPUs behind that root port needed a reboot afterwards. Both settings were removed again.
