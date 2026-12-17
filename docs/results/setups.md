<a id="results-per-setup"></a>
# What I measured on my own machines, setup by setup

- **What you find here:** the exact numbers behind [turing.md](../turing.md),
  [mixed-generations.md](../mixed-generations.md) and [three-cards.md](../three-cards.md): two RTX 20 / GTX 16
  cards, two cards of different [generations](../glossary.md#card-generations), three RTX 3090s, and what was tried
  and did not work.
- **In short:** [P2P](../glossary.md#p2p-peer-to-peer-peer-access), the direct route between two cards, was as fast
  on an RTX 2060 + GTX 1650 SUPER and on an RTX 2060 + RTX 3060 as on two RTX 3080s in the same slots.
  [NCCL](../glossary.md#nccl)'s [all-reduce](../glossary.md#all-reduce), the exchange behind one model split across
  the cards, ran at 2.72 to 2.74 GB/s with P2P against 1.83 to 1.92 GB/s through
  [system RAM](../glossary.md#system-ram). Three RTX 3090s passed the
  [integrity test](../glossary.md#integrity-test), which compares every byte that crosses, on all three pairs. The
  limit: on the test rig one card sits in a slow slot, which sets every speed there. For tokens per second, see
  [three-cards.md](../three-cards.md) (llama.cpp) and [benchmarks/vllm](../../benchmarks/vllm/README.md) (vLLM).
- **Who it is for:** you, if your cards are like one of these setups and you want the numbers, or want to know what
  was already tried so that you do not repeat it. What readers measured on their own machines is in
  [outside-reports.md](outside-reports.md).

## Find a setup like yours

Each setup is a file in [reports/](../../reports/README.md), the folder with every machine tried, named after its
hardware.

| Cards | Machine and slots | Outcome |
|---|---|---|
| [RTX 2060 + GTX 1650 SUPER](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) (Turing) | the test rig: one card in the B550 chipset slot (PCIe 3.0 x4), one in a CPU slot | **works**: as fast as the RTX 3080 pair in the same slots, 0 errors in 1.3 TB of test copies |
| The same pair: [growing the memory windows](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) | the test rig | **five things that did not work**, one of them a hard freeze |
| [RTX 2060 + RTX 3060](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md) (two generations) | the test rig: the PCIe 3.0 x4 chipset slot sets the pace | **works** by two routes, as fast as two cards of one generation in these slots |
| [Three RTX 3090s](../../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md) | another machine: one card behind the chipset (x4), two on CPU lanes (x8) | **works**: every byte checked on all three pairs; each card can map the whole of the others' memory |
| [Two RTX 3090s: SeedVR2](../../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md) | the same machine, its two CPU-lane cards (x8 each) | **works**: video upscaling in 13-36 % less time with the model kept on the second card than in system RAM; without P2P the second card barely helps |
| [RTX 3060 + RTX 3090](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md) (two different RTX 30 chips) | the test rig: the RTX 3090 in the B550 chipset slot (PCIe 3.0 x4), the RTX 3060 in the CPU slot | **works** with the RTX 3060's opt-in and the chip shim: every byte checked; llama.cpp read prompts 3-4 % faster, vLLM served 32 chats 3 % faster |

## Moved from this page

Each report now has a file of its own in [reports/](../../reports/README.md), named after its hardware.

| Section | Now |
|---|---|
| <a id="turing-pair-rtx-2060--gtx-1650-super"></a><a id="rtx-2060--gtx-1650-super-a-turing-pair-with-one-card-in-a-chipset-slot-works"></a><a id="what-did-not-work-and-why"></a><a id="growing-the-turing-cards-memory-windows-what-did-not-work-and-why"></a>RTX 2060 + GTX 1650 SUPER, a Turing pair with one card in a chipset slot (works) | [ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_gtx1650super_rtx2060-chipset.md) |
| <a id="two-generations-rtx-2060--rtx-3060"></a><a id="rtx-2060--rtx-3060-two-generations-works"></a>RTX 2060 + RTX 3060, two generations (works) | [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md) |
| <a id="three-rtx-3090s"></a><a id="three-rtx-3090s-one-behind-the-chipset-works"></a><a id="integrity-test"></a><a id="peer-memory-old-and-new-build"></a>Three RTX 3090s, one behind the chipset (works) | [ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md](../../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md) |
| <a id="two-rtx-3090s-seedvr2-video-upscaling-with-its-blocks-on-the-second-card-works"></a>Two RTX 3090s: SeedVR2 video upscaling with its blocks on the second card (works) | [ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md](../../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090.md) |
| <a id="rtx-3060--rtx-3090"></a><a id="rtx-3060--rtx-3090-two-different-rtx-30-chips-the-rtx-3090-in-a-chipset-slot-works"></a>RTX 3060 + RTX 3090, two different RTX 30 chips, the RTX 3090 in a chipset slot (works) | [ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md) |
