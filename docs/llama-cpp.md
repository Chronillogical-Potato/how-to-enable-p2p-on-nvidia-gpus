# llama.cpp across several cards

For one model split across several cards. With P2P, or through host RAM where P2P is not possible.

## llama.cpp: build it with NCCL

For one model split across several cards (llama.cpp's tensor parallelism, `-sm tensor`), the biggest single step is
not P2P but **llama.cpp built with NCCL**: the cards then add up each layer's results with NCCL instead of generic
copies one after another. It needs no patched driver and works through host RAM where P2P is not possible:

| Cards, Qwen3.8-27B Q8_0, `-sm tensor` | without NCCL | with NCCL, through host RAM | with NCCL and P2P |
|---|---|---|---|
| 3x RTX 3090 (one at PCIe 4.0 x4 behind the chipset, two at PCIe 4.0 x8), prompt 2048 / generation, tokens/s ([three cards](three-cards.md#llamacpp-build-it-with-nccl)) | 348 / 32.5 | 1,366 / 51.2 | 1,695 / 54.7 (`NCCL_P2P_LEVEL=SYS`) |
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
   ([troubleshooting](troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). With P2P and every
   card on CPU lanes (none behind the chipset), also `NCCL_P2P_READ_ENABLE=1`: the cards read from each other instead
   of writing, about 6 % faster on two RTX 3090s ([troubleshooting](troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)); with a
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
  layer split): tuned settings and server commands in [three-cards.md](three-cards.md#llamacpp-the-fastest-settings).
- **Speculative decoding** adds more to generation on the same cards: Qwen3.8-27B 55 -> 92.9 tokens/s with its own
  MTP layer (tensor split, P2P still worth 9 % there), Qwen3.8-Flash-Next 75.8 -> 112.6 with a DFlash2 draft (layer
  split, which costs prompt speed): [three-cards.md](three-cards.md#llamacpp-speculative-decoding).
