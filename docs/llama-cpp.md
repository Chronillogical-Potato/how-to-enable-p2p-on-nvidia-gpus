<a id="llamacpp-across-several-cards"></a>
# llama.cpp across several cards: build it with NCCL

- **What you get:** llama.cpp runs one model across your cards much faster once it is built with
  [NCCL](glossary.md#nccl), NVIDIA's library for moving data between cards. On three RTX 3090s prompts went from 348
  to 1,366 tokens per second, with no patched driver. [P2P](glossary.md#p2p-peer-to-peer-peer-access), the cards
  sending straight to each other, took them to 1,695. Generation went from 32.5 to 51.2 and 54.7. Two cards gain far
  less from NCCL (4 % on two RTX 3090s, 46 % on an RTX 3060 + GTX 1070 Ti): without NCCL, llama.cpp has an all-reduce
  of its own for exactly two cards. Layer split, llama.cpp's default, gains nothing: it does not use NCCL.
- **Who it is for:** anyone who runs llama.cpp on two or more NVIDIA cards and can rebuild it. It works with P2P and
  without, also for cards that cannot have P2P, such as a Tesla V100 beside an RTX 3090.
- **What you need first:** the steps to build and run it are in
  [procedure.md step 15](procedure.md#llamacpp-build-it-with-nccl). This page has how much llama.cpp gains from NCCL
  and P2P, and the tensor-parallel changes of a llama.cpp copy.

## llama.cpp: build it with NCCL

For one model split across several cards (llama.cpp's
[tensor parallelism](glossary.md#tensor-parallel-tensor-split-layer-split), `-sm tensor`), on three or more cards the
biggest single step is not P2P but **llama.cpp built with NCCL**: the cards then add up each layer's results with NCCL
instead of generic copies one after another. With exactly two cards llama.cpp has an all-reduce of its own without
NCCL, so NCCL adds less there. It needs no patched driver and works through system RAM where P2P is not possible. The
rows were measured in November 2026:

| Cards, Qwen3.8-27B Q8_0, `-sm tensor` | without NCCL | with NCCL, through system RAM | with NCCL and P2P |
|---|---|---|---|
| 3x RTX 3090 (one at PCIe 4.0 x4 behind the chipset, two at PCIe 4.0 x8), prompt 2048 / generation, tokens/s ([three cards](three-cards.md#llamacpp-build-it-with-nccl)) | 348 / 32.5 | 1,366 / 51.2 | 1,695 / 54.7 (`NCCL_P2P_LEVEL=SYS`) |
| 3x RTX 3090 on an EPYC 7302, each at PCIe 4.0 x16 on CPU lanes, Qwen3.8-27B **Q4_K_M**, `-ub 2048`, NCCL 2.30.7 from a Python package (outside report, not repeated here, [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)) | 795 / 41.4 | 860 / 67.5 | 2,742 / 72.3 (`NCCL_P2P_LEVEL=PHB` or `SYS`; unset: 848 / 67.2, no P2P) |
| Tesla V100 (PCIe 3.0 x4, chipset slot) + RTX 3090 (PCIe 4.0 x16) (no P2P possible: two generations) | 647 / 34.7 (llama.cpp's own all-reduce) | 720 / 33.2 | |

P2P added 24 % on prompts with one card behind the chipset (first row) and 3.2 times on the outside report's machine
(second row). Those two rows differ in more than the slots: the quantisation, the batch size (`-ub`) and the NCCL
version differ too. Why the second machine gained so much more is not known. NCCL through system RAM gave it 8 %,
where it gave the first machine 3.9 times. With two cards (third row) NCCL alone adds less, and generation does not
gain.

What NCCL added over llama.cpp built without it, on every machine measured:

| Cards | Without NCCL, llama.cpp uses | NCCL's gain on prompts, through system RAM |
|---|---|---|
| 3x RTX 3090, one behind the chipset | generic copies, one after another | 3.9 times (348 -> 1,366) |
| 3x RTX 3090 on an EPYC 7302 (outside report) | generic copies | 8 % (795 -> 860) |
| 2x RTX 3090 on CPU lanes | its own two-card all-reduce | 4 % (1,668 -> 1,729) |
| RTX 3060 + GTX 1070 Ti | its own two-card all-reduce | 46 % |
| Tesla V100 + RTX 3090 | its own two-card all-reduce | 11 % (647 -> 720) |

How to build and run it, with the NCCL settings for your machine:
[procedure.md step 15](procedure.md#llamacpp-build-it-with-nccl).

### More speed: tensor-parallel changes in a llama.cpp copy (experimental)

For cards linked through system RAM, a copy of llama.cpp goes further: on a Tesla V100 + RTX 3090 its changes took
prompts from 715 to 977-984 tokens per second. With P2P they add little.

[Cinderella-Man/llama.cpp-vramshare](https://github.com/Cinderella-Man/llama.cpp-vramshare), branch
`vk-allreduce-shared-vram`, is a copy of llama.cpp from early December 2026 that is not updated any more. It carries
four changes for links through system RAM, measured on the Tesla V100 + RTX 3090
(V100 in a PCIe 3.0 x4 chipset slot, RTX 3090 at PCIe 4.0 x16) with stock NCCL, every perplexity chunk identical:

| llama.cpp, prompt 2048 / generation, tokens/s | V100 + RTX 3090 |
|---|---|
| upstream with NCCL, even split | 715 / 33.2 |
| two all-reduce lanes (`GGML_CUDA_ALLREDUCE=split`: small ones by llama.cpp itself, large ones by NCCL) | 729 / 34.8 |
| + more work on the faster card, `-ts 3/2` (best for generation) | 782 / 37.0-37.3 |
| + `-ub 2048` and the all-reduce overlapped with the next part of the layer (`GGML_META_ASYNC_AR=1`), `-ts 3/1` (best for prompts) | **977-984 / 33.8** |

An [all-reduce](glossary.md#all-reduce) is the step where the cards add up their parts of a layer.

- `-sm tensor` splits **evenly** by default, whatever the cards; a faster card should take more (`-ts`), a card with
  less memory less (item 3 of [procedure.md step 15](procedure.md#llamacpp-build-it-with-nccl)): split for memory
  first, then for speed. One load has one split: `-ts 3/2` for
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
