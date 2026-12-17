<a id="outside-report-rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf"></a>
# RTX 3060 + RTX 3090 on an Intel Core i9-10900KF, both in CPU slots (does not work)

**In short:** the first Intel desktop CPU reported here. Its two CPU slots pass one card's writes into the other card's
memory but not its reads, so CUDA's peer access, which needs both, is impossible on any driver. This guide's patched
driver refused the pair, as designed. Forced to allow writes only, the driver said yes, but CUDA still gave no peer
access. What worked instead was [VRAMShare](https://github.com/Cinderella-Man/vramshare), which writes only on such a
CPU: llama.cpp's prompts 11-13 % faster and NCCL 1.5 times as fast as through system RAM. Why, and what to do on such
a machine: [intel.md](../docs/intel.md).

| | |
|---|---|
| Result | does not work |
| CPU | Intel Core i9-10900KF (Comet Lake) |
| Board | Alienware, board 0N43JM (Intel Z490 class) |
| Cards | RTX 3060 12 GB (GA106) and RTX 3090 24 GB (GA102), each in a CPU slot at PCIe 3.0 x8 (root ports `00:01.0` and `00:01.1`) |
| Switches, splitters, cables | none |
| Machine | Alienware, Intel Core i9-10900KF (Comet Lake, 10th generation); IOMMU in passthrough (`intel_iommu=on iommu=pt`) |
| Software | Ubuntu 26.04, kernel 7.0; this guide's patched driver 620.73.04, built and installed by the reader with the procedure |
| Who, when | [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10), 2026-12-14; the reader then lent the machine and I ran the tests over SSH, 2026-12-15 |

**Result:**

- **The install was clean.** Both memory windows large enough, zero errors in the kernel log, `p2p-check.sh`
  `SETUP OK`. `nvidia-smi topo -p2p r` said `TNS` both ways: the driver's refusal for this CPU, as designed.
- **Writes cross, reads do not.** With VRAMShare's copy test, each card wrote 64 MiB into the other at 6.6 GB/s, every
  word right. Every word read across came back as `0xffffffff` (1,048,576 of 1,048,576), at an impossible 10 GB/s, with
  no line in the kernel log and no PCIe error report.
- **No P2P with writes only.** Loaded with `NVreg_RegistryDwords=ForceP2P=0x10` (writes forced on, reads not),
  `nvidia-smi topo -p2p w` said `OK`, but `cudaDeviceCanAccessPeer` stayed 0 both ways, and NVIDIA's NCCL logged that
  P2P is disabled. The driver was put back without it. Reads forced on too was not run: every read would be wrong.
- **VRAMShare** (its `nvidia-drm` built from the same patched tree, its NCCL fork from commit `2be69edb`), against
  NVIDIA's NCCL through system RAM: NCCL's all-reduce 6.0 against 4.0 GB/s; llama.cpp's tensor split with Qwen3.8-27B
  Q4_K_M 1,140-1,190 against 1,025-1,060 prompt tokens/s (+11-13 %) and 40.0 against 38.6 generated; Qwen4-35B-A3B
  +7 % on prompts, +5 % generated; PyTorch training a GPT model of 350M parameters +6.5 %. Every result was checked: 0
  wrong. VRAMShare's report has every number:
  [its results](https://github.com/Cinderella-Man/vramshare/blob/main/reports/core-i9-10900kf_alienware-0n43jm_rtx3060_rtx3090.md).
- llama.cpp's default layer split needs no P2P: it read 8K-token prompts fastest of all here (1,660 tokens/s) and was
  the fastest at everything on the mixture-of-experts model.

**On the way:** the reader's first copy test was a modified one that asked for a CPU mapping of the other card's
memory; the driver refuses that on any machine. The repository's own test, unmodified, gave the result above.

**Not tested:** NVLink, a PCIe switch card, a card behind the chipset, three or more cards, other Intel generations.
