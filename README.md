# How to enable P2P on NVIDIA GeForce GPUs (Ubuntu 26.04)

This guide turns on GPU-to-GPU peer-to-peer (P2P) over PCIe for GeForce cards on Ubuntu 26.04. With P2P, one card
copies straight into the other's memory instead of through host RAM. CUDA, NCCL, PyTorch and vLLM then use it with no
change. It was tested and works on two RTX 3090s and on two RTX 3080s. Turing cards and pairs of two generations work
too, and are marked experimental.

## Which path is yours

`tools/which-setup.py` looks at your cards and the slots they sit in. It tells you which setup fits each pair of cards
and lists the steps left. It changes nothing:

```bash
curl -sO https://raw.githubusercontent.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/main/tools/which-setup.py && python3 which-setup.py
```

### Which setup, as a picture

The same questions as a picture, for running and for training LLMs, with each setup's results at the bottom. The
first YES names the fastest setup: CUDA P2P where it is possible, VRAMShare and its NCCL fork where it is not, plain NCCL
through system RAM where neither works.

[![Running or training LLMs on two or more NVIDIA GPUs: which setup?](docs/assets/which-setup/which-setup.png)](docs/assets/which-setup/which-setup.png)

<a id="documents"></a><a id="the-procedure-in-short"></a><a id="llamacpp-build-it-with-nccl"></a><a id="more-speed-tensor-parallel-changes-in-a-llamacpp-copy-experimental"></a>
## Set it up

