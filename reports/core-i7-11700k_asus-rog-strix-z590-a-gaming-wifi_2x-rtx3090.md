# Two RTX 3090s on an ASUS ROG STRIX Z590-A, both on CPU lanes of a Core i7-11700K (does not work: reads wrong)

**In short:** two RTX 3090s, each on its own CPU root port of an Intel Core i7-11700K, no switch. The patched driver
loaded and CUDA granted peer access, and copies and kernel writes into the other card were byte-exact. But every read
a kernel made of the other card's memory came back wrong, on the integrity test's first case. Intel's desktop CPUs
pass peer writes between their slots and not reads (NVIDIA says so for Intel client CPUs), so P2P cannot work there on
any driver. The driver this guide pins refuses such a pair since.

| | |
|---|---|
| Result | does not work: kernel reads of the other card return wrong data |
| CPU | Intel Core i7-11700K (Rocket Lake) |
| Board | ASUS ROG STRIX Z590-A GAMING WIFI (Intel Z590) |
| Cards | 2x RTX 3090 24 GB (GA102; EVGA `3842:3982` and Gigabyte `1458:4041`), each on its own CPU root port (`00:01.0`, `00:01.2`), at PCIe 3.0 x2 and PCIe 4.0 x4 under load; BAR1 32768 MiB each; `PHB` |
| Switches, splitters, cables | none |
| Software | kernel 7.0.0-43, `intel_iommu=on iommu=pt`; the patched driver 615.71.09 built from the fork, trial load with `P2P_ENABLE=1` |
| Who, when | [saadharis](https://github.com/saadharis), [geforce-dynbar1-p2p#9](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/9) (the original repository of the patch), 2026-11-24, two attempts with the same result; not reproduced here |

**Result:** `cudaDeviceCanAccessPeer` 1 both ways, `topo -p2p r` and `-p2p w` `OK`. Integrity test case 1: push, pull
and store byte-exact, **load MISMATCH 512 of 512 words**: `RESULT FAIL` after one case.

**On the way:** the reporter found the cause in the driver's own source and in
[NVIDIA/open-gpu-kernel-modules#1253](https://github.com/NVIDIA/open-gpu-kernel-modules/issues/1253): Intel client CPU
root complexes do not route peer reads between two CPU root ports. The stock driver grants reads only behind a common
PCIe switch or on AMD Ryzen and Xeon; the patch had forced them on. Since then the fork refuses two cards on two root
ports of an Intel desktop CPU (`TNS`), as it did on [an RTX 3060 + RTX 3090 on a Core i9-10900KF](core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md)
([intel.md](../docs/intel.md)).

**Not tested:** cards behind one PCIe switch on such a board (where the stock driver allows reads).
