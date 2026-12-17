# RTX 5070 Ti + RTX 5060 Ti 16 GB on an MSI MPG X570, two different RTX 50 chips (works)

**In short:** an RTX 5070 Ti and an RTX 5060 Ti, two different Blackwell chips, with the smaller card in a PCIe 4.0 x4
slot. With static BAR1 forced on each card and the [chip shim](../docs/glossary.md#the-shim-the-patched-copy-of-libcuda),
every copy pattern arrived right. llama.cpp built with NCCL read 4,096-token prompts 16 % faster over P2P than with
NCCL's P2P off, and generated 3 % faster. Built without NCCL, llama.cpp gained nothing.

| | |
|---|---|
| Result | works |
| CPU | AMD (model not reported) |
| Board | MSI MPG X570 (AMD X570) |
| Cards | RTX 5070 Ti 16 GB (GB203) in a PCIe 4.0 x16 slot; RTX 5060 Ti 16 GB (GB206) in a PCIe 4.0 x4 slot |
| Switches, splitters, cables | none |
| Software | Arch Linux; NVIDIA's open driver with the P2P patch applied by [privacydied/nvidia-p2p-dkms-hook](https://github.com/privacydied/nvidia-p2p-dkms-hook) (not this guide's build); static BAR1 forced on each card, `RMIncreaseRsvdMemorySizeMB` 24 (RTX 5070 Ti) and 18 (RTX 5060 Ti); the chip shim, `P2P_CHIP_IMPL_MAP=0x1b0:0x3:0x6` (either direction worked) |
| Who, when | [Billith](https://github.com/Billith), in [issue 4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4#issuecomment-7422653763), 2026-12-04, the llama.cpp numbers 2026-12-11 and 2026-12-12; not reproduced here |

**Result.**

- `tools/p2p_patterns` printed `DATA OK` in every mode, at 4.3-6.5 GB/s: what the x4 slot carries.
- llama.cpp, Qwen3.8-27B UD-Q6_K_M, tensor split across both cards (`-sm tensor -ts 1/1`), tokens per second, three
  repetitions:

| llama.cpp | Prompt, 4,096 tokens | Generation |
|---|---|---|
| built without NCCL, P2P on / off | 1,023 / 1,020 | 33.40 / 33.45 |
| built with NCCL, P2P on | **1,291** | **32.21** |
| built with NCCL, NCCL's P2P off (`NCCL_P2P_DISABLE=1`) | 1,111 | 31.26 |

- The reporter's own engine (Basalt, which has no tensor split) ran the same with and without P2P.

**On the way:** the first llama.cpp build had no NCCL (the NCCL package was missing), and P2P then gained nothing.
`RMPcieP2PType` was not set: this driver patch sets the kind of P2P in its code.

**Not tested:** the [integrity test](../docs/glossary.md#integrity-test), which needs this guide's patched driver;
vLLM.