[docs/procedure.md](docs/procedure.md) takes you from a fresh Ubuntu 26.04 install to P2P working and your programs
using it, with a check after each step. [Its first section](docs/procedure.md#the-procedure-in-short) is the whole
procedure in nine lines. It covers RTX 30 cards, Turing cards, pairs of two generations and three or
more cards: where a step differs, a box marked for those cards says so. It ends with llama.cpp built with NCCL, the
biggest single step for one model across several cards: on three RTX 3090s that took prompts from about 350 to 1,370
tokens/s through host RAM, and to 1,700 with P2P.

Pascal (GTX 10, P106) and Volta (Tesla V100) cards run on NVIDIA's own driver 580, with no patch: follow
[pascal-and-volta.md](docs/pascal-and-volta.md) instead. If the script or the picture names VRAMShare, see
[below](#when-p2p-is-not-possible-vramshare).

Whatever the cards, the **motherboard** decides whether the traffic gets through and how fast: [boards.md](docs/boards.md).

## `OK` is not proof

`OK` from `nvidia-smi topo -p2p r` means only that the driver offers P2P for that pair. It does not mean that the data
arrives, nor that P2P is faster than host RAM. So far `OK` was wrong in eight cases, most of them without any error
([the list](docs/compatibility.md#ok-is-not-proof)). This guide says **offered** for `OK`, and **verified** only once
the data was checked.

What does prove it: the data, checked, as the integrity test does ([procedure step 14](docs/procedure.md#14-integrity-test),
`ALL PASS`), and a speed the link can carry. With another driver, [`tools/p2p_patterns.cu`](tools/p2p_patterns.cu)
checks the data with only `nvcc`. For NCCL, PyTorch and vLLM, also look at NCCL's `via` line: NCCL can still go
through host RAM ([troubleshooting](docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

<a id="when-p2p-is-not-possible-hidden-gem"></a>

<a id="when-p2p-is-not-possible-drmshare"></a>
## When P2P is not possible: VRAMShare

Use P2P whenever your pair has a route above: it works for every CUDA program. Where no route exists or none fits, the
companion repository **[VRAMShare](https://github.com/Cinderella-Man/vramshare)** shares video memory between the cards
instead. It is one opt-in option in `nvidia-drm` on NVIDIA's own driver 580, 595 or 615, with no patched driver and no
patched `libcuda`. VRAMShare is experimental. It is not P2P: Vulkan programs use it directly, and CUDA programs through
its NCCL fork, PyTorch and vLLM included.

VRAMShare is for:

- **a Tesla V100 or a Pascal card with a card of another generation.** These run only on NVIDIA's closed driver 580,
  and CUDA refuses peer access between two architectures.
- **two generations of Turing or newer on NVIDIA's stock driver.** This guide's routes for them need the patched
  driver, plus a patched copy of `libcuda` or root.
- **programs that use Vulkan rather than CUDA**, such as llama.cpp's Vulkan backend.

VRAMShare does not get around the board: where the board drops peer traffic, nothing arrives either way. What VRAMShare
tested: [compatibility.md](docs/compatibility.md#when-p2p-is-not-possible-what-vramshare-tested). How its NCCL fork
compares with P2P: [results](docs/results/README.md#vramshares-nccl-fork-against-p2p).

<a id="what-p2p-changed-on-that-rig"></a>
## What P2P changed on the test rig

On the test rig one card sits in a PCIe 3.0 x4 chipset slot, which caps every route between the two cards. There P2P
cut the start of a copy from 19 to 1.5 µs and raised NCCL's all-reduce from 1.9 to 2.75 GB/s, with 0 errors in 1.5 TB
of test copies. Two cards on PCIe 4.0 x8 CPU lanes copied 13 GB/s. These are speeds of the data exchange, not of a
whole workload: on the Turing pair vLLM generated 1 % faster. Every number: [docs/results](docs/results/README.md) and
[docs/benchmarks.md](docs/benchmarks.md).

## Status

- **Verified:** the whole procedure on a fresh Ubuntu 26.04.1 install, followed in order by a reader with only this
  repository. The integrity test passed on both RTX 30 pairs, 1.4 TiB byte-exact. The boot install brings P2P back
  after every reboot.
- **Experimental:** Turing cards, and pairs of two generations.
- **Every setup and outside report**, with its result: [compatibility.md](docs/compatibility.md#status).

## More documentation

- **Look up**: [troubleshooting](docs/troubleshooting.md), [boards](docs/boards.md),
  [compatibility](docs/compatibility.md) (every setup tried, outside reports included),
  [how the patched driver works](docs/how-it-works.md), [security review](docs/security-review.md).
- **Background and results per setup**: [Turing](docs/turing.md), [two generations](docs/mixed-generations.md),
  [three or more cards](docs/three-cards.md), [llama.cpp](docs/llama-cpp.md).
- **Evidence**: [results](docs/results/README.md), [benchmarks](docs/benchmarks.md),
  [vLLM](benchmarks/vllm/README.md), [what changed when](CHANGELOG.md), the [tools](tools/README.md).

## How it works, in short

NVIDIA's stock GeForce driver offers no peer access: `nvidia-smi topo -p2p r` says `GNS`, and `cudaDeviceCanAccessPeer`
returns 0. The guide swaps NVIDIA's open kernel modules for a patched build of the same version, 615.71.09:
[Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p). That is a fork of
[noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p) with the two fixes Ubuntu 26.04
and Linux 7.0 need. The user-space driver (`libcuda`, `nvidia-smi`) stays Ubuntu's own package.

It uses Ubuntu 26.04's packaged NVIDIA driver 615 and CUDA 13.5, and was tested on two RTX 3090s, two RTX 3080s, an RTX
2060 + GTX 1650 SUPER (Turing) and an RTX 2060 + RTX 3060 (two generations). Pascal and Volta cards get P2P from
NVIDIA's own driver 580.

## Problems and reports

CUDA P2P, the patched driver and the patched copy of `libcuda`:
[this repository's issues](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues). VRAMShare, its
NCCL fork and the llama.cpp copy: [VRAMShare's issues](https://github.com/Cinderella-Man/vramshare/issues).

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
  developers: the dma-buf technique behind [vramshare](https://github.com/Cinderella-Man/vramshare), whose own credits name the llama.cpp work it builds on.
- [cmp50hx-unlock](https://github.com/xrip/cmp50hx-unlock): the earlier same-chip Turing P2P report (TU102), with a
  different route to large windows.
- [Ubsefor](https://github.com/Ubsefor/open-gpu-kernel-modules/commit/0e23c574b430c27d7b5ae394bc6ca488aff346cd): the
  CXL build fix for Linux 7.0.
- [NVIDIA open-gpu-kernel-modules](https://github.com/NVIDIA/open-gpu-kernel-modules): the driver, dual MIT/GPLv2.
