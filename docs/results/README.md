# Results

Every measurement behind the guides, with the machine and the date.

- [setups.md](setups.md): the Turing pair, two generations, three RTX 3090s
- [outside-reports.md](outside-reports.md): what readers measured on their own machines
- [test-rig-session.md](test-rig-session.md): what was done on the test rig, in order
- [benchmarks.md](../benchmarks.md) and [benchmarks/vllm](../../benchmarks/vllm/README.md): NVIDIA's tools and vLLM, P2P off against on

### What P2P changed on that rig

Without P2P, every transfer between the two cards makes a detour: GPU -> the computer's main memory -> the other GPU.
With P2P, one card writes straight into the other's memory. **The slots set the numbers:** one card sits in the B550
board's chipset slot, PCIe 3.0 x4 (about 3.3 GB/s each way at most), the other in a CPU slot, PCIe 4.0 x16, so every
route between them is capped by the x4 link. Two cards on PCIe 4.0 x8 CPU lanes copied 13.1 GB/s with P2P
([three cards](../three-cards.md)). Without P2P -> **with P2P**:

| | RTX 3090 pair | RTX 3080 pair | |
|---|---|---|---|
| Delay for one GPU to send a copy to the other | 19 -> **1.5 µs** | 19 -> **1.4 µs** | about 13x less |
| Both GPUs sending to each other at the same time | 3.49 -> **5.52 GB/s** | 3.50 -> **5.46 GB/s** | +56-58 % |
| Syncing a model split across both GPUs: they add up their partial results ¹ | 1.88 -> **2.75 GB/s** | 1.85 -> **2.72 GB/s** | +46-47 % |
| Collecting each other's data, so each GPU has a full copy ² | 1.61 -> **2.74 GB/s** | 1.57 -> **2.71 GB/s** | +70-73 % |
| Errors in 1.5 TB of GPU-to-GPU test copies | **0** | **0** | |

The latency figures are the average of both directions.

¹ NCCL `all_reduce`: when one model runs split across two GPUs, each computes half of every layer, and after the layer
the two halves are added up so both GPUs have the result. ² NCCL `all_gather`: each GPU holds a different chunk (for
example its half of the weights), and afterwards each has all of it. NCCL is the library that PyTorch, vLLM and most
multi-GPU software use to move data between GPUs.

These are speeds of the data exchange itself, **not** of a whole AI workload: how much faster a model runs depends on
how much of its time it spends exchanging data. (On upstream's own two-GPU machine, vLLM generated tokens anywhere from
no faster to 32 % faster, depending on prompt length. On this rig's Turing pair it was 1 % faster:
[benchmarks/vllm](../../benchmarks/vllm/README.md).) Absolute speeds on this rig are also held back by one card sitting in a slow x4 slot; with
both cards on CPU lanes they are several times higher. Full numbers and how to measure them:
[docs/benchmarks.md](../benchmarks.md).

## Status of each step

| Steps | Status |
|---|---|
| 1-16 (driver, CUDA, build from the fork, trial load, integrity test, boot install, reboot) | **Verified 2026-11-23, twice.** First on the original test rig (installed as 24.04, upgraded to 26.04). Then on the same machine **freshly installed with Ubuntu 26.04.1**, as a blind run: a reader with only this repository followed the steps in order. That run found two gaps, both fixed in this version: `git` was missing in step 6, and the initramfs needed step 16a. In both runs the integrity test passed (264 cases, 1.4 TiB byte-exact), and P2P came up by itself after every reboot, including with Ubuntu's default udev rules and `nvidia-persistenced`. |
| 4b (BAR1 with geforce-bar1-resize, every card) | The same commands as [turing.md](../turing.md) T1-T3, verified at boot with two Turing cards on the test rig; on RTX 3090s whose vBIOS stops at 256 MB run once by hand on another machine ([three-cards.md](../three-cards.md#bar1-on-cards-without-resizable-bar)), and at boot in outside reports ([boards.md](outside-reports.md#outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards)). Step 4b as written ran on the test rig on 2026-11-28 with a Zotac RTX 3080 12 GB behind the chipset (Re-Size BAR Support off in the BIOS): 256 MB at boot, 16 GB after the reboot, also through the forced `0x610` route; the driver started on it, 0 Xid. The same day on an RTX 4080 SUPER (Ada) on another machine, on a CPU slot, Re-Size BAR Support off: 256 MB at boot, 16 GB after the reboot by the plain resize, the driver started on it; `0x610` run by hand on it also gave 16, 32 and 64 GiB ([the fork's hardware.md](https://github.com/Cinderella-Man/geforce-bar1-resize/blob/main/docs/hardware.md#ada-0x610-on-an-rtx-4080-super-ad103)). |
| 17-18 (updates, rollback) | Taken from the upstream scripts and README. Not run yet. |

The fork's pin has moved since those runs: to `25c929e` (an opt-in driver key, off unless set) and, on 2026-11-25, to
`b70b69c` (two fixes from an outside report, [step 9](../procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)),
tested on three RTX 3090s on another machine as a trial load ([three-cards.md](../three-cards.md)), and then to `d8f11e2`
(two more from a second outside report: cards on two Intel CPU sockets are refused as in NVIDIA's own driver, and the
integrity test tells a slow pair from a hung one), and on 2026-11-28 to `9f80306` (`p2p-check.sh` without `--integrity`
ends in `SETUP OK, DATA NOT CHECKED` instead of `ALL PASS`; text only, checked with the fork's stand-in tests), and then
to `4361112` (cards on two root ports of an Intel desktop or laptop CPU are refused: such a CPU does not route peer
reads; the GA102 cards with passing integrity tests are verified; the original repository's compatibility reports).
`e067c4a`'s driver change has run on an AMD board only, where it changes nothing (no pair refused, below); its Intel
desktop and laptop path has not run on a GPU.
Then to `85929ec` (scripts and the integrity test only: a boot install that works on Debian's kernel versions, checks
that the next boot loads it, and the values a failed transfer read). **Run at this pin on 2026-11-28** on three RTX
3090s on another machine (AMD X570, one card behind the chipset, kernel 7.0.0-44, kmod 34.2), everything but the
reboot: steps 8-14 (the trial load, `topo -p2p r` `OK` on all three pairs, 0 pairs refused, the integrity test `ALL
PASS` on all three pairs, 264 cases each), then step 16b (`/etc/depmod.d/p2p.conf` with the anchored kernel field,
every module resolving to `updates/p2p`, `p2p-check.sh`'s new check passing), every module unloaded and loaded again by
`modprobe` from the install (our build, with its options; `ALL PASS` again), and step 18 with `--live` back to stock.
`acd74cf`'s driver change compiles and has not run on a GPU; with the cards on one socket it changes nothing. The whole
procedure has not been re-run with this pin. **On 2026-11-30 the same machine took this build for good**, with
DRMShare's `nvidia-drm` change in it ([16c](../procedure.md#16c-drmshare-too-one-build-one-install)): the integrity test `ALL PASS` on
all three pairs, the boot install and a reboot (geforce-bar1-resize at boot, the build loaded once, `p2p-check.sh`
`SETUP OK`). Then to `13533a2` (scripts only: the verified cards are named by their device id, where every one was
called "RTX 3080 20GB"; `p2p-install.sh` warns when installed 615 packages are not held; shellcheck 0.11 clean). Checked
with the fork's stand-in tests (34 cases pass, run as a normal user) and its preflight on the three-card machine
(`RTX 3090` for each card, `the 22 installed 615 packages are held`); the driver code is `85929ec`'s.
