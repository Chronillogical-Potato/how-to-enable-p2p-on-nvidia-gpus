<a id="outside-report-two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi"></a>
# Two RTX 5090s on an ASUS Pro WS TRX50-SAGE WIFI, NVIDIA's own driver (works)

**In short:** two RTX 5090s got P2P on NVIDIA's own driver 615.71.09, with no patched driver, no shim and Secure Boot
on. Every copy that was checked arrived byte for byte. In vLLM, with one model split across both cards, P2P gave many
users at once 21-24 % more tokens per second, and the first token came 13-21 % sooner. A training job cut in two
stages gained nothing. Unlike the 16 GB RTX 50 cards, these 32 GB cards needed no reserved-memory setting.

| | |
|---|---|
| Result | works |
| CPU | AMD Threadripper 9960X |
| Board | ASUS Pro WS TRX50-SAGE WIFI (AMD TRX50) |
| Cards | 2x RTX 5090 32 GB (GB202, Blackwell; `10de:2b85`, MSI, subsystem `1462:5300`, vBIOS 98.02.2E.40.9F), both capped at 500 W. GPU 0 on CPU lanes at PCIe 5.0 x16, GPU 1 on CPU lanes at PCIe 5.0 x8. BAR1 32768 MiB on both as they came, as large as their memory: nothing to resize |
| Switches, splitters, cables | none |
| Machine | ASUS Pro WS TRX50-SAGE WIFI (BIOS 1203), AMD Threadripper 9960X, 125 GiB RAM; `nvidia-smi topo -m`: `NODE` |
| Software | Ubuntu 22.04.5, kernel 5.15.0-208; NVIDIA's own driver 615.71.09 with its [open kernel modules](../docs/glossary.md#closed-driver-open-kernel-modules) (DKMS), no patch; CUDA 13.4; [Secure Boot](../docs/glossary.md#secure-boot-mok) on; kernel option [`iommu=pt`](../docs/glossary.md#iommu-passthrough-iommupt) (the IOMMU was translating before, `DMA-FQ`) |
| Who, when | [csotherden](https://github.com/csotherden), [issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11), 2026-12-15; not reproduced here: this guide has no RTX 50 card |

**Result:** every test of [`tools/p2p_patterns`](../tools/p2p_patterns.cu) ended `DATA OK`, 10 s each (`rbi` 30 s).
No Xid, AER or `IO_PAGE_FAULT` lines in any test.

| Test | Speed | Data |
|---|---:|---|
| `r01` / `r10` | 25.22 / 25.55 GB/s | **DATA OK** |
| `rbi`, 36 blocks x 512 threads | 21.81 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 1 MiB | 27.81 / 25.16 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 256 MiB | 28.12 / 28.10 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 4112 B | 1.34 / 0.79 GB/s each way | **DATA OK** |

- In `rbi` both cards read each other's memory at once. At 36 x 512 that load resets the test rig's machine
  ([compatibility](../docs/compatibility.md#both-cards-reading-each-others-memory-at-once-the-machine-resets)). Here it ran
  clean, and also with 680 blocks x 256 threads over 256 MiB (20 s, 22.8 GB/s each way). The machine did not reset.
- `which-setup.py`'s copy check: 64 MiB each way at 28.5 GB/s, every byte right.

How long one transfer takes, from the reporter's own small test: a copy through pinned system RAM against one
`cudaMemcpyPeerAsync` over P2P (medians, data checked):

| | Through system RAM | P2P |
|---|---:|---:|
| 4 bytes, one way | 8.2 µs | 4.6 µs |
| 40 MiB, one way | 2.20 ms | 1.47 ms |
| 40 MiB, both ways at once | 2.28 ms | 1.50 ms |

vLLM (nightly `0.30.1rc1.dev616+g1a001d584`, with its own NCCL 2.30.7) ran `nvidia/Qwen3.8-27B-NVFP4` split across
both cards (`--tensor-parallel-size 2`), with 3 draft tokens (MTP), an fp8 KV cache and `--max-num-seqs 64`. Each of
three settings ran twice, in the order A B C C B A, with the server restarted for each run. The means of the two runs:

| | A: through system RAM (`via SHM/direct`) | B: NCCL over P2P (`via P2P/CUMEM`) | C: vLLM's own all-reduce over P2P | C against A |
|---|---:|---:|---:|---:|
| First token, 2,048-token prompt | 264 ms | 211 ms | **210 ms** | -21 % |
| First token, 32,768-token prompt | 4.77 s | 3.92 s | **3.90 s** | -18 % |
| First token, 131,072-token prompt | 27.2 s | 23.8 s | **23.7 s** | -13 % |
| Generation, 1 user | 220 tokens/s | 224 | **238** | +8 % |
| Generation, 8 users at once, total | 897 tokens/s | 1,010 | **1,089** | +21 % |
| Generation, 32 users at once, total | 1,301 tokens/s | 1,603 | **1,613** | +24 % |

- A is `NCCL_P2P_DISABLE=1 --disable-custom-all-reduce`, B is `--disable-custom-all-reduce`, and C is vLLM's default.
  vLLM picks C by itself once the driver offers P2P
  ([vLLM's own all-reduce](../docs/glossary.md#vllms-own-all-reduce-custom-all-reduce)). Its log goes from `Custom
  allreduce is disabled because your platform lacks GPU P2P capability` to `Using ['CUSTOM', 'PYNCCL'] all-reduce
  backends`.
- The load: prompts cut from source code, each used once per pass (no prefix-cache hits), greedy, 512 tokens out
  (`ignore_eos`), about 1,500 tokens of code in for the generation rows. 1,014 requests, no errors.
- The generation rows vary more than the first-token rows: with one user, B's two runs gave 212 and 235 tokens/s.
- The answers were not compared: two runs of A already differ from each other on long greedy replies. No garbled text
  was seen, and no quality benchmark was run.

Training (the reporter's own CUDA code, a model cut in two pipeline stages, 42 MB of activations and gradients across
the link): 46,665 tokens/s through system RAM against 46,712 with P2P, the means of four alternated runs each. That
is noise: the transfers already ran beside the compute, so faster ones freed nothing. Three steps gave bit-identical
weights either way.

The settings, as they worked. The two lines go into a file in `/etc/modprobe.d/`; the addresses are this machine's
cards:

```
options nvidia NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:21:00.0;RMForceStaticBar1=1;pci=0000:c3:00.0;RMForceStaticBar1=1;"
```

- [`ForceP2P=0x11`](../docs/glossary.md#forcep2p) offers P2P. `RMForceP2PType=1` with `RMPcieP2PType=1` asks for the
  BAR1 kind of P2P. `RMForceStaticBar1=1` forces [static BAR1](../docs/glossary.md#static-and-dynamic-bar1) on each card.
  `nvidia-smi topo -p2p r` went from `GNS` to `OK`.
- **No `RMIncreaseRsvdMemorySizeMB`.** BAR1 is as large as the card's memory, as on the 16 GB cards, but
  geforce-bar1-resize's formula comes out negative here: (32607 - 405 + 2) - (32768 - 512) = -52 MiB. Both cards
  started, with no `static bar1 mapping` error.

**On the way:**

- The options did nothing at first. After the reboot `nvidia-smi topo -p2p r` still said `GNS`, and
  `/proc/driver/nvidia/params` showed `RegistryDwords: ""`, although the file was right. On this install the NVIDIA
  driver loads from the initramfs, which carries its own copy of `/etc/modprobe.d`.
  `sudo update-initramfs -u -k "$(uname -r)"` and another reboot fixed it
  ([troubleshooting](../docs/troubleshooting.md#driver-options-do-nothing-after-a-reboot)).
- `tools/staged_baseline` printed `(CUDA peer access)` once P2P was on, but measured the same as before (27.8 GB/s, and
  10 µs for 4 bytes). It never turns peer access on, so its copies still went through system RAM. Its output now says
  so.

**Not tested:** which of the settings are needed on their own; this guide's integrity test (it needs the guide's
patched driver); `NCCL_P2P_READ_ENABLE=1`; driver 620; llama.cpp; more than two cards.
