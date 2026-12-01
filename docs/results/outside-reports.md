<a id="outside-reports"></a>
# Did it work for someone with your cards? Reports from readers' machines

- **What you find here:** every report a reader sent about their own machine: the cards, the board, what worked,
  what failed, and each number they measured. All of them are about
  [P2P](../glossary.md#p2p-peer-to-peer-peer-access): the cards send data straight to each other instead of through
  [system RAM](../glossary.md#system-ram).
- **In short:** six machines so far. On every one, copies between the cards arrived byte for byte once the machine
  was set up right. What that bought depended on the program. llama.cpp with one model in
  [tensor split](../glossary.md#tensor-parallel-tensor-split-layer-split) gained most:
  [prompts](../glossary.md#prompt-processing-and-generation) 6 to 56 % faster and generation 8 to 18 % faster on
  four RTX 2080 Ti. Layer split gained nothing, and vLLM and ComfyUI did not gain where they were run. Three limits
  came up: cards on two CPU sockets (no P2P, or P2P about 25 times slower than through system RAM), a card on a
  narrow x4 link, and copies that came back wrong without any error until
  [`iommu=pt`](../glossary.md#iommu-passthrough-iommupt) was set.
- **Who it is for:** you, before you start: look for your cards or your board in the table below. And you again once
  you have a result, working or not: [add your report](#add-your-report).

Thank you to everyone who sent one. Our own machines are in [setups.md](setups.md), and every machine tried so far
has a row in [compatibility.md](../compatibility.md). A word you do not know is in the [glossary](../glossary.md).

## Find a machine like yours

One row per report, in the order of the sections below. New reports are added at the end.

| Cards | Board | Outcome | Reported |
|---|---|---|---|
| [Two RTX 3090s](#outside-report-two-rtx-3090s-on-a-huananzhi-x99-f8), 256 MB memory window as found | Huananzhi X99-F8, Xeon E5-2690 v4; no Resizable BAR setting in the BIOS | **works**: both windows grown, every byte checked, 10.27 GB/s each way | [geforce-dynbar1-p2p#5](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/5), 2026-11-14 |
| [RTX 3080 Ti + RTX 3090](#outside-report-rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3) | Huananzhi X99-QD3, Xeon E5-2696 v4; the RTX 3080 Ti on an OCuLink cable at PCIe 3.0 x4; Secure Boot on | **works with limits**: every byte checked; the x4 link sets the speed, and NCCL was slower with P2P for large messages | [geforce-dynbar1-p2p#4](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/4), 2026-11-11 |
| [Four RTX 2080 Ti](#outside-report-four-rtx-2080-ti-on-an-x79-board) | Intel X79, Xeon E5-2680 v2, one socket | **works**: every pair checked; llama.cpp in tensor split faster, vLLM and ComfyUI not | [issue 2](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/2) |
| [Five RTX 2080 Ti 22 GB](#outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server) | HP ProLiant DL580 Gen9, four sockets (4x Xeon E7-8890 v4) | **works with limits**: byte-exact, but between sockets slower than through system RAM | [issue 3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3) |
| [RTX 2070 + RTX 3060](#outside-report-rtx-2070--rtx-3060-on-an-x570), two generations (route 1) | ASUS TUF GAMING X570-PRO, Ryzen 7 5800X; the RTX 3060 in the chipset slot | **works**: 6.59 GB/s each way, the chipset slot's limit; needed `iommu=pt` | [#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6), 2026-11-28 |
| [Four Tesla P40s](#outside-report-four-tesla-p40s-on-a-dual-socket-x99) | dual-socket Intel X99, two cards on each socket; NVIDIA's stock driver, no patch | **works with limits**: inside each socket's pair, and only with `iommu=pt`; not across the sockets | [issue 1](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/1) |

<a id="outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards"></a>
<a id="outside-report-two-rtx-3090s-on-a-huananzhi-x99-f8"></a>
## Two RTX 3090s on a Huananzhi X99-F8, no Resizable BAR setting in the BIOS (works)

**In short:** both cards came up with a 256 MB [memory window](../glossary.md#bar1-the-memory-window) (BAR1), too
small for P2P, and this board's BIOS has no [Resizable BAR](../glossary.md#resizable-bar-above-4g-decoding) setting
at all. [geforce-bar1-resize](../glossary.md#geforce-bar1-resize) grew both windows, and P2P then passed the
[integrity test](../glossary.md#integrity-test), which compares every byte that crosses, at 10.27 GB/s each way. If
your BIOS has no such setting either, this is the report to read.

| | |
|---|---|
| GPU 0 | RTX 3090 24 GB, Colorful iGame Advanced OC (`10de:2204`, subsystem `10de:a042`, vBIOS 94.02.59.00.6F), on its own CPU [root port](../glossary.md#root-port-host-bridge-socket), PCIe 3.0 x16 |
| GPU 1 | RTX 3090 24 GB, Galax Hall of Fame (`10de:2204`, subsystem `7377:140a`, vBIOS 94.02.26.40.72), on its own CPU root port, PCIe 3.0 x16 |
| Machine | Huananzhi X99-F8 (AMI Aptio firmware from 2020), Xeon E5-2690 v4, Ubuntu 26.04, kernel 7.0.0-42; **legacy boot** (CSM), Secure Boot off; **no Re-Size BAR option in the BIOS** |
| Software | the [patched driver](../glossary.md#stock-driver-patched-driver) 615.71.09, geforce-bar1-resize, kernel options `iommu=pt pci=realloc` |
| Who, when | [bluebirdlboro](https://github.com/bluebirdlboro), [geforce-dynbar1-p2p#5](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/5), 2026-11-14: a compatibility report sent to the original repository of the patched driver, not reproduced here |

**Result:** P2P works, and the data was checked. `p2p-check.sh --integrity`: **ALL PASS**, 264 cases, 2112
transfers, 1403.6 GiB byte-exact (`nvidia-smi topo -m`: [`PHB`](../glossary.md#phb-sys-node-pix-nv2), the path
through the CPU). Peer copies (256 MiB x 20, contents checked): 10.27 GB/s each way, 19.64 GB/s both ways at once,
the same as the original repository's own X99 machine (10.27 / 19.33 GB/s,
[boards.md](../boards.md#what-is-known-board-by-board)).

The memory windows (BAR1): 256 MiB on both cards as found, 32768 MiB on both after geforce-bar1-resize, by two
different routes on the same model in the same machine:

- The Colorful card already listed 32 GiB in its Resizable BAR capability: the tool only resized it (`resize-only` in
  the check's `PLAN` line), `0x610` untouched.
- The Galax card listed nothing larger: the tool armed `0x610` (`VAL=9`) first, then resized.

The tool picks the route per card. A resize-only card still needs
[dynamic BAR1](../glossary.md#static-and-dynamic-bar1) written by the tool (`RMForceStaticBar1=0`), or it keeps
static BAR1 and the driver refuses the pair: that is why
[step 4b](../procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory) sets `DRIVER_OPTION=on` for every card.

**On the way:**

- The build stopped at `nv-linux.h:1280: field 'cxlds' has incomplete type`, because of a `kernel-open/conftest/`
  generated on another kernel ([troubleshooting](../troubleshooting.md#make-modules-fails-in-the-cxl-code)).
- Ubuntu's `71-nvidia.rules` kept `udevadm settle` waiting (20 s), so `p2p-load.sh` went back to the stock driver after
  the patched one had loaded, and the same rules file started `nvidia-persistenced`, which held the driver. Both are
  handled in [step 12](../procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver)
  (with the override, `udevadm settle` took 0.02 s).

**Not tested:** the versions of the tools that this guide uses. The reporter ran the original repositories' tools
(noon-at-cgn's geforce-dynbar1-p2p and geforce-bar1-resize) in November 2026; this guide pins forks of both, with
fixes made since ([procedure step 4b](../procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
[step 9](../procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).

<a id="outside-report-rtx-3080-ti--rtx-3090-on-a-huananzhi-x99-qd3"></a>
## RTX 3080 Ti + RTX 3090 on a Huananzhi X99-QD3, one card on an OCuLink cable (works with limits)

**In short:** P2P works on this pair with the RTX 3080 Ti on an
[OCuLink](../glossary.md#riser-oculink-bifurcation-splitter) cable, and it comes up at every boot (a
[boot install](../glossary.md#trial-load-boot-install)) with [Secure Boot](../glossary.md#secure-boot-mok) on. The
cable's PCIe 3.0 x4 link sets the speed: 3.29 GB/s at best, about a third of the X99-F8 pair above.
[NCCL](../glossary.md#nccl), the library PyTorch and vLLM use to move data between cards, was slower with P2P than
through system RAM for large messages. With a card on an x4 link, measure both.

| | |
|---|---|
| GPU 0 | RTX 3080 Ti 12 GB, MSI (`10de:2208`, subsystem `1462:389b`, vBIOS 94.02.71.40.14), CPU root port through an **OCuLink** cable, PCIe 3.0 x4; BAR1 16384 MiB |
| GPU 1 | RTX 3090 24 GB, Dell (`10de:2204`, subsystem `1028:3880`, vBIOS 94.02.59.00.D6), CPU root port, PCIe 3.0 x16; BAR1 32768 MiB |
| Machine | Huananzhi X99-QD3, Xeon E5-2696 v4, Ubuntu 26.04.1, kernel 7.0.0-43; Secure Boot on, the patched modules signed with a MOK; boot install (`p2p-install.sh`) |
| Software | the patched driver 615.71.09, geforce-bar1-resize, kernel options `intel_iommu=on iommu=pt`, CUDA 13.2, NCCL 2.32.3 |
| Who, when | [QuantBox723](https://github.com/QuantBox723), [geforce-dynbar1-p2p#4](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/4), 2026-11-11: a compatibility report sent to the original repository of the patched driver, not reproduced here |

**Result:** `p2p-check.sh` after the reboot **ALL PASS** (`topo -p2p r` and `w`: `OK`, P2P
[offered](../glossary.md#offered-and-verified); no [Xid](../glossary.md#xid), [AER](../glossary.md#aer) or DMAR
lines); integrity test **PASS**, 264 cases, 1403.6 GiB byte-exact. `p2pBandwidthLatencyTest`, P2P off (through system
RAM) -> **on**:

| | |
|---|---|
| 3080 Ti -> 3090 | 2.51-2.52 -> **3.29 GB/s** |
| 3090 -> 3080 Ti | 2.45-2.46 -> **2.84 GB/s** |
| Both ways at once | not reported -> 3.45-3.46 GB/s |
| GPU latency | 13.4-15.0 -> **1.01-1.13 µs** |

The x4 link sets the speed: about a third of the X99-F8 pair's one way, a sixth both ways.

**NCCL** 2.32.3 went `via SHM/direct` by default (an Intel CPU:
[troubleshooting](../troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)). With
`NCCL_P2P_LEVEL=PHB` it went `via P2P/direct pointer`, but large messages were slower than through system RAM. On a
pair with an x4 link, measure both.

**On the way:** **after the integrity test the RTX 3090 stayed in P2** at about 165 W and full clocks, 0 % use, no
process left, until a reboot
([troubleshooting](../troubleshooting.md#after-the-integrity-test-a-card-stays-in-p2-at-full-clocks)).

**Not tested:**

- Whether this BIOS has a Resizable BAR setting, and which route each card's BAR1 took, was not reported.
- The versions of the tools that this guide uses. The reporter ran the original repositories' tools (noon-at-cgn's
  geforce-dynbar1-p2p and geforce-bar1-resize) in November 2026; this guide pins forks of both, with fixes made
  since ([procedure step 4b](../procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
  [step 9](../procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).

<a id="outside-report-four-rtx-2080-ti-on-an-x79-board"></a>
## Four RTX 2080 Ti on an Intel X79 board (works)

**In short:** P2P works between all four cards, every pair checked. With it, llama.cpp ran one model in tensor split
6 to 56 % faster on prompts and 8 to 18 % faster in generation. Layer split gained nothing, and vLLM and ComfyUI,
which exchange data through NCCL, did not gain. The board needed a boot option before the cards would start with
their larger memory windows.

| | |
|---|---|
| Cards | 4x RTX 2080 Ti 11 GB (TU102, four identical chips), windows grown to 16 GiB with T1-T3 of [turing.md](../turing.md) |
| Board | Intel X79, Xeon E5-2680 v2 (one socket); every pair through the CPU (`PHB`); slots and links not reported |
| Software | Ubuntu 26.04, this guide's patched driver 615.71.09 |
| Who, when | [CryptoHolmes](https://x.com/CryptoHolmes): [post on X](https://x.com/CryptoHolmes/status/2125435768625889784), [issue 2](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/2); not reproduced here |

**Result:** the reporter's workloads, all at 150 W and 1650 MHz, P2P off -> on. In the llama.cpp rows `pp512` is the
speed of reading a 512-token prompt and `tg128` the speed of generating 128 tokens, both in tokens per second:

| Workload | P2P off | P2P on | Change |
|---|---|---|---|
| llama.cpp Qwen3.5-4B Q8, 4-GPU tensor split, pp512 / tg128 (all-to-all) | 1037 / 77.7 | 1618 / 90.0 | +56 % / +16 % |
| llama.cpp Qwen3.8-27B Q6, tensor split, tg128 (all-to-all) | 33.0 | 38.9 | +18 %, prompt runs out of memory |
| llama.cpp Qwen3.8-27B Q6, tensor split, pp512 / tg128 (pairs) | 255 / 33.0 | 304 / 35.7 | +19 % / +8 % |
| llama.cpp Qwen3.6-35B-A3B Q4, tensor split, pp512 / tg128 (pairs) | 939 / 67.2 | 993 / 73.7 | +6 % / +10 % |
| llama.cpp layer split, any model | | | none |
| ComfyUI Raylight, Wan 2.1 1.3B, 2 / 4 GPUs (NCCL), time | 79.2 / 48.5 s | 77.3 / 50.5 s | -2 % / +4 % |
| vLLM 0.34.0 Qwen3-14B FP16, TP4 throughput (NCCL) | 1152 tok/s | 1111 tok/s | -4 % |
| vLLM 0.34.0 Qwen3-14B FP16, TP2 x PP2 throughput (NCCL) | 857 tok/s | 710 tok/s | -17 % |

Tensor split gains and layer split does not, as with the Tesla P40s
([their report](#outside-report-four-tesla-p40s-on-a-dual-socket-x99)). The NCCL programs did not gain here.
"All-to-all" means peer access between all four cards at once, and "pairs" is explained under On the way.

The copies themselves: the integrity test passed on all six pairs: 3.1 to 5.2 GB/s one way, 10.4 GB/s both ways,
0.9 µs.

**On the way:**

- **The board's 64-bit window.** After the resize every card failed to start: the windows had moved to addresses the
  CPU does not decode. A `memmap=` boot option fixed it
  ([troubleshooting](../troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage)).
  That board has room for four 16 GiB windows and no more.
- **Unloading the driver after the failed start crashed the kernel**: reboot instead (same entry).
- **Leftover packages of Ubuntu's prebuilt 595 modules** stopped `p2p-load.sh`
  ([procedure step 3](../procedure.md#leftovers-of-ubuntus-prebuilt-modules)).
- **Clock lock.** These four cards [fall off the bus](../glossary.md#falls-off-the-bus) without a 1650 MHz clock
  lock, and the driver swap drops it
  ([procedure step 13](../procedure.md#13-trial-load-nothing-is-installed-a-reboot-returns-to-stock)).
- **NCCL** went through system RAM until `NCCL_P2P_LEVEL` was set, as on any Intel CPU
  ([troubleshooting](../troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
- **Peer access between all four cards at once** left about 5.3 of 11 GB usable per card, a limit of the driver they
  ran that fork commit `b70b69c` changes (checked on three RTX 3090s since;
  [troubleshooting](../troubleshooting.md#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them)).
  "Pairs" in the table means peer access only between cards 0-1 and 2-3 (the reporter's llama.cpp change), which
  avoids it.

**Not tested:**

- The report does not say whether `NCCL_P2P_LEVEL` was set in the runs of the NCCL programs, or whether vLLM's custom
  [all-reduce](../glossary.md#all-reduce) was on.
- `tools/p2p_patterns` was not run, so the
  [machine reset](../troubleshooting.md#the-machine-resets-data-fabric-sync-flood) with reads both ways is still
  untested on identical cards.
- The slots and links of the cards were not reported.

<a id="outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server"></a>
## Five RTX 2080 Ti 22 GB in a four-socket HP ProLiant DL580 (works with limits)

**In short:** between cards on different CPU sockets, every copy that was checked arrived right, but P2P was far
slower than the detour through system RAM: 0.23 GB/s for peer writes, about 25 times slower by the reporter's
estimate. Every pair of PCIe
cards in this machine is on two sockets, so P2P only made things slower there. On such a machine, put the cards that
exchange data on one socket. The driver this guide pins now refuses pairs on two sockets, as NVIDIA's own does.

| | |
|---|---|
| Cards | 5x RTX 2080 Ti modified to 22 GB (four `10de:1e07`, one `10de:1e04`, all TU102), windows grown to 32 GiB with geforce-bar1-resize |
| Machine | HP ProLiant DL580 Gen9, 4x Xeon E7-8890 v4 (Broadwell-EX). Each card on its own CPU root port (`8086:6f08`, `8086:6f04`), PCIe 3.0 x16: three cards on three sockets, two on the fourth, those two joined by an NVLink bridge. `nvidia-smi topo -m`: `SYS` between every pair except the bridged one, `NV2` (two links); the reporter's table is in [troubleshooting](../troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory) |
| Software | AlmaLinux 10, kernel 6.12, this guide's patched driver 615.71.09 built through the fork's DKMS package, before `acd74cf` |
| Who, when | [gordan-bobic](https://github.com/gordan-bobic), [issue 3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3); not reproduced here |

**Result:** works, but between sockets slower than through system RAM.

- **P2P offered** on all ten pairs with that build (`nvidia-smi topo -p2p r` and `w`: `OK`); the data below.
- **NVLink pair:** 60.8 GiB copied byte-exact in 192 cases, about 38 GB/s on 256 MiB copies. NVLink is not PCIe P2P:
  NVIDIA's stock driver offers it too.
- **Two cards on two sockets:** 246 of 252 cases, every one byte-exact both ways, up to 4 GiB, then the test's time
  limit ([troubleshooting](../troubleshooting.md#p2p-checksh---integrity-times-out-on-a-slow-pair-every-case-clean)). No
  `Xid`, AER or DMAR events.
- **Speed between sockets:** 0.23 GB/s for peer writes, 1.3 GB/s for peer reads. Copies from system RAM to a
  card peak at a little over 12 GB/s on that machine, so even a copy staged through system RAM (two such trips) is
  about 25 times faster than the peer writes, by the reporter's estimate. ACS and the IOMMU made no real difference
  (at most 0.4 GB/s with both off). Every pair of PCIe cards in this machine is on two sockets, so P2P only made
  things slower there.

That is the path between the sockets, which NVIDIA's own driver refuses on these CPUs, and the patched driver did not.
The pinned commit refuses it too
([troubleshooting](../troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)).

**On the way:**

- **The windows.** geforce-bar1-resize's plain resize failed with `ENOSPC` on the CPU root ports (the firmware had
  sized their windows to 289 MiB). Its optional layout module rearranged them, and every card got a 32 GiB BAR1
  through `0x610` (the frame-buffer size override of turing.md's T1; it sets the window size and has nothing to do
  with the path the data takes). No BIOS change was needed: each socket's 64-bit range is 128 GiB.
- Also in the report: `nvAssertFailedNoLog: Assertion failed: value == 1 @ kern_disp_0400.c:236` twice per boot on one
  card. That line is in `kdispDetectSliLink_v04_00`, NVIDIA's test for an SLI bridge between two cards (it drives a pin
  on one card and reads it on the other), stock code that the fork does not change. Read from the source; not seen
  here.

**Not tested:**

- The fix on two sockets. After the fix the reporter's `nvidia-smi topo -p2p r` shows
  [`TNS`](../glossary.md#ok-gns-cns-tns-ns) (topology not supported) for the nine pairs between sockets and `OK` for
  the NVLink pair. That is the expected table, but NVIDIA's own driver shows the same one, and which of the two was
  loaded is not reported yet, so the fix still waits for its first run on two sockets.
- Two cards on one socket of a four-socket Xeon E7 have not been measured: here the only two are the NVLink pair,
  which CUDA connects over NVLink.

<a id="outside-report-rtx-2070--rtx-3060-on-an-x570"></a>
## RTX 2070 + RTX 3060 on an ASUS X570 board, two generations (works)

**In short:** an RTX 2070 and an RTX 3060 are cards of two [generations](../glossary.md#card-generations), which
CUDA does not pair by itself. With a [patched copy of `libcuda`](../glossary.md#the-shim-the-patched-copy-of-libcuda),
route 1 of [mixed-generations.md](../mixed-generations.md), they got P2P: a second pair of cards and a second board
for that route. In llama.cpp it changed generation very little: 91.6 tokens per second through system RAM, 92.1 with
P2P. The big step there was tensor split itself (65.8 for the best layer split). Copies between the cards rose from
4.07 / 3.91 to 6.59 GB/s. The machine needed `iommu=pt`.

| | |
|---|---|
| GPU 0 | RTX 3060 12 GB (GA106, Ampere), X570 chipset slot, PCIe 4.0 x4, Resizable BAR 16 GiB |
| GPU 1 | RTX 2070 8 GB (TU106, Turing), CPU slot, PCIe 3.0 x16; memory window grown to 8 GiB by geforce-bar1-resize after the card's USB-C controller was removed ([turing.md T2](../procedure.md#t2-add-the-usb-c-pre-step)) |
| Machine | ASUS TUF GAMING X570-PRO, Ryzen 7 5800X, Ubuntu 26.04, kernel 7.0.0-44 |
| Software | driver 615.71.09 with the fork, a patched copy of `libcuda` ([M2](../procedure.md#m2-patch-a-copy-of-libcuda)), NCCL 2.32.6 (the build from [nccl-vramshare](https://github.com/Cinderella-Man/nccl-vramshare), which acts as stock NCCL when CUDA offers peer access), kernel options `amd_iommu=on iommu=pt pcie_aspm=off` |
| Who, when | [Gavinbombay](https://github.com/Gavinbombay), [#6](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/6), 2026-11-28; not reproduced here |

**Result:** llama.cpp, Qwen3-8B Q4_K_M with `-sm tensor`: 91.6 tokens/s generated with NCCL through system RAM, 92.1
with P2P, against 65.8 for the best layer split; for generation the step to tensor split was the big one, not P2P.

The copies: medians of 7 runs; the reporter checked every copy with SHA-256 (this guide's integrity test was not
reported); no Xid, AER or DMAR lines:

| | Stock driver (through system RAM) | Route 1 |
|---|---|---|
| `nvidia-smi topo -p2p r` | `NS` both ways | `OK` both ways |
| Copy 256 MiB, 3060 -> 2070 / 2070 -> 3060 | 4.07 / 3.91 GB/s | **6.59 / 6.59 GB/s** |
| 4-byte copy, 3060 -> 2070 / 2070 -> 3060 | 19.9 / 20.5 µs | 8.5 / 5.7 µs |
| PyTorch 2.11 all-reduce, 64 MiB fp16 | 3.97 GB/s | 6.47 GB/s |
| NCCL's route in llama.cpp | `via SHM/direct` | `via P2P/direct pointer` |

- 6.59 GB/s is about the limit of the [chipset slot](../glossary.md#cpu-slot-cpu-lanes-chipset-slot)'s PCIe 4.0 x4
  link: an RTX 3090 in the X570 chipset slot of another board here moved 6.60 GB/s ([boards.md](../boards.md)).
- P2P and the 8 GiB window were back after a cold reboot.

**On the way:**

- With Ubuntu's default IOMMU mode the kernel logged `IO_PAGE_FAULT` under load from both cards, and NVMe drives
  dropped off during heavy writes; both stopped with `iommu=pt`
  ([troubleshooting](../troubleshooting.md#peer-copies-faster-than-the-link-allows-or-io_page_fault-from-nvidia)).
- Qwen3-30B-A3B ran out of memory on the 8 GB card with `-sm tensor` at its even split: on cards with different
  memory, split by memory with `-ts` ([procedure step 15](../procedure.md#llamacpp-build-it-with-nccl), step 3 of
  the llama.cpp build).

**Not tested:**

- Prompt speed with and without P2P was not compared.
- This guide's integrity test was not reported: the byte-exact check is the reporter's own, with SHA-256.

<a id="outside-report-four-tesla-p40s-on-a-dual-socket-x99"></a>
## Four Tesla P40s on a dual-socket X99, NVIDIA's stock driver (works with limits)

**In short:** Tesla P40s need no patch: NVIDIA's own [driver 580](../glossary.md#driver-580-595-615) offers them
P2P, but only between two cards on the same CPU socket. As found, every copy between them came back wrong without
any error, until the IOMMU was put in passthrough mode (`iommu=pt`). In llama.cpp a pair in tensor split generated
21.6 tokens per second against 12.9 on one card. Most of that gain does not need P2P, which added 4-6 %.

| | |
|---|---|
| Cards | 4x Tesla P40 24 GB (GP102), each on PCIe 3.0 x16, 32 GiB BAR1 from the factory |
| Board | dual-socket Intel X99, VT-d on, two cards on each socket |
| Software | Ubuntu, kernel 7.0, NVIDIA's stock driver 580.178.04 ([closed](../glossary.md#closed-driver-open-kernel-modules), unpatched), CUDA 12.0 |
| Who, when | an outside report, [issue 1](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/1), with a [full write-up](https://gist.github.com/Cavemanmining/896bd4fa826da665525c9d2f9742bcff); not reproduced here |

**Result:** the driver offered P2P inside each socket's pair (`nvidia-smi topo -p2p r`: `OK`, CUDA peer access both
ways) and not across the sockets (`TNS`, topology not supported: P2P does not cross the link between the two CPUs).
Pair cards by socket.

In llama.cpp the pair ran a 32B dense model (Q4_K_M) about two-thirds faster than one card with tensor split
(`-sm tensor`: 12.9 -> 21.6 tokens/s generated), while layer split gave nothing (12.9). Most of that gain does not need
P2P: `GGML_CUDA_P2P=1` (llama.cpp enables peer access only when it is set) added 4-6 % of it (20.8 -> 21.6 tokens/s on
the 32B, 63.9 -> 67.9 on an 8B). Doing that exchange through NCCL (llama.cpp's `GGML_CUDA_ALLREDUCE=nccl`) added
another 6-9 % generation and 14-23 % prompt speed, with `NCCL_P2P_LEVEL=PHB` set: on an Intel board NCCL uses no P2P
between two CPU slots without it
([troubleshooting](../troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).

**With `iommu=pt`** ([the fix, in pascal-and-volta.md](../pascal-and-volta.md#the-fix-iommu-passthrough)): 192 of 192
cases byte-exact, 128 GiB copied, no `DMAR` or `Xid` lines. That was the reporter's own test (random buffers from
1 MiB to 4 GiB, each copy compared byte by byte, peer access off and on), not this repository's integrity test, on
one pair. `p2pBandwidthLatencyTest` and the reporter's copies, P2P off (through system RAM) -> **on**:

| | Both directions of the pair |
|---|---|
| Copy latency, GPU-timed | 13.8-14.3 -> **1.0 µs** |
| Copy latency, CPU-timed | 7.3-7.9 -> **2.3-2.4 µs** |
| Both directions at once | 16.1 -> **19.2 GB/s** (+19 %) |
| One direction | 11.6 -> 10.3 GB/s (slower with P2P) |

Passthrough also sped up the copies through system RAM, from 9.90 / 8.72 to 11.7 / 11.6 GB/s.

**On the way:** **as found**, with the IOMMU in Ubuntu's default translated mode (`DMA-FQ`): every peer copy came
back wrong, 12 of 12 cases (1-16 MiB, both directions), while every CUDA call returned success. The only sign was in
the [kernel log](../glossary.md#kernel-log):

```
DMAR: [DMA Write NO_PASID] Request device [xx:00.0] fault addr ... [fault reason 0x05] PTE Write access is not set
```

It is Intel's version of the V100 machine's `IO_PAGE_FAULT`
([pascal-and-volta.md](../pascal-and-volta.md#as-found-p2p-works-but-data-is-lost)): the IOMMU blocks the writes into
the other card. Here both directions were lost, and on PCIe 3.0 x16 links the speed gave nothing away. Copies with
peer access off, through system RAM, were byte-exact.

**Not tested:**

- This repository's integrity test: the 192 cases were the reporter's own test, on one pair.
- `tools/p2p_patterns` was not run.

## Add your report

Tell us how it went on your cards and your board, working or not. A failure is as useful as a success: it saves the
next owner of the same board an evening. Open an issue in
[this repository's issues](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues) and include:

- the output of `python3 tools/which-setup.py`, run in this repository's folder;
- your cards, and the slot each one sits in;
- the board;
- the driver: its version, and whether it is NVIDIA's own or this guide's patched build;
- what you ran: the integrity test, a benchmark, your own program;
- the result, working or not, with the numbers or the error line you saw.

Your machine then gets a section on this page, a row in the table at the top, and a row in
[compatibility.md](../compatibility.md).
