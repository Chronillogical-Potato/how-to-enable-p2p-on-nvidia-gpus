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

| Cards | Machine and slots | Outcome |
|---|---|---|
| [RTX 2060 + GTX 1650 SUPER](#turing-pair-rtx-2060--gtx-1650-super) (Turing) | the test rig: one card in the B550 chipset slot (PCIe 3.0 x4), one in a CPU slot | **works**: as fast as the RTX 3080 pair in the same slots, 0 errors in 1.3 TB of test copies |
| The same pair: [growing the memory windows](#what-did-not-work-and-why) | the test rig | **five things that did not work**, one of them a hard freeze |
| [RTX 2060 + RTX 3060](#two-generations-rtx-2060--rtx-3060) (two generations) | the test rig: the PCIe 3.0 x4 chipset slot sets the pace | **works** by two routes, as fast as two cards of one generation in these slots |
| [Three RTX 3090s](#three-rtx-3090s) | another machine: one card behind the chipset (x4), two on CPU lanes (x8) | **works**: every byte checked on all three pairs; each card can map the whole of the others' memory |
| [Two RTX 3090s: SeedVR2](#two-rtx-3090s-seedvr2-video-upscaling-with-its-blocks-on-the-second-card-works) | the same machine, its two CPU-lane cards (x8 each) | **works**: video upscaling in 13-36 % less time with the model kept on the second card than in system RAM; without P2P the second card barely helps |
| [RTX 3060 + RTX 3090](#rtx-3060--rtx-3090) (two different RTX 30 chips) | the test rig: the RTX 3090 in the B550 chipset slot (PCIe 3.0 x4), the RTX 3060 in the CPU slot | **works** with the RTX 3060's opt-in and the chip shim: every byte checked; llama.cpp read prompts 3-4 % faster, vLLM served 32 chats 3 % faster |

<a id="turing-pair-rtx-2060--gtx-1650-super"></a>
## RTX 2060 + GTX 1650 SUPER, a Turing pair with one card in a chipset slot (works)

**In short:** these two cards of the RTX 20 / GTX 16 generation (Turing) exchange data directly as fast as two
RTX 3080s in the same slots, and 1.3 TB of test copies arrived without an error. With both cards sending at once:
5.49 GB/s, against 3.26 GB/s through system RAM. One card's slot, not the cards, sets these speeds.

| | |
|---|---|
| Cards | RTX 2060 (GPU0) and GTX 1650 SUPER (GPU1, the 4 GB card): two different Turing chips |
| Board | the test rig, same two slots as the RTX 3080 pair in [benchmarks.md](../benchmarks.md): GPU0 in the B550 [chipset slot](../glossary.md#cpu-slot-cpu-lanes-chipset-slot), PCIe 3.0 x4, which caps every transfer; GPU1 in a CPU slot |
| Software | set up with [turing.md](../turing.md); every CUDA program ran with the [shim](../glossary.md#the-shim-the-patched-copy-of-libcuda), a small library loaded before the program |
| Who, when | my test rig, 2026-11-23 ([the log](test-rig-session.md#turing-pair-rtx-2060--gtx-1650-super-2026-11-23)) |

**Result:** without P2P (through system RAM) -> **with P2P**:

| | Turing pair | RTX 3080 pair |
|---|---|---|
| Delay for one GPU to send a copy to the other, average of both directions | 29 -> **1.5 µs** | 19 -> 1.4 µs |
| Both GPUs sending to each other at the same time | 3.26 -> **5.49 GB/s** | 3.50 -> 5.46 GB/s |
| NCCL all_reduce (syncing a model split across both GPUs), 512 MiB | 1.89 -> **2.74 GB/s** | 1.85 -> 2.72 GB/s |
| NCCL all_gather (each GPU collects the other's data), 512 MiB | 1.53 -> **2.73 GB/s** | 1.56 -> 2.69 GB/s |
| NCCL send/recv, 512 MiB | 1.86 -> **2.49 GB/s** | 1.79 -> 2.72 GB/s |
| Errors in 1.3 TB of GPU-to-GPU test copies (two integrity runs) | **0** | 0 |

P2P on Turing is as fast as on the RTX 3080s here: GPU0's x4 chipset link sets the pace for both pairs. NCCL's
largest size is 512 MiB because of the 4 GB card. All numbers, how they were measured, and how repeatable they are:
[benchmarks.md](../benchmarks.md#turing-pair-rtx-2060--gtx-1650-super).

**On the way:** each card's [memory window](../glossary.md#bar1-the-memory-window) (BAR1) had to be grown first,
and five ways of doing that did not work. They are in the next section.

<a id="what-did-not-work-and-why"></a>
## Growing the Turing cards' memory windows: what did not work, and why

**In short:** the RTX 2060 and the GTX 1650 SUPER start with a 256 MB memory window (BAR1), too small for P2P. The
resize tool alone could not grow it on this board, and four ways around that did not work either, one of them
ending in a hard freeze. What works is [T2](../procedure.md#t2-add-the-usb-c-pre-step), the USB-C pre-step of the
procedure.

All of these were tried on the test rig, so you do not have to:

| Tried | What happened |
|---|---|
| The resize tool alone | `resize failed (No space left on device)` for both cards: the GPUs' own USB-C functions sat in the windows. Fixed by T2. |
| The tool's layout module (`--layout dryrun`) | Plan only. It would refuse anyway: the chipset's USB and SATA controllers and the GPUs' USB-C functions already have drivers when it runs, and it never touches the boot VGA card. Upstream has not tested it on real switch hardware, and on this board it would hold the network card. |
| Arm `0x610`, then a warm reboot, hoping the firmware sizes the window | The firmware still assigned 256 MB. |
| Remove the whole chipset [root port](../glossary.md#root-port-host-bridge-socket) and rescan, with the BAR1 size set by hand | **Hard freeze**, power cycle needed; not even a software reboot timer fired. Do not. |
| Smaller windows | No help: the patch needs BAR1 at least as large as VRAM, and the firmware's 289 MB windows had no room above 256 MB anyway. |

**Not tested:** the cmp50hx-unlock project solved the same window problem on TU102 cards (RTX 2080 Ti, CMP 50HX)
differently, with the kernel options `pci=realloc,hpmemsize=8G` plus a firmware or kernel ReBAR patch. Not tried
here.

For experiments like these, arm the AMD chipset's hardware watchdog first, so a frozen machine resets itself
(runtime only, gone after a reboot):

```bash
sudo modprobe sp5100_tco
sudo mkdir -p /run/systemd/system.conf.d
printf '[Manager]\nRuntimeWatchdogSec=60s\n' | sudo tee /run/systemd/system.conf.d/90-watchdog.conf
sudo systemctl daemon-reexec
```

<a id="two-generations-rtx-2060--rtx-3060"></a>
## RTX 2060 + RTX 3060, two generations (works)

**In short:** an RTX 2060 and an RTX 3060 are cards of two generations, and CUDA does not pair those by itself. The
two routes around that ([mixed-generations.md](../mixed-generations.md)) both ran as fast as P2P between two cards
of the same generation in these slots. Route 1 serves every CUDA program, as your normal user: NCCL's all-reduce
ran at 2.72 to 2.74 GB/s, against 1.83 to 1.92 GB/s through system RAM. Route 2 runs as root, and NCCL cannot use
it.

| | |
|---|---|
| Cards | RTX 2060 and RTX 3060 |
| Board | the test rig; the PCIe 3.0 x4 chipset slot sets the pace |
| Software | route 1: CUDA peer access through a patched copy of `libcuda`; route 2: I/O memory; PyTorch's NCCL 2.30.7, and NCCL 2.32.6 for `nccl-tests` |
| Who, when | my test rig, 2026-11-24 ([mixed-generations.md](../mixed-generations.md), which has the machine's table) |

**Result:** both routes are as fast as P2P between two cards of the same generation in these slots
([benchmarks.md](../benchmarks.md)): the PCIe 3.0 x4 chipset slot sets the pace. Copies and 4-byte copies are medians
of the same `p2p_iomem` runs for all three columns (route 1 timed with the copy from M2, as in
[mixed-generations.md](../mixed-generations.md#m6-build-and-run)).

| | Through system RAM | Route 1 (CUDA peer access) | Route 2 (I/O memory) |
|---|---|---|---|
| Copy one way, 2060 -> 3060 / 3060 -> 2060 | 2.78 / 2.48 GB/s | 3.28 / 2.93 GB/s | 3.28 / 2.93 GB/s |
| Both ways at once | | 5.49 GB/s | 5.62 GB/s |
| 4-byte copy, 2060 -> 3060 / 3060 -> 2060 | 18.0 / 13.5 µs | 2.07 / 2.06 µs | 1.78 / 1.77 µs |
| NCCL all-reduce, 64 MiB (PyTorch's NCCL 2.30.7) | 1.83 GB/s | **2.72 GB/s** | not usable |
| NCCL all-reduce, 1 GiB (`nccl-tests`, NCCL 2.32.6) | 1.92 GB/s | **2.74 GB/s** | not usable |
| Runs as | | your normal user | root |
| Byte-exact checks | | 264 cases, 1.4 TiB | 62 GiB in 30 runs, both ways |

<a id="three-rtx-3090s"></a>
## Three RTX 3090s, one behind the chipset (works)

**In short:** all three pairs passed the integrity test. The two cards on CPU lanes exchange 13.12 / 13.17 GB/s one
way, and a pair with the card behind the chipset 6.60 GB/s. With the build at `b70b69c` each card could allocate
23552 MiB of its 24 GB while the other two cards reached into it. The older build ran out of memory above
16352 MiB.

| | |
|---|---|
| Cards | three RTX 3090s, 24 GB each, with 32 GiB memory windows |
| Board | another machine: GPU0 behind the chipset on an x4 link, GPU1 and GPU2 on CPU lanes at x8 |
| Software | the build at `b70b69c`; the old build at `25c929e` for the comparison |
| Who, when | another machine of mine, 2026-11-25 ([three-cards.md](../three-cards.md), which has the machine's table) |

### Integrity test

`p2p-check.sh --integrity`, the build at `b70b69c`, all three pairs (264 cases each, both directions, 1.4 TiB
byte-exact each):

| Pair | Path | One way | Both ways at once | Result |
|---|---|---|---|---|
| GPU0 <-> GPU1 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.75 GB/s | **PASS** |
| GPU0 <-> GPU2 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.76 GB/s | **PASS** |
| GPU1 <-> GPU2 | CPU x8 <-> CPU x8 | 13.12 / 13.17 GB/s | 16.65 GB/s | **PASS** |

The [kernel log](../glossary.md#kernel-log) had no [`Xid`](../glossary.md#xid), [`AER`](../glossary.md#aer) or
[IOMMU](../glossary.md#iommu-passthrough-iommupt) lines. The chipset card's x4 link sets the pace for its two pairs.

### Peer memory, old and new build

With the new build every card allocated up to 23552 MiB while the other two cards mapped it, and every byte was
right. The old build ran out of memory above 16352 MiB per card:

| MiB per card | Old build (`25c929e`) | New build (`b70b69c`) |
|---|---|---|
| 15000, 16000 | all three ok, data exact | |
| 16352 | all three ok, data exact | |
| 16400 | **GPU1: out of memory** (23.9 GB free) | all three ok, data exact |
| 17408, 20480 | **GPU1: out of memory** | all three ok, data exact |
| 22528, 23552 | | all three ok, data exact |

How it was tested: [`tools/p2p_peermap`](../../tools/p2p_peermap.cu) turns on peer access between all three cards,
then allocates the same size on each card in turn, so each allocation is mapped into the other two. Then every card
writes into the end of every other card's allocation, and the owner checks it word by word:

```bash
nvcc -O2 -arch=native tools/p2p_peermap.cu -o tools/p2p_peermap -lnvidia-ml
```

```bash
./tools/p2p_peermap 20480
```

16352 MiB is exactly what the old check allowed: each card may map 32768 - 64 MiB of the other two cards together,
so 16352 MiB of each. With the new build each card can map the whole of the others' memory. Each card's BAR1 holds
its own allocation once, however many cards map it (`BAR1 used` 23.5 of 32 GiB per card at 23552 MiB), so 24 GB cards
with 32 GiB windows have room to spare. An outside report with three RTX 3090s on an EPYC 7302 got the same at
23552 MiB: all six peer writes right, `BAR1 used` 23555 of 32768 MiB on each card
([geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)).

## Two RTX 3090s: SeedVR2 video upscaling with its blocks on the second card (works)

**In short:** SeedVR2 is a video upscaler that runs in ComfyUI. Its BlockSwap option keeps the model's blocks off the
working card and brings each one in when it is needed. With P2P, keeping the blocks on the second RTX 3090 made the
upscaling take 13-36 % less time than keeping them in [system RAM](../glossary.md#system-ram). Without P2P the second
card was barely better than system RAM. Every output video was the same, bit for bit.

| | |
|---|---|
| Cards | two RTX 3090s, 24 GB each, on CPU lanes at x8 (GPU1 and GPU2 of the three-card machine above), 32 GiB memory windows: one does the work, the other holds the model's blocks |
| Board | the machine of [three-cards.md](../three-cards.md); each card capped at 250 W |
| Software | this guide's patched driver on Ubuntu's `nvidia-driver-620-open` 620.73.04; ComfyUI 0.48.0 with the SeedVR2 node ([numz/ComfyUI-SeedVR2_VideoUpscaler](https://github.com/numz/ComfyUI-SeedVR2_VideoUpscaler) `f736211`), PyTorch 2.14.1 |
| Who, when | another machine of mine, 2026-12-11 |

**Result.** SeedVR2's 7B model (fp16, 15 GB) with all 36 of its blocks parked, upscaling a 480x272 clip, 33 frames per
batch, through SeedVR2's own command line (the code its ComfyUI node runs). Seconds for the upscaling, the phase that
moves the blocks, as SeedVR2 logs it. "Without P2P" is Ubuntu's stock driver on the same cards, the same day.

| Clip | Blocks in system RAM | Blocks on the second card, without P2P | **Blocks on the second card, with P2P** |
|---|---|---|---|
| 720p, 33 frames (three runs each) | 16.6-16.7 | 16.0 | **13.1** |
| 1080p, 33 frames (tiled encoding and decoding) | 25.4-25.5 | 25.1 | **22.2** |
| 720p, 99 frames (three batches) | 50.4 | 41.2 | **32.4** |
| The whole run, model loading included: 720p / 1080p / 99 frames | 48-49 / 99 / 132 s | 47 / 99 / 122 s | **44-45 / 95 / 113 s** |

- **The upscaling: 21 % less time at 720p, 13 % at 1080p, 36 % on the 99-frame clip.** A longer clip moves the blocks
  more often for the same work, so it gains more.
- **The whole clip finished 4-14 % sooner.** Encoding and decoding the frames run on the working card alone and took
  the same time in every column (720p: 7.3 and 17.2 s; 1080p: 19.1 and 46.1 s; 99 frames: 21.3 and 51.2 s).
- **Why park at all:** at 1080p the 7B model does not fit one 24 GB card (out of memory while upscaling). At 720p it
  fits, but parking on the second card was faster than not parking (13.1 against 19.2 s): the whole model nearly
  fills the card.
- **The card holding the blocks stayed awake.** Holding its memory clock, as in
  [the troubleshooting entry for 1.7 GB/s copies](../troubleshooting.md#p2p-copies-at-17-gbs-where-the-slot-carries-13-a-card-that-sat-idle),
  changed nothing (13.2 against 13.1 s): PyTorch's copies keep both cards busy.
- **Checks**: every output video bit for bit the same in every column, and the same as without parking at 720p. 0
  [`Xid`](../glossary.md#xid) lines.

The run with P2P (the card numbers yours):

```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID python custom_nodes/seedvr2_videoupscaler/inference_cli.py clip.mp4 --output out.mp4 \
  --dit_model seedvr2_ema_7b_fp16.safetensors --resolution 720 --batch_size 33 \
  --cuda_device 0 --dit_offload_device cuda:1 --blocks_to_swap 36
```

**With a faster BlockSwap (later the same day).** A patch for SeedVR2
([Cinderella-Man/patches](https://github.com/Cinderella-Man/patches/tree/main/numz/ComfyUI-SeedVR2_VideoUpscaler))
copies the next block in while the current one computes and no longer copies blocks back. Upscaling in seconds, the
same model, clip and cards, outputs bit for bit the same:

| Clip | Blocks in system RAM, without → with the patch | **Second card with P2P, without → with the patch** |
|---|---|---|
| 720p, 33 frames | 16.7 → 8.3 | 13.1 → **10.8** |
| 1080p, 33 frames | 25.5 → 17.2 | 22.2 → **20.0** |
| 720p, 99 frames | 50.6 → 24.4 | 32.4 → **25.5** |

- **Both get faster, and system RAM gains the most.** On a machine with RAM to spare, RAM is then as good as the
  second card: faster for one batch, because the second card first has to receive the whole model, and about 10 %
  slower per further batch. The second card is for a machine whose RAM cannot hold the model.
- The whole clip with the patch, second card / RAM: 720p 42 / 40 s, 99 frames 107 / 107 s.

**With the model loaded while the VAE encodes, and the VAE on all three cards (later that evening).** Two more
patches in the same place: the model goes to the second card while SeedVR2 encodes the frames, so the upscaling no
longer starts with a wait; and the VAE's tiles are shared with the other cards (encoding on the card that does not
hold the model, decoding on the one that held it). Seconds, outputs bit for bit the same as one card with the same
tiles:

| | Upscaling, second card with P2P | Encoding / decoding / whole run |
|---|---|---|
| 720p, 33 frames: the first patch → with the model loaded early | 10.8 → **7.4** | |
| 720p, 99 frames: the same | 25.6 → **22.3** | |
| 720p, 768 px tiles: VAE on one card → on three | | 7.9 / 18.7 / 41 → **4.9 / 11.7 / 31** |
| 1080p, SeedVR2's default tiles: the same | | 19.4 / 46.3 / 91 → **10.4 / 25.3 / 61** |
| 720p, 99 frames, 768 px tiles: the same | | 110 → **80** whole run |

- From SeedVR2 as released to all its patches: 720p 44 → 31 s, 1080p 95 → 61 s, 99 frames 113 → 80 s.
- With the model loaded early the second card is ahead of system RAM again for one batch (7.4 against 8.4 s); on 99
  frames page-locked RAM catches up (22.1 against 22.3).

**Not tested:** a smaller working card (12-16 GB), the case BlockSwap is for; SeedVR2's 3B model; ComfyUI's own
interface (the command line runs the same code); other models that park blocks on another card; the card behind the
chipset holding the blocks.

<a id="rtx-3060--rtx-3090"></a>
## RTX 3060 + RTX 3090, two different RTX 30 chips, the RTX 3090 in a chipset slot (works)

**In short:** an RTX 3060 and an RTX 3090 are both RTX 30 cards, but on two different chips (GA106 and GA102), and
CUDA does not pair two different chips by itself. With the RTX 3060's opt-in and the
[chip shim](../procedure.md#t5-cuda-and-the-integrity-test), CUDA paired them, the
[integrity test](../glossary.md#integrity-test) found every byte right, and every program I ran used P2P: NCCL,
PyTorch, llama.cpp, vLLM and Strata. On this board the RTX 3090 sits in the slow chipset slot, so the gains are small:
llama.cpp read prompts 3 to 4 % faster across the two cards and generated up to 3 % faster; vLLM served 32 chats at
once 3 % faster. vLLM's own all-reduce made those 32 chats 17 % slower than NCCL over P2P: leave it off on a board
like this.

| | |
|---|---|
| Cards | RTX 3060 12 GB (GA106) in the CPU slot, PCIe 4.0 x16, 16 GiB memory window; RTX 3090 24 GB (GA102) in the B550 board's chipset slot, PCIe 3.0 x4, 32 GiB memory window |
| Board | the test rig: a B550 board, Ryzen 9 3900X, 32 GB of RAM |
| Software | this guide's patched driver at `cfcccdc` on Ubuntu's `nvidia-driver-620-open` 620.73.04, trial load with `P2P_ENABLE=1` (the RTX 3060's opt-in); the chip shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`; NCCL 2.32.6 and llama.cpp `ce8635e` (built with NCCL) on CUDA 13.5; PyTorch 2.14.0 and vLLM 0.34.0 with their NCCL 2.30.7; Strata's Qwen3.6 engine from the `nccl` branch at `74f8161` |
| Who, when | my test rig, 2026-12-17 |

**Result: the data exchange.** NVIDIA's stock driver against the patched driver with the shim. P2P is capped by the
chipset slot's link, as on every pair in these slots:

| | NVIDIA's stock driver (no P2P) | Patched driver and the shim (P2P) |
|---|---|---|
| CUDA peer access | refused | granted both ways (refused without the shim: the driver says `OK`, CUDA says no) |
| Copy one way, RTX 3090 -> RTX 3060 / RTX 3060 -> RTX 3090 | 2.69 / 2.48 GB/s | 3.28 / 2.93 GB/s |
| Both ways at once | 3.41 GB/s | **5.50 GB/s** |
| Start of a copy (latency) | 18 / 20 µs | **1.8 / 1.0 µs** |
| NCCL all-reduce, 1 GiB (`nccl-tests`) | 1.84-1.89 GB/s | **2.73-2.74 GB/s** (+46 %) |
| Integrity test, both directions, `cudaMalloc` and `cuMem`, 4 KiB to 4 GiB | | **PASS**: 264 cases, 1.4 TiB byte-exact, 10.5 minutes, no `Xid`, `AER` or IOMMU lines |

`p2pBandwidthLatencyTest` and `nvbandwidth` gave the same copy speeds. A kernel on the RTX 3060 reading the RTX 3090's
memory across the chipset is slow: 0.9 to 1.1 GB/s, against 2.8 GB/s the other way.

**Result: the programs.** Every P2P run's own log showed the route (`via P2P/direct pointer` in one process,
`via P2P/CUMEM` for PyTorch's and vLLM's one process per card), and every run without the shim `via SHM`, through
system RAM. Both arms ran on the same driver in the same boot, in turns, each twice, the second round in reverse
order.

llama.cpp, one model across both cards with tensor split (`-sm tensor -ts 2/1`, the RTX 3090 first), tokens per
second, median of ten repetitions (five for the last two models):

| Model | Prompt, 2048 tokens: RAM -> P2P | Generation: RAM -> P2P |
|---|---|---|
| Qwen3.8-27B UD-Q5_K_S (18.8 GB) | 841 -> **871** (+3.6 %) | 39.7 -> **40.5** (+2.1 %) |
| Qwen3.6-35B-A3B Q4_K_M (20.4 GB) | 2,617 -> **2,723** (+4.1 %) | 122.1 -> **125.5** (+2.8 %) |
| Qwen3.8-27B Q8_0 (29 GB: fits only on both cards) | 869 -> **898** (+3.4 %) | 29.2 -> 29.4 (+0.7 %) |

- 512-token prompts gained the same: +3.9, +4.2 and +2.6 %.
- llama.cpp's default layer split gained nothing: 1,586 tokens/s prompt and 28.2 generation, with or without P2P.
  On this pair it read prompts faster than tensor split (1,586 against 871), and generated 30 % slower.
- `llama-server` over P2P with a `q8_0` cache answered three chat requests word for word as it did without P2P.

vLLM, Qwen3-8B (bf16) with tensor parallel 2, its own all-reduce off (`--disable-custom-all-reduce`) unless named:

| | Through system RAM | NCCL over P2P | vLLM's own all-reduce, over P2P |
|---|---|---|---|
| A 4,096-token prompt, seconds to the first token | 2.28 | **2.19** (3.8 % less) | 2.17 |
| One chat, tokens/s | 39.3 | 39.4 | 39.1 |
| 8 chats at once, tokens/s | 155 | **158** (+1.8 %) | 154 |
| 32 chats at once, tokens/s | 509 | **524** (+3.0 %) | 437 (**-14 %**) |

vLLM's own all-reduce is the kernel that reset this board on two other pairs. Here the
[pattern test](../troubleshooting.md#the-machine-resets-data-fabric-sync-flood) passed (`DATA OK` at 36 x 512 for
30 seconds) and vLLM ran clean with it, twice. It was slower, though: its kernels read the other card's memory, and
reads across this chipset link are slow.

PyTorch (two processes, the shim in each): all-reduce 2.72 against 1.84 GB/s, every result right.

Strata, Qwen3.6-35B-A3B with its second-card expert tier (`--peer-device`: the RTX 3060 runs the model, the RTX 3090
holds the experts the RTX 3060 has no room for). Its log said `P2P yes` with the shim and `P2P no` without it. Both
read prompts at about 98 tokens/s and generated about 42.5 tokens/s, with the same tokens: this tier sends its
results back through system RAM either way. The RTX 3060 alone was faster (577 / 49.5), the RTX 3090 alone, which
holds the whole model, much faster (1,363 / 136). Strata's split engine, the part that uses NCCL and P2P, needs two
cards of the same model and did not run on this pair.

**On the way:**

- Without the shim CUDA refused the pair while `nvidia-smi topo -p2p r` said `OK` (step T5). The shim's map comes
  from its own output: implementation `0x6` for the GA106 and `0x2` for the GA102.
- This machine also had Ubuntu's older CUDA 12.4 (`nvidia-cuda-toolkit`). llama.cpp's and Strata's builds took its
  libraries, and vLLM's first start failed with it
  ([troubleshooting](../troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)).

**Not tested:** the boot install (step 16) with the RTX 3060's opt-in (this was the trial load); both cards on CPU
lanes (this board has one CPU slot); a vLLM model larger than the 8 GB per card that fits the RTX 3060; Strata's split
engine.
