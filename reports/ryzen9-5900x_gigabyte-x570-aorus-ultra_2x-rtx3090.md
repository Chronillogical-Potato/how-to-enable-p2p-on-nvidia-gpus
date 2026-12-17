# Two RTX 3090s: SeedVR2 video upscaling with its blocks on the second card (works)

**In short:** SeedVR2 is a video upscaler that runs in ComfyUI. Its BlockSwap option keeps the model's blocks off the
working card and brings each one in when it is needed. With P2P, keeping the blocks on the second RTX 3090 made the
upscaling take 13-36 % less time than keeping them in [system RAM](../docs/glossary.md#system-ram). Without P2P the second
card was barely better than system RAM. Every output video was the same, bit for bit.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 5900X |
| Board | Gigabyte X570 AORUS ULTRA (AMD X570) |
| Cards | two RTX 3090s, 24 GB each, on CPU lanes at x8 (GPU1 and GPU2 of the three-card machine above), 32 GiB memory windows: one does the work, the other holds the model's blocks |
| Switches, splitters, cables | none |
| Machine | the machine of [three-cards.md](../docs/three-cards.md); each card capped at 250 W |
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
  [the troubleshooting entry for 1.7 GB/s copies](../docs/troubleshooting.md#p2p-copies-at-17-gbs-where-the-slot-carries-13-a-card-that-sat-idle),
  changed nothing (13.2 against 13.1 s): PyTorch's copies keep both cards busy.
- **Checks**: every output video bit for bit the same in every column, and the same as without parking at 720p. 0
  [`Xid`](../docs/glossary.md#xid) lines.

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

## vLLM and llama.cpp on the same two cards

The same two RTX 3090s (CPU lanes, PCIe 4.0 x8 each), the third card of the machine unused.

- **vLLM** 0.34.0, Qwen2.5-1.5B-Instruct, tensor parallel 2, the patched driver 615.71.09 (2026-12-02): with P2P,
  vLLM's own all-reduce, which vLLM turns on by itself when P2P is there, generated one chat 10 % faster and 32 or more
  chats at once 26 to 36 % faster, and read prompts 12 % faster. NCCL's P2P alone gave 4 to 13 %. It ran clean in
  every start, about 30 that day: on two identical cards on CPU lanes leave vLLM's own all-reduce on
  ([the full report](../benchmarks/vllm/README.md#two-rtx-3090s-on-an-x570-cpu-lanes-vllms-own-all-reduce-works)).
- **llama.cpp** with one model split by tensor across the two cards: prompts 1,729 tokens/s through system RAM and
  1,818 with P2P (+5 %); generation did not change. llama.cpp's own two-card all-reduce without NCCL came close
  (1,668 / 42.8) ([llama-cpp.md](../docs/llama-cpp.md)).
