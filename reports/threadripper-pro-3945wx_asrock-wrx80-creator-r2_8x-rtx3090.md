# Eight RTX 3090s on an ASRock WRX80 Creator R2.0, Threadripper PRO 3945WX (works)

**In short:** eight RTX 3090s on one workstation board. All 28 pairs passed the
[integrity test](../docs/glossary.md#integrity-test), with 0 mismatches, at 13.2 to 26.4 GB/s one way and about
31 GB/s both ways at once. Eight 32 GiB memory windows needed more address space than the firmware gives by default:
the reporter raised it per root bridge in the UEFI settings.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen Threadripper PRO 3945WX |
| Board | ASRock WRX80 Creator R2.0 (AMD WRX80), BIOS 10.03 |
| Cards | 8x RTX 3090 24 GB (GA102, stock 24 GB), slots not reported (the idle links show a maximum of 16 GT/s); BAR1 32 GiB each from geforce-bar1-resize (`0x610` route) |
| Switches, splitters, cables | not reported |
| Software | kernel 6.17.0-35; the original patch's driver 615.71.09 (open kernel modules), per card `RMForceStaticBar1=0`; Secure Boot off, `amd_iommu=on iommu=pt`; UEFI variable `ResourceSizeForEachRb` raised (256 GB / 256 GB / 152 GB per root bridge) |
| Who, when | [jon-nielsen](https://github.com/jon-nielsen), [geforce-dynbar1-p2p#7](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/7) (the original repository of the patch), 2026-11-15; not reproduced here |

**Result:** `p2p-check.sh --integrity`: 28 of 28 pairs `RESULT PASS`, 264 cases and 1403.6 GiB each. Bandwidth
(256 MiB x 20): one way 13.2 to 26.4 GB/s (mean 16.0), both ways at once 30.7 GB/s on average. No `Xid`, `AER` or
`DMAR` line.

**On the way:** the memory windows of eight cards did not fit the firmware's default address space for each root
bridge; raising `ResourceSizeForEachRb` fixed it.

**Not tested:** programs with and without P2P.
