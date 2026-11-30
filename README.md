# How to enable P2P on NVIDIA GeForce GPUs (Ubuntu 26.04)

A step-by-step guide to **GPU-to-GPU peer-to-peer (P2P) over PCIe** on consumer GeForce cards (tested on two RTX
3090s, on two RTX 3080s, and, with extra steps, on an RTX 2060 + GTX 1650 SUPER and on an RTX 2060 + RTX 3060, two
generations) with Ubuntu 26.04, the
Ubuntu-packaged NVIDIA 615 driver, and CUDA 13.5.

The stock GeForce driver reports no peer access (`cudaDeviceCanAccessPeer` = 0, `nvidia-smi topo -p2p r` = `GNS`), so
CUDA, NCCL, PyTorch and vLLM stage every GPU-to-GPU copy through host RAM. This guide swaps NVIDIA's open **kernel
modules** for a patched build of the same version:
[Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p).
That is a fork of [noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p) (615.71.09 plus
a dynamic BAR1 P2P patch series) with the two fixes Ubuntu 26.04 / Linux 7.0 needs. The userspace driver (libcuda,
nvidia-smi) stays Ubuntu's stock package. Copies then go card to card. Check that they arrive: `nvidia-smi topo -p2p
r` showing `OK` is not proof ([why](docs/compatibility.md#ok-is-not-proof)).

**Running one model across several cards with llama.cpp?** Build llama.cpp with NCCL first: that is the biggest single
step, with or without P2P (three RTX 3090s: 348 -> 1,366 tokens/s on prompts through host RAM, 1,695 with P2P).
[llama.cpp: build it with NCCL](#llamacpp-build-it-with-nccl).

**Field reports and problems** with CUDA P2P go to [this repository's issues](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues);
those about DRMShare, its NCCL fork or the llama.cpp copy to [DRMShare's](https://github.com/Cinderella-Man/drmshare/issues).

## Which path is yours

| Your two cards | Chip | Driver | Follow | Tested here |
|---|---|---|---|---|
| RTX 3080, 3080 Ti, 3090, 3090 Ti | GA102 (Ampere) | the patched open driver, 615.71.09 | [procedure.md](docs/procedure.md) | **verified**: 2x RTX 3090; RTX 3080 12 GB + 10 GB; 3x RTX 3090 on another machine, trial load ([three cards](docs/three-cards.md)); outside reports: 2x RTX 3090 and RTX 3080 Ti + RTX 3090 on Intel X99 boards ([boards](docs/results/outside-reports.md#outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards)) |
| RTX 20 series, GTX 16 series | Turing | the patched driver, plus a bigger memory window at every boot and P2P switched on per card | [procedure.md](docs/procedure.md), then [turing.md](docs/turing.md) | **works, experimental**: RTX 2060 + GTX 1650 SUPER; outside reports: 4x RTX 2080 Ti on an Intel X79 board, 5x RTX 2080 Ti 22 GB on a four-socket server |
| GTX 10 series, P106 / P104 mining cards | Pascal | NVIDIA's stock driver 580, no patch | [pascal-and-volta.md](docs/pascal-and-volta.md) | **verified**: 2x P106-090 |
| Tesla V100 | Volta | NVIDIA's stock driver 580, no patch | [pascal-and-volta.md](docs/pascal-and-volta.md) | **verified**: 2x V100 PCIe 32 GB, on another machine |
| Two generations: RTX 2060 + RTX 3060 | Turing + Ampere | the patched driver; then a patched copy of `libcuda` (CUDA peer access), or the fork's key for writes through the other card's memory window | [procedure.md](docs/procedure.md) (step 4b for the Turing card's window, with [turing.md](docs/turing.md) T2), then [mixed-generations.md](docs/mixed-generations.md) | **works, experimental**: RTX 2060 + RTX 3060; outside report: RTX 2070 + RTX 3060 (CUDA peer access) |
| RTX 3050 to 3070 Ti, RTX 40 series | other Ampere chips, Ada | the patched driver; P2P opt-in per card upstream | [procedure.md](docs/procedure.md), then upstream's [opt-in](https://github.com/Cinderella-Man/geforce-dynbar1-p2p#opt-in-for-other-chips) | not tested |
| RTX 50 series | Blackwell | upstream leaves these to NVIDIA's own driver, which offers BAR1 P2P (untested upstream too). **16 GB cards** (BAR1 only as large as their memory) need static BAR1 forced first, or P2P shows `OK` while copies lose their data ([troubleshooting](docs/troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)) | upstream's [README](https://github.com/Cinderella-Man/geforce-dynbar1-p2p) | not tested here; outside report: RTX 5080 + RTX 5060 Ti 16 GB, `NS` on NVIDIA's 620.73.04, offered (`OK`) with another P2P patch, data not checked yet ([issue #4](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/4)) |

Two cards of **different generations** (say an RTX 3090 with an RTX 2080) get no P2P from CUDA as it is: CUDA itself
refuses peer access between architectures. Two ways around it worked on an RTX 2060 + RTX 3060, byte-exact:
[docs/mixed-generations.md](docs/mixed-generations.md). Two different cards of one generation can work: an RTX 3080
12 GB + 10 GB (one chip, GA102), and an RTX 2060 + GTX 1650 SUPER (two different chips, with a workaround for CUDA).
A Tesla V100 with a GeForce card can use neither, because the V100 needs NVIDIA's closed driver: for that pair, and
the other cases P2P cannot cover, see [When P2P is not possible](#when-p2p-is-not-possible-drmshare) below.

Whatever the cards, the **motherboard** decides whether the traffic gets through and how fast: both cards on CPU lanes
is best, a chipset slot works with limits, cheap PCIe switches do not work, and on a server with several CPU sockets
the cards that exchange data belong on one socket. What is known per board, and how to check
yours: [docs/boards.md](docs/boards.md).

### Which setup, as a picture

One picture for running one LLM across several cards (llama.cpp, vLLM) and for training (PyTorch DDP): the same
questions, the results of each side by side at the bottom. Answer the questions from the top; the first YES names the
fastest setup. CUDA P2P where it is possible (this guide), memory
sharing with [DRMShare](https://github.com/Cinderella-Man/drmshare) and its NCCL fork where it is not, plain NCCL
through system RAM where neither works. Source: [docs/assets/which-setup](docs/assets/which-setup) (`gen.py`).

[![Running or training LLMs on two or more NVIDIA GPUs: which setup?](docs/assets/which-setup/which-setup.png)](docs/assets/which-setup/which-setup.png)

**Or let your machine answer.** [tools/which-setup.py](tools/which-setup.py) asks the same questions of the machine it
runs on: each card's generation, where it sits (CPU lanes, the chipset, a switch), BAR1, the IOMMU, whether CUDA offers
P2P between each pair now, whether DRMShare's option is loaded (by hand or at every boot). It names the setup for each
pair and lists the steps, each marked done or to do. It also checks the software against your cards: cards the driver
does not run (a Tesla V100 under the open modules), the driver branch (the closed 580 for Volta, Pascal and Maxwell),
every CUDA toolkit installed (CUDA 13 cannot build for those cards) and PyTorch (`--python <venv>/bin/python`: does it
have kernels for every card?). For what is left it prints Ubuntu's commands, to run yourself. It changes nothing;
Python 3 is all it needs.

```bash
curl -sO https://raw.githubusercontent.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/main/tools/which-setup.py && python3 which-setup.py
```

`python3 which-setup.py --test` also copies 64 MiB each way between every pair CUDA offers P2P for and checks every
byte: CUDA saying `OK` does not prove the data arrives ([`OK` is not proof](docs/compatibility.md#ok-is-not-proof)).

<a id="when-p2p-is-not-possible-hidden-gem"></a>

## When P2P is not possible: DRMShare

Use P2P whenever your pair has a route in the table above: it works for every CUDA program (NCCL, PyTorch, vLLM) and
needs no change to them (on an Intel CPU, NCCL needs one variable,
[`NCCL_P2P_LEVEL=PHB`](docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access); with every card on
CPU lanes, [`NCCL_P2P_READ_ENABLE=1`](docs/troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1) makes it faster). For the cases below, where no P2P route exists or none fits, the companion repository
**[DRMShare](https://github.com/Cinderella-Man/drmshare)** (formerly Hidden GEM; experimental, like everything in it) shares video memory between the two cards instead: one opt-in option in `nvidia-drm` on
NVIDIA's own driver (580, 595 or 615), no patched driver and no patched `libcuda`. It is **not P2P**: only Vulkan
programs can use it, and llama.cpp can, for one model split across both cards. CUDA programs keep going through host
RAM, unless they talk through DRMShare's NCCL fork ([nccl.md](https://github.com/Cinderella-Man/drmshare/blob/main/docs/nccl.md)),
which since 2026-11-29 also serves programs with one process per GPU (PyTorch DDP, vLLM). Where a P2P route exists,
take it: it needs no fork and is the fastest on small transfers (an LLM writing its answer). On large transfers the
fork came close to real P2P when writing into the other card (94-99 % on three RTX 3090s), and between two RTX 3090s
on CPU lanes, where it chooses to read from the other card instead, it passed P2P: 107 % on vLLM's prompts, 103-104 %
in GPT training, 95-98 % writing the answer
([read or write mode](https://github.com/Cinderella-Man/drmshare/blob/main/docs/nccl.md#read-or-write-mode-chosen-by-the-fork)).
Stock NCCL over P2P gets the same there by reading too: `NCCL_P2P_READ_ENABLE=1`, for cards on CPU lanes only
([troubleshooting](docs/troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).

| Your situation | Why P2P does not fit | DRMShare, tested |
|---|---|---|
| A Tesla V100 with a GeForce card | the V100 runs only on NVIDIA's closed driver 580 (this guide's patched driver cannot run it), and CUDA refuses peer access between two architectures | V100 + RTX 3090, V100 + RTX 3080, V100 + RTX 2060, V100 + GTX 1070 Ti, on 580 |
| A Pascal card (GTX 10, P106) with a card of another generation | the same: Pascal runs only on 580, and CUDA refuses peer access between two architectures | Volta + Pascal (V100 + GTX 1070 Ti); Pascal with Turing or Ampere not tested |
| Two generations of Turing or newer (for example RTX 2060 + RTX 3060), on NVIDIA's stock driver | the routes of [mixed-generations.md](docs/mixed-generations.md) need this guide's patched driver, plus a patched copy of `libcuda` or root | RTX 2060 + RTX 3060 on 580, 595 and 615 |
| Your program uses Vulkan, not CUDA (llama.cpp's Vulkan backend) | P2P only reaches CUDA programs | llama.cpp tensor parallel with the all-reduce through shared video memory: same results; faster on V100 + RTX 3090 (prompts +18 %), not on RTX 2060 + RTX 3060. Together with this guide's patched driver: not tested |

DRMShare does not get around the board: where the board does not carry peer traffic (the switches of mining boards),
nothing arrives either way ([docs/boards.md](docs/boards.md)).

## llama.cpp: build it with NCCL

For one model split across several cards (llama.cpp's tensor parallelism, `-sm tensor`), the biggest single step is
not P2P but **llama.cpp built with NCCL**: the cards then add up each layer's results with NCCL instead of generic
copies one after another. It needs no patched driver and works through host RAM where P2P is not possible:

| Cards, Qwen3.8-27B Q8_0, `-sm tensor` | without NCCL | with NCCL, through host RAM | with NCCL and P2P |
|---|---|---|---|
| 3x RTX 3090 (one at PCIe 4.0 x4 behind the chipset, two at PCIe 4.0 x8), prompt 2048 / generation, tokens/s ([three cards](docs/three-cards.md#llamacpp-build-it-with-nccl)) | 348 / 32.5 | 1,366 / 51.2 | 1,695 / 54.7 (`NCCL_P2P_LEVEL=SYS`) |
| 3x RTX 3090 on an EPYC 7302, each at PCIe 4.0 x16 on CPU lanes, Qwen3.8-27B **Q4_K_M**, `-ub 2048` (outside report, [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)) | 795 / 41.4 | 860 / 67.5 | 2,742 / 72.3 (`NCCL_P2P_LEVEL=PHB` or `SYS`; unset: 848 / 67.2, no P2P) |
| Tesla V100 (PCIe 3.0 x4, chipset slot) + RTX 3090 (PCIe 4.0 x16) (no P2P possible: two generations) | 647 / 34.7 (llama.cpp's own all-reduce) | 720 / 33.2 | |

1. **NCCL**: install NVIDIA's packages, or build it ([NVIDIA/nccl](https://github.com/NVIDIA/nccl): `make src.build
   NVCC_GENCODE="-gencode=arch=compute_86,code=sm_86"` with your cards' compute capabilities). A Tesla V100 needs a CUDA
   12 toolkit and an NCCL built with it: CUDA 13 dropped Volta.
2. **llama.cpp**: `cmake -B build -DGGML_CUDA=ON -DNCCL_ROOT=<nccl>/build` (NCCL is on by default, `GGML_CUDA_NCCL=ON`).
   CMake must print `Found NCCL`; when it finds none it builds without, saying only `NCCL not found, performance for
   multiple CUDA GPUs will be suboptimal`.
3. **Run with `-sm tensor`.** On Linux llama.cpp then adds up through NCCL by default (`GGML_CUDA_ALLREDUCE` picks
   another way). With P2P on an AMD CPU and three or more cards, NCCL needs `NCCL_P2P_LEVEL=PHB` (one socket) or `SYS`
   ([troubleshooting](docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). With P2P and every
   card on CPU lanes (none behind the chipset), also `NCCL_P2P_READ_ENABLE=1`: the cards read from each other instead
   of writing, about 6 % faster on two RTX 3090s ([troubleshooting](docs/troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)); with a
   card behind the chipset leave it off (43 % slower there).
   **Cards with different amounts of memory need `-ts` too**: `-sm tensor` gives every card an equal share of each
   layer (the default layer split divides by free memory instead), so the smaller card fills up first, and llama.cpp's
   automatic fit (`--fit`, on by default in `llama-server`) does not handle `-sm tensor`. Split by memory, in the order
   llama.cpp lists the devices when it starts: `-ts 12/8` for a 12 GB card first and an 8 GB card second (`llama-bench`
   separates the numbers with `/`, `llama-server` with `,`). An outside report with an RTX 3060 12 GB and an RTX 2070
   8 GB ran out of memory on the 8 GB card with Qwen3-30B-A3B (17.3 GiB) at the even split
   ([#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6)); a split by memory was not tried there.

NCCL matters most from three cards on. With two cards llama.cpp's own two-card all-reduce comes close (two RTX 3090s
on CPU lanes, prompt 2048 / generation: 1,668 / 42.8 without NCCL, 1,818 / 42.1 with NCCL and P2P). And only
`-sm tensor` uses it: llama.cpp's default layer split passes each card's output to the next and adds nothing up.

### More speed: tensor-parallel changes in a llama.cpp copy (experimental)

[Cinderella-Man/llama.cpp-drmshare](https://github.com/Cinderella-Man/llama.cpp-drmshare), branch
`vk-allreduce-shared-vram`, carries four changes for links through host memory, measured on the Tesla V100 + RTX 3090
(V100 in a PCIe 3.0 x4 chipset slot, RTX 3090 at PCIe 4.0 x16) with stock NCCL, every perplexity chunk identical:

| llama.cpp, prompt 2048 / generation, tokens/s | V100 + RTX 3090 |
|---|---|
| upstream with NCCL, even split | 715 / 33.2 |
| two all-reduce lanes (`GGML_CUDA_ALLREDUCE=split`: small ones by llama.cpp itself, large ones by NCCL) | 729 / 34.8 |
| + more work on the faster card, `-ts 3/2` (best for generation) | 782 / 37.0-37.3 |
| + `-ub 2048` and the all-reduce overlapped with the next part of the layer (`GGML_META_ASYNC_AR=1`), `-ts 3/1` (best for prompts) | **977-984 / 33.8** |

- `-sm tensor` splits **evenly** by default, whatever the cards; a faster card should take more (`-ts`), a card with
  less memory less (step 3 above): split for memory first, then for speed. One load has one split: `-ts 3/2` for
  chat, `-ts 3/1` for long prompts on this pair. This copy warns when it loads without `-ts` on cards whose free memory
  differs by more than 10 %, and prints a split by memory.
- The overlap cuts each layer's work into token chunks (Qwen3.5 / 3.8-family models so far) and needs `-ub 1024` or
  more; NCCL's bf16 threshold can go to 0 on such links (`GGML_CUDA_NCCL_BF16_MIN_NE=0`).
- Tested on one pair for one evening; the changes are new. Moving the data is still half of the prompt time on this
  pair, so a faster link helps most.
- **With P2P they add little.** On three RTX 3090s with P2P the gain comes from upstream's own `-ub 2048` (+8-11 % on
  prompts), and for a mixture-of-experts model from tensor split (Qwen3.8-Flash-Next +34 % on prompts over the default
  layer split): tuned settings and server commands in [three-cards.md](docs/three-cards.md#llamacpp-the-fastest-settings).
- **Speculative decoding** adds more to generation on the same cards: Qwen3.8-27B 55 -> 92.9 tokens/s with its own
  MTP layer (tensor split, P2P still worth 9 % there), Qwen3.8-Flash-Next 75.8 -> 112.6 with a DFlash2 draft (layer
  split, which costs prompt speed): [three-cards.md](docs/three-cards.md#llamacpp-speculative-decoding).

## Documents

| | |
|---|---|
| [docs/procedure.md](docs/procedure.md) | **The procedure.** From a fresh Ubuntu 26.04 install to P2P working, with a check after each step. |
| [docs/turing.md](docs/turing.md) | **Turing cards (RTX 20 / GTX 16), experimental.** The extra steps they need: a bigger memory window at every boot, P2P switched on per card, and a CUDA workaround for two different chips. |
| [docs/mixed-generations.md](docs/mixed-generations.md) | **Two generations: RTX 2060 (Turing) + RTX 3060 (Ampere), experimental.** CUDA refuses P2P between architectures; two ways around it, with every step: a patched copy of `libcuda` (CUDA peer access, so NCCL and PyTorch use P2P), or writes through the other card's memory window with the fork's `RMPeerIoMemBar1` key. |
| [drmshare](https://github.com/Cinderella-Man/drmshare) | **When P2P is not possible: DRMShare**, in its own repository ([which cases](#when-p2p-is-not-possible-drmshare)). Memory sharing, not CUDA P2P: one opt-in option in `nvidia-drm` on NVIDIA's own drivers 580, 595 and 615 lets Vulkan on one card import the other's video memory through a dma-buf. Tesla V100 with an RTX 3090, RTX 2060 or GTX 1070 Ti; an RTX 2060 with an RTX 3060. Byte-exact, as fast as CUDA P2P in the same slots, and llama.cpp runs Qwen tensor-parallel across both cards. |
| [docs/pascal-and-volta.md](docs/pascal-and-volta.md) | **Pascal (GTX 10, P106) and Volta (V100)**, on NVIDIA's stock driver 580, no patch. Both get P2P with the IOMMU in passthrough mode, on a board that routes the traffic: two V100s, two P106-090s in the test rig, and Tesla P40s on an Intel X99 board (outside report). Without passthrough, data is silently lost, on AMD and Intel alike. |
| [docs/boards.md](docs/boards.md) | **Boards and slots**: what is known per motherboard (CPU lanes, chipset slots, mining-board switches), which traffic gets through, and how to check yours. |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Each failure hit on the way, with its cause and fix. The big one: Ubuntu's udev rules reloading the stock driver every few seconds. |
| [docs/three-cards.md](docs/three-cards.md) | **Three or more cards: three RTX 3090s**, one behind the chipset, on another machine. What differs from two cards: every card listed, a large BAR1 even for cards whose vBIOS has no Resizable BAR, and fork commit `b70b69c` for peer access between all cards at once (old and new build compared). |
| [docs/benchmarks.md](docs/benchmarks.md) | P2P on vs off with NVIDIA's tools (`p2pBandwidthLatencyTest`, `nvbandwidth`, NCCL): how to run them, and the test rig's numbers. |
| [benchmarks/vllm](benchmarks/vllm/README.md) | **A language model on both cards**: vLLM with tensor parallel 2 on Qwen3, P2P off vs on, with every script and raw result. On the Turing pair P2P made generation 1 % faster, and vLLM's custom all-reduce reset the machine (possibly because of the two different chips, or the card behind the chipset). |
| [docs/security-review.md](docs/security-review.md) | What is in the fork beyond NVIDIA's official source, and whether it is safe to load. |
| [docs/test-rig-session.md](docs/results/test-rig-session.md) | What was actually done on the test rig, reconstructed from shell history and logs, dead ends included. |
| [tools/](tools) | `which-setup.py` (which setup fits the cards in this machine: the pictures above as one command, P2P checked byte for byte with `--test`). `vllm-volta` (vLLM tensor parallelism with a Tesla V100 beside newer cards: a process per card, the V100's through volta-forever: [pascal-and-volta.md](docs/pascal-and-volta.md)). Seven small CUDA programs (peer access matrix, P2P bandwidth, host-GPU bandwidth, peer access patterns, data checked, that find traffic a pair cannot carry, P2P through I/O memory for pairs CUDA will not pair, a copy through system memory as the baseline, and how much each card can allocate with every other card mapping it), the two Turing helpers in [tools/turing](tools/turing), a boot service for cards on PCIe x1 risers in [tools/riser](tools/riser) ([troubleshooting](docs/troubleshooting.md#cards-fall-off-the-bus-after-p2p-loadsh-xid-79)), plus NVIDIA's `cuda-samples`, `nvbandwidth`, `nccl` and `nccl-tests`, and aikitoria's `open-gpu-kernel-modules` (for its `libcuda` patch) as pinned submodules. |

## The procedure in short

For RTX 30 cards (GA102). Turing cards need the extra steps in [docs/turing.md](docs/turing.md). Pascal and Volta cards
use NVIDIA's stock driver instead: [docs/pascal-and-volta.md](docs/pascal-and-volta.md).

1. BIOS ([procedure step 1](docs/procedure.md#1-bios)): **Above 4G Decoding on** (without it no BAR1 above 256 MB, so
   no P2P), Resizable BAR (*Re-Size BAR Support*) on if the BIOS has it, Secure Boot off. BAR1 must be at least VRAM: a
   card left at 256 MB (no Resizable BAR in the BIOS or in its vBIOS) gets its window from geforce-bar1-resize at every
   boot, without flashing ([procedure step 4b](docs/procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory)).
2. Ubuntu 26.04, then **`nvidia-driver-615-open`**. Not the `595` that `ubuntu-drivers` recommends. Hold the 615
   packages.
3. Kernel command line `iommu=pt` (IOMMU passthrough; Intel: `intel_iommu=on iommu=pt`). CUDA Toolkit 13.5 (`cuda-toolkit-13-5` only).
4. Clone the fork (pinned to `13533a2`), install `pahole`, run `make modules`.
5. Set `RMForceStaticBar1=0` for each card in modprobe.d. Set the card addresses and build path in `contrib/config.sh`.
6. **Disable the `remove` rules in udev's `71-nvidia.rules` and mask `nvidia-persistenced`.** Otherwise udev puts the
   stock driver back right after the swap.
7. Stop the desktop, run `p2p-load.sh`, run `p2p-check.sh --integrity`. The result must be `ALL PASS`.
8. Keep the NVIDIA driver out of the initramfs (needed on a fresh 26.04 install), put the udev rules and
   `nvidia-persistenced` back to default (they are only needed for the swap), then run `p2p-install.sh` and reboot, so
   the patched modules load at every boot.
9. DRMShare too (memory sharing, the NCCL fork's DRMShare transport)? Put its `nvidia-drm` change into this build
   before step 8, and give the programs that use it the `render` group
   ([procedure step 16c](docs/procedure.md#16c-drmshare-too-one-build-one-install)).

## Disclaimer

This loads an **experimental, patched kernel driver**. It can hang the machine or corrupt GPU memory. The upstream
project has verified it only on RTX 3080 20GB pairs; other GA102 cards are "on by default, untested" there, and Turing
cards are opt-in. Use at your own risk, run the integrity test on your own pair, and keep a way back to stock
(`p2p-fallback.sh`).

## Credits

- [noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p): the patched driver and its
  scripts, which [the fork](https://github.com/Cinderella-Man/geforce-dynbar1-p2p) builds on. It in
  turn builds on the P2P work of tinygrad, aikitoria, Duanyll and dingiv (see its README).
- [noon-at-cgn/geforce-bar1-resize](https://github.com/noon-at-cgn/geforce-bar1-resize): enlarges the Turing cards'
  memory window at every boot ([docs/turing.md](docs/turing.md)); this guide uses [the fork](https://github.com/Cinderella-Man/geforce-bar1-resize), which carries
  fixes since.
- [aikitoria/open-gpu-kernel-modules](https://github.com/aikitoria/open-gpu-kernel-modules): the `libcuda` patch
  script that lets CUDA pair two GPU generations ([docs/mixed-generations.md](docs/mixed-generations.md)).
- Christian König and the [amdgpu](https://sources.debian.org/src/linux/6.19.6-2/drivers/gpu/drm/amd/amdgpu/amdgpu_dma_buf.c)
  developers: the dma-buf technique behind [drmshare](https://github.com/Cinderella-Man/drmshare), whose own credits name the llama.cpp work it builds on.
- [cmp50hx-unlock](https://github.com/xrip/cmp50hx-unlock): the earlier same-chip Turing P2P report (TU102), with a
  different route to large windows.
- [Ubsefor](https://github.com/Ubsefor/open-gpu-kernel-modules/commit/0e23c574b430c27d7b5ae394bc6ca488aff346cd): the
  CXL build fix for Linux 7.0.
- [NVIDIA open-gpu-kernel-modules](https://github.com/NVIDIA/open-gpu-kernel-modules): the driver, dual MIT/GPLv2.

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="ok-is-not-proof"></a>`OK` is not proof | [docs/compatibility.md](docs/compatibility.md#ok-is-not-proof) |
| <a id="status"></a>Status | [docs/compatibility.md](docs/compatibility.md#status) |
| <a id="what-p2p-changed-on-that-rig"></a>What P2P changed on that rig | [docs/results/README.md](docs/results/README.md#what-p2p-changed-on-that-rig) |
