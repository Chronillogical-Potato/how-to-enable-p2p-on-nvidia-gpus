<a id="outside-report-rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850"></a>
# RTX 5070 Ti + RTX 5060 Ti 16 GB on an ASUS B850 board, two different RTX 50 chips (works)

**In short:** an RTX 5070 Ti and an RTX 5060 Ti, two different chips, got P2P on NVIDIA's own driver 620, with no
patched driver, once three things were set. With the first but without the second, P2P was offered and every copy
came back wrong, with no error. In llama.cpp with the model split across both cards (tensor split), P2P read
prompts 7 % faster; generation stayed the same.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 5 9600X |
| Board | ASUS ProArt B850-CREATOR WIFI NEO (AMD B850) |
| GPU 0 | RTX 5070 Ti 16 GB (GB203, Blackwell; `10de:2c05`, subsystem `1462:5315`, vBIOS 98.03.58.00.98), CPU lanes, PCIe 5.0 x8; BAR1 16384 MiB, as large as its memory |
| GPU 1 | RTX 5060 Ti 16 GB (GB206, Blackwell; `10de:2d04`, subsystem `1043:8a07`, vBIOS 98.06.39.40.F8), CPU lanes, PCIe 5.0 x8; BAR1 16384 MiB |
| Switches, splitters, cables | none |
| Machine | ASUS ProArt B850-CREATOR WIFI NEO (BIOS 1204), Ryzen 5 9600X; `nvidia-smi topo -m`: `PHB`; an AMD Radeon RX 9070 XT in the same machine, not part of the pair; CachyOS, kernel 7.3.7 |
| Software | NVIDIA's own driver 620.85.02 with its [open kernel modules](../docs/glossary.md#closed-driver-open-kernel-modules), no patch; this guide's chip-ID [shim](../docs/glossary.md#the-shim-the-patched-copy-of-libcuda); CUDA 13.5, NCCL 2.32.7 (the distribution's package); kernel options `amd_iommu=pgtbl_v2 iommu=pt pcie_aspm=off pci=realloc,skip_isa_align,big_root_window` |
| Who, when | [SharkEzz](https://github.com/SharkEzz), [#8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8), 2026-12-03; not reproduced here: this guide has no RTX 50 card |

**Result:** every copy right in both directions, checked with [`tools/p2p_patterns`](../tools/p2p_patterns.cu),
10 s per test, with the shim. No Xid or AER lines during any test.

| Test | [Static BAR1](../docs/glossary.md#static-and-dynamic-bar1), without `RMPcieP2PType=1` | All three settings |
|---|---|---|
| `r01` | 72.5 GB/s, **DATA WRONG** (`bad0fb00`) | 18.38 GB/s, **DATA OK** |
| `r10` | 68.3 GB/s, **DATA WRONG** (`bad0fb00`) | 18.90 GB/s, **DATA OK** |
| `cewbi` 1 MiB | 66.6 GB/s, **DATA WRONG** | 20.72 GB/s, **DATA OK** |
| `cerbi` 1 MiB | 51.4 GB/s, **DATA WRONG** | 18.57 GB/s, **DATA OK** |
| `cewbi` / `cerbi` 256 MiB | | 21.02 / 21.02 GB/s, **DATA OK** |
| `cewbi` / `cerbi` 4100 B | | 1.56 / 0.97 GB/s, **DATA OK** |

The wrong runs were faster than a PCIe 5.0 x8 link can carry (about 32 GB/s): the data was not arriving.

llama.cpp (upstream master, built with NCCL), Qwen3.8-27B UD-Q4_K_XL, `llama-bench -p 2048 -n 128 -fa 1 -r 3`, tokens
per second. The P2P rows ran with the shim:

| Setting | Prompt (2048 tokens) | Generation (128 tokens) |
|---|---|---|
| layer split (the default) | 2,003 | 30.5 |
| `-sm tensor`, even split, NCCL through system RAM (`via SHM/direct`) | 1,662 | 41.9 |
| `-sm tensor -ts 1/1`, P2P (`via P2P/direct pointer`) | 1,755 | 42.5 |
| `-sm tensor -ts 2/1`, NCCL through system RAM | 2,165 | 55.7 |
| **`-sm tensor -ts 2/1`, P2P** | **2,323** | **55.5** |
| `-sm tensor -ts 2/1`, P2P, `NCCL_P2P_READ_ENABLE=1` | 1,970 | 55.5 |

- The big step for generation was tensor split itself: 30.5 -> 55.7 tokens per second against layer split. P2P then
  added 7 % on prompts (2,165 -> 2,323) and nothing on generation.
- `-ts 2/1` gives the RTX 5070 Ti two thirds of the model. It was the best of 1/1, 3/2, 2/1, 5/2 and 3/1.
- `NCCL_P2P_READ_ENABLE=1` (the cards read from each other instead of writing) made prompts 15 % slower here. On two
  RTX 3090s on an AMD X570 the same setting was faster
  ([troubleshooting](../docs/troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
- `-ub 2048` did not help (1,632 / 42.0 with an even split, without P2P).
- The answers did not change: 200 tokens of greedy output (`llama-completion`) were byte for byte the same with P2P
  and without it.

The three settings, as they worked. The two option lines go into a file in `/etc/modprobe.d/`; the addresses are
this machine's cards:

```
options nvidia NVreg_EnableResizableBar=1 NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:01:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;pci=0000:03:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;"
```

1. **Static BAR1** on each card: `RMForceStaticBar1=1` with `RMIncreaseRsvdMemorySizeMB=24`. geforce-bar1-resize's
   formula gave at least 20 for the RTX 5070 Ti (402 MiB reserved) and 13 for the RTX 5060 Ti (424 MiB); 24 was used
   on both. Both cards then had 450 MiB reserved and started, with no `static bar1 mapping` error.
2. **The BAR1 kind of P2P**: `RMPcieP2PType=1` with `RMForceP2PType=1`. With static BAR1 and
   [`ForceP2P=0x11`](../docs/glossary.md#forcep2p) but without these two, every test was `DATA WRONG` (the table above).
3. **The chip-ID shim**, for CUDA. CUDA refused peer access between the two different chips: `tools/p2p_access`
   printed `NO` both ways while the driver said `OK`. With [`tools/turing/chipid-shim.c`](../tools/turing/chipid-shim.c)
   and `P2P_CHIP_IMPL_MAP=0x1b0:0x6:0x3` it printed `YES` both ways. Architecture `0x1b0` is Blackwell; the shim
   reports the RTX 5060 Ti's chip (GB206, `0x6`) as the RTX 5070 Ti's (GB203, `0x3`). It is the same shim that two
   different Turing chips need ([procedure step T5](../docs/procedure.md#t5-cuda-and-the-integrity-test)).

**On the way:**

- P2P offered (`OK` both ways), and every copy wrong at 51-72 GB/s, until settings 1 and 2 were both in place
  ([troubleshooting](../docs/troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).
- CUDA refused the pair until the shim (setting 3).
- `tools/which-setup.py` still said `CUDA P2P now: no (nvidia-smi: read OK, write OK)`: it does not load the shim. It
  also listed NVIDIA's own driver as still to do, although that driver was running. And it suggested
  `NCCL_P2P_READ_ENABLE=1`, which made prompts 15 % slower here.

**Not tested:**

- This guide's integrity test (`p2p-check.sh --integrity`): it needs the guide's patched driver. The data checks are
  `p2p_patterns` and llama.cpp's identical output.
- Which keys are needed on their own: only the full set, and the set without `RMPcieP2PType=1` and
  `RMForceP2PType=1`, were run.
- vLLM, PyTorch, training, and a long run.
