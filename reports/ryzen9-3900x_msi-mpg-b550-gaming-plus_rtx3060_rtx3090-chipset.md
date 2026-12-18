<a id="rtx-3060--rtx-3090"></a>
# RTX 3060 + RTX 3090, two different RTX 30 chips, the RTX 3090 in a chipset slot (works)

**In short:** an RTX 3060 and an RTX 3090 are both RTX 30 cards, but on two different chips (GA106 and GA102), and CUDA
does not pair two different chips by itself. With the RTX 3060's opt-in and the [chip
shim](../docs/procedure.md#t5-cuda-and-the-integrity-test), CUDA paired them, the [integrity
test](../docs/glossary.md#integrity-test) found every byte right, and every program I ran used P2P: NCCL, PyTorch,
llama.cpp, vLLM and Strata. An AI agent with only this repository then set it up for every boot. On this board the RTX
3090 sits in the slow chipset slot, so the gains are small: llama.cpp read prompts 3 to 4 % faster across the two cards
and generated up to 3 % faster; vLLM served 32 chats at once 3 % faster. vLLM's own all-reduce made those 32 chats 17 %
slower than NCCL over P2P: leave it off on a board like this.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | RTX 3060 12 GB (GA106) in the CPU slot, PCIe 4.0 x16, 16 GiB memory window; RTX 3090 24 GB (GA102) in the B550 board's chipset slot, PCIe 3.0 x4, 32 GiB memory window |
| Switches, splitters, cables | none |
| Machine | the test rig: a B550 board, Ryzen 9 3900X, 32 GB of RAM |
| Software | this guide's patched driver at `cfcccdc` on Ubuntu's `nvidia-driver-620-open` 620.73.04, trial load with `P2P_ENABLE=1` (the RTX 3060's opt-in), then on 2026-12-18 the boot install with the opt-in written by `p2p-enable.sh`; the chip shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`; NCCL 2.32.6 and llama.cpp `ce8635e` (built with NCCL) on CUDA 13.5; PyTorch 2.14.0 and vLLM 0.34.0 with their NCCL 2.30.7; Strata's Qwen3.6 engine from the `nccl` branch at `74f8161` |
| Who, when | my test rig, 2026-12-17; the boot install on 2026-12-18, set up by an AI agent |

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
[pattern test](../docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood) passed (`DATA OK` at 36 x 512 for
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
  ([troubleshooting](../docs/troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)).

**2026-12-18: at every boot, set up by an AI agent.** An AI agent with only this repository, told to follow
[SETUP-WITH-AI.md](../SETUP-WITH-AI.md), took this machine from NVIDIA's closed driver 580.178.04 (its packages
held) to P2P at every boot, with me as the owner (the BIOS, the reboots, the yes to each change). It was an installed
machine, not a fresh install: steps 1, 4 and 4b were done already, and step 2 was skipped on my word.

- Step 3 from the held 580: release the holds, then one `apt install` that put the 620 packages in and took the 580
  ones out (21 out, 21 in), the way [step 3](../docs/procedure.md#coming-from-another-driver-branch-580-595-) now
  describes. The stock 620.73.04 came up after the reboot.
- The trial load with the RTX 3060's opt-in and the shim (`P2P_CHIP_IMPL_MAP=0x170:0x6:0x2`): the integrity test
  `ALL PASS`, 264 cases, 1.4 TiB byte-exact, 3.28 / 2.92 GB/s one way and 5.47 GB/s both ways at once, in 10.5
  minutes, with no `Xid`, `AER` or IOMMU lines.
- The RTX 3060's opt-in for every boot (`p2p-enable.sh --yes` for its address), udev and `nvidia-persistenced` back to
  Ubuntu's defaults, the boot install, one reboot. After it `p2p-check.sh` ended in `SETUP OK, DATA NOT CHECKED`, the
  RTX 3060 showed `RMDynBar1P2PEnable running '1' next load '1'`, the driver had loaded once from the patched build,
  `nvidia-smi topo -p2p r` showed `OK`, `p2p_access` printed `YES` both ways with the shim, and the desktop and
  `nvidia-persistenced` ran on the patched driver.

On the way, the agent stopped or guessed in 27 places. The ones that cost the most, all answered in the pages now: the
guide had no way from a held driver of another branch to 620, and step 17's line that releases held packages found none
of them (`dpkg -l` marks them `hi`, not `ii`); the shim's box spoke of Turing and RTX 50 cards only; step 15's checks
could not pass as written for a pair that needs the shim; step 16 named `p2p-enable.sh` only in the Turing box, so its
place in the order for an RTX 30 card that is not GA102 was left to guess; under `sudo` the integrity test was built
with Ubuntu's older CUDA 12.4
([troubleshooting](../docs/troubleshooting.md#a-build-or-vllms-first-start-picks-ubuntus-older-cuda-124)). The RTX 3090
also came up at x2 instead of x4 after the cards had been moved; a reseat gave x4 again, and the speeds above are at x4
([troubleshooting](../docs/troubleshooting.md#one-pair-runs-at-half-the-speed-of-the-others)).

**Not tested:** the integrity test in the boot setup, and more than one reboot with the opt-in (after the one reboot
only the setup checks ran); the procedure on a fresh install with this pair; both cards on CPU lanes (this board has
one CPU slot); a vLLM model larger than the 8 GB per card that fits the RTX 3060; Strata's split engine.
