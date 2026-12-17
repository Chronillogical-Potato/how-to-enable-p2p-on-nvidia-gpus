<a id="outside-report-rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3"></a>
# RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3, one card on an OCuLink cable (works with limits)

**In short:** P2P works on this pair with the RTX 3080 Ti on an
[OCuLink](../docs/glossary.md#riser-oculink-bifurcation-splitter) cable, and it comes up at every boot (a
[boot install](../docs/glossary.md#trial-load-boot-install)) with [Secure Boot](../docs/glossary.md#secure-boot-mok) on. The
cable's PCIe 3.0 x4 link sets the speed: 3.29 GB/s at best, about a third of the X99-F8 pair above.
[NCCL](../docs/glossary.md#nccl), the library PyTorch and vLLM use to move data between cards, was slower with P2P than
through system RAM for large messages. With a card on an x4 link, measure both.

| | |
|---|---|
| Result | works with limits |
| CPU | Intel Xeon E5-2696 v4, one socket |
| Board | Huananzhi X99-QD3 (Intel X99) |
| GPU 0 | RTX 3080 Ti 12 GB, MSI (`10de:2208`, subsystem `1462:389b`, vBIOS 94.02.71.40.14), CPU root port through an **OCuLink** cable, PCIe 3.0 x4; BAR1 16384 MiB |
| GPU 1 | RTX 3090 24 GB, Dell (`10de:2204`, subsystem `1028:3880`, vBIOS 94.02.59.00.D6), CPU root port, PCIe 3.0 x16; BAR1 32768 MiB |
| Switches, splitters, cables | an OCuLink cable to the RTX 3080 Ti (PCIe 3.0 x4) |
| Machine | Huananzhi X99-QD3, Xeon E5-2696 v4, Ubuntu 26.04.1, kernel 7.0.0-43; Secure Boot on, the patched modules signed with a MOK; boot install (`p2p-install.sh`) |
| Software | the patched driver 615.71.09, geforce-bar1-resize, kernel options `intel_iommu=on iommu=pt`, CUDA 13.2, NCCL 2.32.3 |
| Who, when | [QuantBox723](https://github.com/QuantBox723), [geforce-dynbar1-p2p#4](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/4), 2026-11-11: a compatibility report sent to the original repository of the patched driver, not reproduced here |

**Result:** `p2p-check.sh` after the reboot **ALL PASS** (`topo -p2p r` and `w`: `OK`, P2P
[offered](../docs/glossary.md#offered-and-verified); no [Xid](../docs/glossary.md#xid), [AER](../docs/glossary.md#aer) or DMAR
lines); integrity test **PASS**, 264 cases, 1403.6 GiB byte-exact. `p2pBandwidthLatencyTest`, P2P off (through system
RAM) -> **on**:

| | |
|---|---|
| 3080 Ti -> 3090 | 2.51-2.52 -> **3.29 GB/s** |
| 3090 -> 3080 Ti | 2.45-2.46 -> **2.84 GB/s** |
| Both ways at once | not reported -> 3.45-3.46 GB/s |
| GPU latency | 13.4-15.0 -> **1.01-1.13 µs** |

The x4 link sets the speed: about a third of the X99-F8 pair's one way, a sixth both ways.

**NCCL** 2.32.3 went `via SHM/direct` by default (an Intel CPU:
[troubleshooting](../docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). With
`NCCL_P2P_LEVEL=PHB` it went `via P2P/direct pointer`, but large messages were slower than through system RAM. On a
pair with an x4 link, measure both.

**On the way:** **after the integrity test the RTX 3090 stayed in P2** at about 165 W and full clocks, 0 % use, no
process left, until a reboot
([troubleshooting](../docs/troubleshooting.md#after-the-integrity-test-a-card-stays-in-p2-at-full-clocks)).

**Not tested:**

- Whether this BIOS has a Resizable BAR setting, and which route each card's BAR1 took, was not reported.
- The versions of the tools that this guide uses. The reporter ran the original repositories' tools (noon-at-cgn's
  geforce-dynbar1-p2p and geforce-bar1-resize) in November 2026; this guide pins forks of both, with fixes made
  since ([procedure step 4b](../docs/procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
  [step 9](../docs/procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).
