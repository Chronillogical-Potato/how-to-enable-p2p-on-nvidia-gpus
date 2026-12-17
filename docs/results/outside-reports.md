<a id="outside-reports"></a>
# Did it work for someone with your cards? Reports from readers' machines

- **What you find here:** every report a reader sent about their own machine: the cards, the board, what worked,
  what failed, and each number they measured. All of them are about
  [P2P](../glossary.md#p2p-peer-to-peer-peer-access): the cards send data straight to each other instead of through
  [system RAM](../glossary.md#system-ram).
- **In short:** fourteen machines with a full report so far; shorter reports have a row in
  [compatibility.md](../compatibility.md#readers-machines-outside-reports) and in
  [boards.md](../boards.md#what-is-known-board-by-board). On every one, the copies that were checked arrived byte for
  byte once the machine was set up right. One machine, on an Intel desktop CPU, cannot have P2P at all: its CPU passes
  writes between the cards but not reads ([intel.md](../intel.md)). Not every pair was checked on every machine: each report says what was. What that bought depended on the program. llama.cpp with one model in
  [tensor split](../glossary.md#tensor-parallel-tensor-split-layer-split) gained most:
  [prompts](../glossary.md#prompt-processing-and-generation) 6 to 56 % faster and generation 8 to 18 % faster on
  four RTX 2080 Ti, prompts 7 % faster on an RTX 5070 Ti + RTX 5060 Ti. Layer split gained nothing, and vLLM and
  ComfyUI did not gain on the four RTX 2080 Ti. On four RTX 3090s vLLM went from 21 to 96 tokens per second for one
  user, but a new PCIe switch arrived together with P2P, and the two were not measured apart. On two RTX 5090s vLLM gave
  many users at once 21-24 % more tokens per second, and the first token came 13-21 % sooner. Three limits came up:
  cards on two CPU sockets (no P2P, or P2P about 25 times slower than through system RAM), a card on a narrow x4
  link, and copies that came back wrong without any error until
  [`iommu=pt`](../glossary.md#iommu-passthrough-iommupt) was set, or on RTX 50 cards until two driver settings were.
- **Who it is for:** you, before you start: look for your cards or your board in the table below. And you again once
  you have a result, working or not: [add your report](#add-your-report).

Thank you to everyone who sent one. My own machines are in [setups.md](setups.md), and every machine tried so far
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
| [Four RTX 3090s](#outside-report-four-rtx-3090s-behind-a-pex88096-switch-on-an-x470), behind a PCIe switch | ASRock X470 Taichi Ultimate, Ryzen 9 3950X; a Broadcom PEX88096 PCIe 4.0 switch card in the CPU slot | **works**: all six pairs, 26.36 GB/s each way, three pairs checked byte for byte; vLLM 21 -> 96 tokens/s for one user, with the switch and P2P arriving together | [#7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7), 2026-12-02 |
| [RTX 5070 Ti + RTX 5060 Ti 16 GB](#outside-report-rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850), two different RTX 50 chips | ASUS ProArt B850-CREATOR, Ryzen 5 9600X; NVIDIA's own driver 620.85.02, no patch | **works**: every copy checked with `p2p_patterns` once three settings were in, 18-21 GB/s; llama.cpp prompts 7 % faster, generation the same | [#8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8), 2026-12-03 |
| [Three RTX 3090s](#outside-report-three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302), every card at x16 on CPU lanes | Supermicro H12SSL-i, EPYC 7302, one socket | **works**: every byte checked on all three pairs, 26.4 GB/s each way; llama.cpp in tensor split generates 69 % faster than layer split, at the same prompt speed | [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1) |
| [RTX 3060 + RTX 3090](#outside-report-rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf), both in CPU slots | Alienware, Intel Core i9-10900KF; this guide's patched driver 620.73.04 | **does not work, on any driver**: the CPU passes writes between its slots, not reads; the driver refuses the pair, as designed. VRAMShare works there | [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10), 2026-12-14/15 |
| [Two RTX 5090s](#outside-report-two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi), 32 GB each | ASUS Pro WS TRX50-SAGE WIFI, Threadripper 9960X; NVIDIA's own driver 615.71.09, no patch; Secure Boot on | **works**: every copy checked with `p2p_patterns`, 25-28 GB/s; vLLM 21-24 % more tokens/s for many users at once, first token 13-21 % sooner | [issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11), 2026-12-15 |
| [Four RTX 3060s](#outside-report-four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650), three GA106 and one GA104 | ASUS PRIME B650-PLUS, Ryzen 5 9600; all four behind a PEX8749 PCIe 3.0 switch card | **works with limits**: the three GA106 pairs passed the integrity test at 6.59 GB/s each way; CUDA refused the GA104 with the others (the shim not tried) | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3), 2026-12-06 |
| [Two RTX 3060s](#outside-report-two-rtx-3060s-ga104-on-an-msi-b550-a-pro), both GA104 | MSI B550-A PRO, Ryzen 5 3600; one card in the chipset slot | **works**: integrity test passed, at the chipset slot's 3 GB/s; HyperQwen +20 % with 96 clients | [geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5), 2026-12-14 |
| [Three RTX 3060s](#outside-report-three-rtx-3060s-two-chips-on-a-gigabyte-x570-ud), one GA106 and two GA104, with the chip shim | Gigabyte X570 UD, Ryzen 5 3600; two cards behind the chipset | **works**: integrity test passed on every pair, the two chipset cards included; NCCL 22 % faster at 16 MiB with the shim and `NCCL_P2P_LEVEL=PHB`; a 35B vision model ran across all three | [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7739457931), 2026-12-15 and 12-16 |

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

<a id="outside-report-four-rtx-3090s-behind-a-pex88096-switch-on-an-x470"></a>
## Four RTX 3090s behind a PEX88096 PCIe switch on an ASRock X470 (works)

**In short:** four RTX 3090s sit on one PCIe switch card, a Broadcom PEX88096, in the board's CPU slot. Each card
has its own PCIe 4.0 x16 link to the switch. P2P worked on all six pairs, at 26.4 GB/s each way, although the board
itself is PCIe 3.0. With the switch and P2P together, vLLM with the model split across all four cards generated
4.5 times faster for one user. The switch and P2P arrived together, so how much of that is P2P alone was not
measured. Behind the switch, the cards' memory windows took three extra steps.

| | |
|---|---|
| Cards | 4x RTX 3090 24 GB (GA102): NVIDIA (vBIOS 94.02.59.00.AF, the card the firmware starts the display on), MSI liquid-cooled (94.02.42.00.F1), NVIDIA Founders Edition (94.02.27.00.02), Gigabyte (94.02.42.80.88); each on its own port of the switch at PCIe 4.0 x16; power capped at 250 W; BAR1 32768 MiB on all four |
| Board | ASRock X470 Taichi Ultimate, Ryzen 9 3950X, 128 GB ECC RAM; the switch card (Broadcom PEX88096, PCIe 4.0) in the board's CPU x16 slot, linked to the CPU at PCIe 3.0 x16; the reporter found no IOMMU (AMD-Vi) on this board |
| Software | this guide's [patched driver](../glossary.md#stock-driver-patched-driver) 615.71.09 (the fork at commit `e5ad35d`, built from Ubuntu's `nvidia-dkms-open-615.71.09` package), boot install; noon-at-cgn's geforce-bar1-resize 0.2 (`5346660`) with its layout module, one check removed (see On the way); stock `libcuda`; Ubuntu 26.04.1, kernel 7.0.0-44, `iommu=pt`, Secure Boot off; vLLM in a container (a 0.30.1 development build with the reporter's own patches) |
| Who, when | [lewismacnow](https://github.com/lewismacnow), [#7](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7), 2026-12-02, more numbers [on 2026-12-04](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/7#issuecomment-7416626039); not reproduced here |

**Result:** P2P offered on all six pairs, both directions (`nvidia-smi topo -p2p r` and `w`: `OK` everywhere). No
Xid, AER or DMAR lines at any boot since. Copies between the cards, 256 MiB, from the integrity test:

| Pair | One way | The other way | Both ways at once |
|---|---|---|---|
| GPU 0 + GPU 2 | 26.36 GB/s | 26.36 GB/s | 52.20 GB/s |
| GPU 0 + GPU 3 | 26.36 GB/s | 26.36 GB/s | 52.20 GB/s |

- By the reporter, every pair runs at this speed: every card has its own PCIe 4.0 x16 link to the switch.
- 26.36 GB/s is more than a PCIe 3.0 x16 link can carry. So the copies stay inside the switch and never pass the CPU.
- That is the speed of three RTX 3090s on the CPU slots of an EPYC server board at PCIe 4.0 x16 (26.4 GB/s,
  [boards.md](../boards.md#what-is-known-board-by-board)).
- The integrity test passed on three of the six pairs: 264 cases each, both directions, 4 KiB to 4 GiB, every word
  compared, 1,403.6 GiB per pair. Which three was not reported.

**vLLM**, Qwen3.8-27B (int4, W4A16 GPTQ), the same model, container and 250 W cap before and after. Tokens per second
generated (all users together) and read from a 10K-token prompt, cold. Before the switch, two cards sat on the
board's CPU slots at PCIe 3.0 (6.7 / 6.6 GB/s). The other two sat behind an ASMedia ASM1184e, a small switch with a
PCIe 2.0 x1 link (0.38 GB/s). P2P was off on every pair (`GNS`).

| How the model is split | 1 user | 4 users | 8 users | 12 users | 10K-token prompt |
|---|---|---|---|---|---|
| Before: [tensor parallel](../glossary.md#tensor-parallel-tensor-split-layer-split) over four cards (TP4) | 21.1 | 51.1 | | 80.1 | 145.7 |
| Before: two by two (TP2 x PP2) | 39.8 | 75.9 | | 121.1 | 325.2 |
| Before: two by two, a later run | 37.7 | 61.4 | 79.7 | 97.2 | not measured again |
| Before: layer split over four cards (PP4) | 44.8 | | | 399 | 1,824 |
| **After: TP4, on the switch, with P2P** | **96.1** | **307.7** | **580.0** | **785.6** | **4,338** |

- Before, tensor parallel was the slowest shape: every layer's exchange between the cards crossed the 0.38 GB/s link.
  After, it is the fastest: 2.1 times the best old shape for one user (96.1 against 44.8), 2.4 times for the prompt
  (4,338 against 1,824).
- Two things changed at once: the switch replaced the slow links, and P2P came on. A run on the switch with P2P off
  (`NCCL_P2P_DISABLE=1`) would split the gain between them; it was not made.
- At 100K tokens the old shapes read prompts at 145.9 (TP4), 345.3 (two by two) and 2,959 (PP4) tokens per second.
  After the change, 100K was not measured for this model.
- The after row is one run; the reporter's repeated runs landed within 1-2 % of each other.

Two more models on the same four cards, after the change only (no run before the switch or without P2P), tensor
parallel over four cards, tokens per second:

| Model | 1 user | More users together | 10K-token prompt |
|---|---|---|---|
| Inkling 2 Mini (26.4B mixture of experts, 3.4B active; this shape only) | 184.6 | 313.6 (2), 329.6 (4), 353.1 (8) | 9,046 |
| Qwen4-35B-A3B W4A16 FP8PLE, with the model's own speculative decoding (MTP), fp8 cache | 182.4 | 584.9 (4), 1,013.7 (8), 1,383.1 (12), 1,674.1 (16) | 9,453 |

The Qwen4 model read prompts of 25K to 100K tokens at 9,430 to 9,773 tokens per second, and a 1M-token prompt at
7,032 (137.5 s to the first token).

**On the way:**

- **One card's memory window could not grow by itself.** The Founders Edition card lists only 256 MiB in its
  [Resizable BAR](../glossary.md#resizable-bar-above-4g-decoding) capability; the other three list 32 GiB. The driver
  refused every pair with that card, half of all pairs
  ([troubleshooting](../troubleshooting.md#kernel-log-dynbar1p2p--bar1-is-smaller-than-vram-bar1-p2p-not-advertised)).
  geforce-bar1-resize's `0x610` route (`VAL=9`) grew it to 32 GiB.
- **Behind the switch the plain resize failed** with `No space left on device`: the firmware had sized the switch's
  windows for the cards' windows at boot. geforce-bar1-resize's optional layout module (`gbr_layout`) repacked every
  window below the [root port](../glossary.md#root-port-host-bridge-socket), and then the resize went through. This
  guide's step 4b installs the tool with that module off; here it was needed
  ([the fork's pcie-switches.md](https://github.com/Cinderella-Man/geforce-bar1-resize/blob/main/docs/pcie-switches.md)).
- **The layout module refused the whole switch** (`is the boot VGA device`), because one card behind it is the card
  the firmware starts the display on. All four cards share one root port, so that one card blocks all four. The
  machine has no screen and no firmware framebuffer, as the tool's own check said, so the reporter removed that check
  (two lines). The change is proposed upstream as
  [geforce-bar1-resize PR #6](https://github.com/noon-at-cgn/geforce-bar1-resize/pull/6), still open on 2026-12-10.
  The fork this guide pins has the same check
  ([its console.md](https://github.com/Cinderella-Man/geforce-bar1-resize/blob/main/docs/console.md)).
- **The switch's empty ports went to sleep** seconds after boot (runtime suspend), and the layout module refuses a
  sleeping bridge (`is runtime-suspended`, `is in D3`). A systemd drop-in that wakes every function below the switch
  before the resize fixed it:

  ```ini
  # /etc/systemd/system/geforce-bar1-resize.service.d/10-wake-switch.conf
  [Service]
  ExecStartPre=-/bin/sh -c 'for d in /sys/bus/pci/devices/*; do case "$(readlink -f "$d")" in */<root-port>/<switch-upstream>/*) echo on > "$d/power/control" 2>/dev/null ;; esac; done'
  ```

  `<root-port>` and `<switch-upstream>` are the PCI addresses of the board's root port and of the switch's upstream
  port, from `lspci -tv`.
- **The driver must not load before the resize.** With the stock Ubuntu image it loaded from the initramfs about 6 s
  into the boot, and the resize skipped every card (`already bound to nvidia, skip`). Keeping it out of the initramfs
  fixed that, as in [procedure step 16a](../procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs).
- **After a kernel update the stock driver came back, with no error anywhere**: `nvidia-smi` fine, `topo -p2p r`
  `GNS` on every pair. The boot install is for one kernel;
  [procedure step 17](../procedure.md#17-kernel-and-driver-updates) brings P2P back
  ([troubleshooting](../troubleshooting.md#nvidia-smi-shows-gns-again-after-a-reboot)). The reporter also found that
  a config file that sets `KVER` wins over `KVER=` on the command line; not checked here.
- **A riser not pushed fully home** brought one card up at PCIe 4.0 x8. Its pairs ran at 13.20 GB/s instead of
  26.36, while `topo -p2p r` still said `OK`. Reseated, the card came up at x16 and 26.36 GB/s. If one pair runs at
  half the speed of the others, check the seating first.
- **A liquid-cooled card with a dead pump** failed the integrity test at case 263 of 264
  (`cudaErrorLaunchFailure`), at 95 °C. The card reset (Xid 154), and the driver lost it. After the pump was fixed
  and the card reseated, the pair passed. A failure at the very end of the test with a hot card is heat, not the
  driver.

**Not tested:**

- How much of the vLLM gain is P2P and how much the switch's faster links: the run with P2P off on the switch was not
  made.
- NCCL's route: its `via P2P` line (`NCCL_DEBUG=INFO`) was not shown.
- The integrity test on the other three pairs.
- llama.cpp and training.
- The switch ports' ACS settings were not reported, and this board has no IOMMU. A board with the IOMMU on may
  behave differently behind the same switch.
- The versions of the tools that this guide uses. The reporter ran the patched driver at fork commit `e5ad35d` and
  noon-at-cgn's geforce-bar1-resize at `5346660` with one check removed; this guide pins later commits of both
  forks, with fixes made since ([procedure step 4b](../procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
  [step 9](../procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).

<a id="outside-report-rtx-5070-ti--rtx-5060-ti-16-gb-on-an-asus-b850"></a>
## RTX 5070 Ti + RTX 5060 Ti 16 GB on an ASUS B850 board, two different RTX 50 chips (works)

**In short:** an RTX 5070 Ti and an RTX 5060 Ti, two different chips, got P2P on NVIDIA's own driver 620, with no
patched driver, once three things were set. With the first but without the second, P2P was offered and every copy
came back wrong, with no error. In llama.cpp with the model split across both cards (tensor split), P2P read
prompts 7 % faster; generation stayed the same.

| | |
|---|---|
| GPU 0 | RTX 5070 Ti 16 GB (GB203, Blackwell; `10de:2c05`, subsystem `1462:5315`, vBIOS 98.03.58.00.98), CPU lanes, PCIe 5.0 x8; BAR1 16384 MiB, as large as its memory |
| GPU 1 | RTX 5060 Ti 16 GB (GB206, Blackwell; `10de:2d04`, subsystem `1043:8a07`, vBIOS 98.06.39.40.F8), CPU lanes, PCIe 5.0 x8; BAR1 16384 MiB |
| Machine | ASUS ProArt B850-CREATOR WIFI NEO (BIOS 1204), Ryzen 5 9600X; `nvidia-smi topo -m`: `PHB`; an AMD Radeon RX 9070 XT in the same machine, not part of the pair; CachyOS, kernel 7.3.7 |
| Software | NVIDIA's own driver 620.85.02 with its [open kernel modules](../glossary.md#closed-driver-open-kernel-modules), no patch; this guide's chip-ID [shim](../glossary.md#the-shim-the-patched-copy-of-libcuda); CUDA 13.5, NCCL 2.32.7 (the distribution's package); kernel options `amd_iommu=pgtbl_v2 iommu=pt pcie_aspm=off pci=realloc,skip_isa_align,big_root_window` |
| Who, when | [SharkEzz](https://github.com/SharkEzz), [#8](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/8), 2026-12-03; not reproduced here: this guide has no RTX 50 card |

**Result:** every copy right in both directions, checked with [`tools/p2p_patterns`](../../tools/p2p_patterns.cu),
10 s per test, with the shim. No Xid or AER lines during any test.

| Test | [Static BAR1](../glossary.md#static-and-dynamic-bar1), without `RMPcieP2PType=1` | All three settings |
|---|---|---|
| `r01` | 72.5 GB/s, **DATA WRONG** (`bad0fb00`) | 18.38 GB/s, **DATA OK** |
| `r10` | 68.3 GB/s, **DATA WRONG** (`bad0fb00`) | 18.90 GB/s, **DATA OK** |
| `cewbi` 1 MiB | 66.6 GB/s, **DATA WRONG** | 20.72 GB/s, **DATA OK** |
| `cerbi` 1 MiB | 51.4 GB/s, **DATA WRONG** | 18.57 GB/s, **DATA OK** |
| `cewbi` / `cerbi` 256 MiB | | 21.02 / 21.02 GB/s, **DATA OK** |
| `cewbi` / `cerbi` 4100 B | | 1.56 / 0.97 GB/s, **DATA OK** |

The wrong runs were faster than a PCIe 5.0 x8 link can carry (about 32 GB/s): the data was not arriving.

llama.cpp (upstream master, built with NCCL), Qwen3.8-27B UD-Q4_K_XL, `llama-bench -p 2048 -n 128 -fa 1 -r 3`, tokens
per second. The P2P rows ran with the shim:

| Setting | Prompt (2048 tokens) | Generation (128 tokens) |
|---|---|---|
| layer split (the default) | 2,003 | 30.5 |
| `-sm tensor`, even split, NCCL through system RAM (`via SHM/direct`) | 1,662 | 41.9 |
| `-sm tensor -ts 1/1`, P2P (`via P2P/direct pointer`) | 1,755 | 42.5 |
| `-sm tensor -ts 2/1`, NCCL through system RAM | 2,165 | 55.7 |
| **`-sm tensor -ts 2/1`, P2P** | **2,323** | **55.5** |
| `-sm tensor -ts 2/1`, P2P, `NCCL_P2P_READ_ENABLE=1` | 1,970 | 55.5 |

- The big step for generation was tensor split itself: 30.5 -> 55.7 tokens per second against layer split. P2P then
  added 7 % on prompts (2,165 -> 2,323) and nothing on generation.
- `-ts 2/1` gives the RTX 5070 Ti two thirds of the model. It was the best of 1/1, 3/2, 2/1, 5/2 and 3/1.
- `NCCL_P2P_READ_ENABLE=1` (the cards read from each other instead of writing) made prompts 15 % slower here. On two
  RTX 3090s on an AMD X570 the same setting was faster
  ([troubleshooting](../troubleshooting.md#nccl-over-p2p-on-amd-cpu-lanes-faster-when-the-cards-read-nccl_p2p_read_enable1)).
- `-ub 2048` did not help (1,632 / 42.0 with an even split, without P2P).
- The answers did not change: 200 tokens of greedy output (`llama-completion`) were byte for byte the same with P2P
  and without it.

The three settings, as they worked. The two option lines go into a file in `/etc/modprobe.d/`; the addresses are
this machine's cards:

```
options nvidia NVreg_EnableResizableBar=1 NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:01:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;pci=0000:03:00.0;RMForceStaticBar1=1;RMIncreaseRsvdMemorySizeMB=24;"
```

1. **Static BAR1** on each card: `RMForceStaticBar1=1` with `RMIncreaseRsvdMemorySizeMB=24`. geforce-bar1-resize's
   formula gave at least 20 for the RTX 5070 Ti (402 MiB reserved) and 13 for the RTX 5060 Ti (424 MiB); 24 was used
   on both. Both cards then had 450 MiB reserved and started, with no `static bar1 mapping` error.
2. **The BAR1 kind of P2P**: `RMPcieP2PType=1` with `RMForceP2PType=1`. With static BAR1 and
   [`ForceP2P=0x11`](../glossary.md#forcep2p) but without these two, every test was `DATA WRONG` (the table above).
3. **The chip-ID shim**, for CUDA. CUDA refused peer access between the two different chips: `tools/p2p_access`
   printed `NO` both ways while the driver said `OK`. With [`tools/turing/chipid-shim.c`](../../tools/turing/chipid-shim.c)
   and `P2P_CHIP_IMPL_MAP=0x1b0:0x6:0x3` it printed `YES` both ways. Architecture `0x1b0` is Blackwell; the shim
   reports the RTX 5060 Ti's chip (GB206, `0x6`) as the RTX 5070 Ti's (GB203, `0x3`). It is the same shim that two
   different Turing chips need ([procedure step T5](../procedure.md#t5-cuda-and-the-integrity-test)).

**On the way:**

- P2P offered (`OK` both ways), and every copy wrong at 51-72 GB/s, until settings 1 and 2 were both in place
  ([troubleshooting](../troubleshooting.md#rtx-50-with-16-gb-ok-and-peer-access-but-copies-lose-their-data)).
- CUDA refused the pair until the shim (setting 3).
- `tools/which-setup.py` still said `CUDA P2P now: no (nvidia-smi: read OK, write OK)`: it does not load the shim. It
  also listed NVIDIA's own driver as still to do, although that driver was running. And it suggested
  `NCCL_P2P_READ_ENABLE=1`, which made prompts 15 % slower here.

**Not tested:**

- This guide's integrity test (`p2p-check.sh --integrity`): it needs the guide's patched driver. The data checks are
  `p2p_patterns` and llama.cpp's identical output.
- Which keys are needed on their own: only the full set, and the set without `RMPcieP2PType=1` and
  `RMForceP2PType=1`, were run.
- vLLM, PyTorch, training, and a long run.

<a id="outside-report-three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302"></a>
## Three RTX 3090s on a Supermicro H12SSL-i, EPYC 7302, every card at x16 on CPU lanes (works)

**In short:** three RTX 3090s on a server board with one CPU, each on its own CPU root port at PCIe 4.0 x16, with
this guide's patched driver. Every byte arrived on all three pairs, at 26.4 GB/s each way. In llama.cpp, tensor
split with [NCCL](../glossary.md#nccl) and P2P generated 69 % faster than llama.cpp's default layer split, at the
same prompt speed. Without P2P, tensor split read prompts three times more slowly. NCCL needed `NCCL_P2P_LEVEL`,
and `NCCL_P2P_READ_ENABLE=1` made prompts 45 % slower. This is the machine behind the second row of the README's
table.

| | |
|---|---|
| Cards | three Gigabyte RTX 3090 24 GB (GA102), each at PCIe 4.0 x16; 32 GiB memory windows, grown by the reporter's own service before the driver loads |
| Board | Supermicro H12SSL-i, AMD EPYC 7302 (one socket). Every card on its own CPU root port, over two of the CPU's root complexes: `nvidia-smi topo -m` says `PHB` for one pair and `NODE` for the other two. No switch, no chipset; `iommu=pt` |
| Software | Ubuntu 26.04, kernel 7.0.0-44, driver 615.71.09 with the fork at `85929ec`, as a trial load; CUDA Toolkit 12.4; llama.cpp `8cb0d98c`; NCCL from a Python package (2.30.7 in the follow-up run; not recorded for the first); cards capped at 300 W |
| Who, when | [Rooster-Cogburn77](https://github.com/Rooster-Cogburn77), [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1), 2026-11-29, with a follow-up in the same issue; not reproduced here |

**Result:** the [integrity test](../glossary.md#integrity-test) passed on all three pairs: 264 cases and 1,403.6 GiB
each, 4.1 TiB in all, 26.4 GB/s each way and 51.2 GB/s both ways at once on every pair. With peer access between
all three cards, each card allocated 23,552 MiB, and every write into it from the other two was right
([`tools/p2p_peermap`](../../tools/p2p_peermap.cu)).

llama.cpp, Qwen3.8-27B Q4_K_M, `llama-bench -p 2048 -n 512 -r 3`, tokens per second for prompts / generation. The
stock column ran on NVIDIA's stock driver 595.91.07 and kernel 7.0.0-43, the other on the patched 615.71.09 and
kernel 7.0.0-44:

| Setting | Stock driver, no P2P | Patched driver |
|---|---|---|
| layer split (llama.cpp's default), `-ub 512`, built without NCCL | 2,711 / 42.7 | 2,711 / 42.7 |
| tensor split, `-ub 2048`, built without NCCL | 795 / 41.4 | 794 / 41.7 |
| tensor split, `-ub 2048`, NCCL, `NCCL_P2P_LEVEL` unset (NCCL through system RAM on both) | 860 / 67.5 | 848 / 67.2 |
| **tensor split, `-ub 2048`, NCCL, `NCCL_P2P_LEVEL=PHB`** (NCCL over P2P) | | **2,742 / 72.3** |
| tensor split, `-ub 512`, NCCL: unset / `PHB` | 824 / 67.5 | 2,343 / 72.3 |
| The follow-up run: `PHB` / `PHB` with `NCCL_P2P_READ_ENABLE=1` | | 2,795 / 73.3 against 1,546 / 73.0 |

- **Against layer split, the gain is in generation**: 42.7 -> 72.3 tokens per second (+69 %), with prompts level
  (2,711 -> 2,742).
- **Tensor split needs the fast exchange for its prompts.** Through system RAM they ran at 860, with P2P at 2,742:
  3.2 times faster. `NCCL_P2P_LEVEL=SYS` gave the same as `PHB`.
- **NCCL alone added 8 % on prompts** (795 -> 860) and 63 % on generation (41.4 -> 67.5). On my three RTX 3090s it
  added 3.9 times on prompts. Why this machine's route through system RAM is so slow beside its P2P is not known.
- **`NCCL_P2P_READ_ENABLE=1` cost 45 % on prompts** (two runs each, alternating). The reporter's integrity report
  shows how it can: between the two root complexes, programs on one card read the other card's memory 5.4 times more
  slowly than they write to it (906 against 169 ms for 4 GiB). Inside one root complex reads were slightly faster.
- A second model, Qwen3.8-Flash-Next (IQ2_XS), `-ub 2048`: tensor split with NCCL and P2P 2,293 / 79.4, against
  1,379 / 76.6 through system RAM. Layer split: 1,820 / 73.6 on the stock driver, 1,952 / 73.8 on the patched one.

**On the way:**

- NCCL stayed on system RAM until `NCCL_P2P_LEVEL` was set
  ([troubleshooting](../troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
- `p2p-install.sh` refused the boot install because of the reporter's own `install nvidia` line in modprobe.d
  ([troubleshooting](../troubleshooting.md#p2p-installsh-refuses-other-modprobed-lines-set-the-options-this-install-owns-or-hook-nvidia)).
  The reporter then loaded the build at every boot through their own service: two reboots, and the integrity test
  `ALL PASS` again.

**Not tested:** the driver's 620.73.04 version in these runs (the reporter ported the fork to it afterwards; the
numbers here are 615.71.09), two cards only, vLLM, and what holds this machine's route through system RAM back.

<a id="outside-report-rtx-3060--rtx-3090-on-an-intel-core-i9-10900kf"></a>
## RTX 3060 + RTX 3090 on an Intel Core i9-10900KF, both in CPU slots (does not work)

**In short:** the first Intel desktop CPU reported here. Its two CPU slots pass one card's writes into the other card's
memory but not its reads, so CUDA's peer access, which needs both, is impossible on any driver. This guide's patched
driver refused the pair, as designed. Forced to allow writes only, the driver said yes, but CUDA still gave no peer
access. What worked instead was [VRAMShare](https://github.com/Cinderella-Man/vramshare), which writes only on such a
CPU: llama.cpp's prompts 11-13 % faster and NCCL 1.5 times as fast as through system RAM. Why, and what to do on such
a machine: [intel.md](../intel.md).

| | |
|---|---|
| Cards | RTX 3060 12 GB (GA106) and RTX 3090 24 GB (GA102), each in a CPU slot at PCIe 3.0 x8 (root ports `00:01.0` and `00:01.1`) |
| Board | Alienware, Intel Core i9-10900KF (Comet Lake, 10th generation); IOMMU in passthrough (`intel_iommu=on iommu=pt`) |
| Software | Ubuntu 26.04, kernel 7.0; this guide's patched driver 620.73.04, built and installed by the reader with the procedure |
| Who, when | [issue 10](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/10), 2026-12-14; the reader then lent the machine and I ran the tests over SSH, 2026-12-15 |

**Result:**

- **The install was clean.** Both memory windows large enough, zero errors in the kernel log, `p2p-check.sh`
  `SETUP OK`. `nvidia-smi topo -p2p r` said `TNS` both ways: the driver's refusal for this CPU, as designed.
- **Writes cross, reads do not.** With VRAMShare's copy test, each card wrote 64 MiB into the other at 6.6 GB/s, every
  word right. Every word read across came back as `0xffffffff` (1,048,576 of 1,048,576), at an impossible 10 GB/s, with
  no line in the kernel log and no PCIe error report.
- **No P2P with writes only.** Loaded with `NVreg_RegistryDwords=ForceP2P=0x10` (writes forced on, reads not),
  `nvidia-smi topo -p2p w` said `OK`, but `cudaDeviceCanAccessPeer` stayed 0 both ways, and NVIDIA's NCCL logged that
  P2P is disabled. The driver was put back without it. Reads forced on too was not run: every read would be wrong.
- **VRAMShare** (its `nvidia-drm` built from the same patched tree, its NCCL fork from commit `2be69edb`), against
  NVIDIA's NCCL through system RAM: NCCL's all-reduce 6.0 against 4.0 GB/s; llama.cpp's tensor split with Qwen3.8-27B
  Q4_K_M 1,140-1,190 against 1,025-1,060 prompt tokens/s (+11-13 %) and 40.0 against 38.6 generated; Qwen4-35B-A3B
  +7 % on prompts, +5 % generated; PyTorch training a GPT model of 350M parameters +6.5 %. Every result was checked: 0
  wrong. VRAMShare's report has every number:
  [its results](https://github.com/Cinderella-Man/vramshare/blob/main/docs/results/nccl.md#rtx-3060--rtx-3090-on-the-two-cpu-slots-of-a-core-i9-10900kf-works-writes-only).
- llama.cpp's default layer split needs no P2P: it read 8K-token prompts fastest of all here (1,660 tokens/s) and was
  the fastest at everything on the mixture-of-experts model.

**On the way:** the reader's first copy test was a modified one that asked for a CPU mapping of the other card's
memory; the driver refuses that on any machine. The repository's own test, unmodified, gave the result above.

**Not tested:** NVLink, a PCIe switch card, a card behind the chipset, three or more cards, other Intel generations.

<a id="outside-report-two-rtx-5090s-on-an-asus-pro-ws-trx50-sage-wifi"></a>
## Two RTX 5090s on an ASUS Pro WS TRX50-SAGE WIFI, NVIDIA's own driver (works)

**In short:** two RTX 5090s got P2P on NVIDIA's own driver 615.71.09, with no patched driver, no shim and Secure Boot
on. Every copy that was checked arrived byte for byte. In vLLM, with one model split across both cards, P2P gave many
users at once 21-24 % more tokens per second, and the first token came 13-21 % sooner. A training job cut in two
stages gained nothing. Unlike the 16 GB RTX 50 cards, these 32 GB cards needed no reserved-memory setting.

| | |
|---|---|
| Cards | 2x RTX 5090 32 GB (GB202, Blackwell; `10de:2b85`, MSI, subsystem `1462:5300`, vBIOS 98.02.2E.40.9F), both capped at 500 W. GPU 0 on CPU lanes at PCIe 5.0 x16, GPU 1 on CPU lanes at PCIe 5.0 x8. BAR1 32768 MiB on both as they came, as large as their memory: nothing to resize |
| Board | ASUS Pro WS TRX50-SAGE WIFI (BIOS 1203), AMD Threadripper 9960X, 125 GiB RAM; `nvidia-smi topo -m`: `NODE` |
| Software | Ubuntu 22.04.5, kernel 5.15.0-208; NVIDIA's own driver 615.71.09 with its [open kernel modules](../glossary.md#closed-driver-open-kernel-modules) (DKMS), no patch; CUDA 13.4; [Secure Boot](../glossary.md#secure-boot-mok) on; kernel option [`iommu=pt`](../glossary.md#iommu-passthrough-iommupt) (the IOMMU was translating before, `DMA-FQ`) |
| Who, when | [csotherden](https://github.com/csotherden), [issue 11](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/11), 2026-12-15; not reproduced here: this guide has no RTX 50 card |

**Result:** every test of [`tools/p2p_patterns`](../../tools/p2p_patterns.cu) ended `DATA OK`, 10 s each (`rbi` 30 s).
No Xid, AER or `IO_PAGE_FAULT` lines in any test.

| Test | Speed | Data |
|---|---:|---|
| `r01` / `r10` | 25.22 / 25.55 GB/s | **DATA OK** |
| `rbi`, 36 blocks x 512 threads | 21.81 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 1 MiB | 27.81 / 25.16 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 256 MiB | 28.12 / 28.10 GB/s each way | **DATA OK** |
| `cewbi` / `cerbi` 4112 B | 1.34 / 0.79 GB/s each way | **DATA OK** |

- In `rbi` both cards read each other's memory at once. At 36 x 512 that load resets the test rig's machine
  ([compatibility](../compatibility.md#both-cards-reading-each-others-memory-at-once-the-machine-resets)). Here it ran
  clean, and also with 680 blocks x 256 threads over 256 MiB (20 s, 22.8 GB/s each way). The machine did not reset.
- `which-setup.py`'s copy check: 64 MiB each way at 28.5 GB/s, every byte right.

How long one transfer takes, from the reporter's own small test: a copy through pinned system RAM against one
`cudaMemcpyPeerAsync` over P2P (medians, data checked):

| | Through system RAM | P2P |
|---|---:|---:|
| 4 bytes, one way | 8.2 µs | 4.6 µs |
| 40 MiB, one way | 2.20 ms | 1.47 ms |
| 40 MiB, both ways at once | 2.28 ms | 1.50 ms |

vLLM (nightly `0.30.1rc1.dev616+g1a001d584`, with its own NCCL 2.30.7) ran `nvidia/Qwen3.8-27B-NVFP4` split across
both cards (`--tensor-parallel-size 2`), with 3 draft tokens (MTP), an fp8 KV cache and `--max-num-seqs 64`. Each of
three settings ran twice, in the order A B C C B A, with the server restarted for each run. The means of the two runs:

| | A: through system RAM (`via SHM/direct`) | B: NCCL over P2P (`via P2P/CUMEM`) | C: vLLM's own all-reduce over P2P | C against A |
|---|---:|---:|---:|---:|
| First token, 2,048-token prompt | 264 ms | 211 ms | **210 ms** | -21 % |
| First token, 32,768-token prompt | 4.77 s | 3.92 s | **3.90 s** | -18 % |
| First token, 131,072-token prompt | 27.2 s | 23.8 s | **23.7 s** | -13 % |
| Generation, 1 user | 220 tokens/s | 224 | **238** | +8 % |
| Generation, 8 users at once, total | 897 tokens/s | 1,010 | **1,089** | +21 % |
| Generation, 32 users at once, total | 1,301 tokens/s | 1,603 | **1,613** | +24 % |

- A is `NCCL_P2P_DISABLE=1 --disable-custom-all-reduce`, B is `--disable-custom-all-reduce`, and C is vLLM's default.
  vLLM picks C by itself once the driver offers P2P
  ([vLLM's own all-reduce](../glossary.md#vllms-own-all-reduce-custom-all-reduce)). Its log goes from `Custom
  allreduce is disabled because your platform lacks GPU P2P capability` to `Using ['CUSTOM', 'PYNCCL'] all-reduce
  backends`.
- The load: prompts cut from source code, each used once per pass (no prefix-cache hits), greedy, 512 tokens out
  (`ignore_eos`), about 1,500 tokens of code in for the generation rows. 1,014 requests, no errors.
- The generation rows vary more than the first-token rows: with one user, B's two runs gave 212 and 235 tokens/s.
- The answers were not compared: two runs of A already differ from each other on long greedy replies. No garbled text
  was seen, and no quality benchmark was run.

Training (the reporter's own CUDA code, a model cut in two pipeline stages, 42 MB of activations and gradients across
the link): 46,665 tokens/s through system RAM against 46,712 with P2P, the means of four alternated runs each. That
is noise: the transfers already ran beside the compute, so faster ones freed nothing. Three steps gave bit-identical
weights either way.

The settings, as they worked. The two lines go into a file in `/etc/modprobe.d/`; the addresses are this machine's
cards:

```
options nvidia NVreg_RegistryDwords="ForceP2P=0x11;RMForceP2PType=1;RMPcieP2PType=1"
options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:21:00.0;RMForceStaticBar1=1;pci=0000:c3:00.0;RMForceStaticBar1=1;"
```

- [`ForceP2P=0x11`](../glossary.md#forcep2p) offers P2P. `RMForceP2PType=1` with `RMPcieP2PType=1` asks for the
  BAR1 kind of P2P. `RMForceStaticBar1=1` forces [static BAR1](../glossary.md#static-and-dynamic-bar1) on each card.
  `nvidia-smi topo -p2p r` went from `GNS` to `OK`.
- **No `RMIncreaseRsvdMemorySizeMB`.** BAR1 is as large as the card's memory, as on the 16 GB cards, but
  geforce-bar1-resize's formula comes out negative here: (32607 - 405 + 2) - (32768 - 512) = -52 MiB. Both cards
  started, with no `static bar1 mapping` error.

**On the way:**

- The options did nothing at first. After the reboot `nvidia-smi topo -p2p r` still said `GNS`, and
  `/proc/driver/nvidia/params` showed `RegistryDwords: ""`, although the file was right. On this install the NVIDIA
  driver loads from the initramfs, which carries its own copy of `/etc/modprobe.d`.
  `sudo update-initramfs -u -k "$(uname -r)"` and another reboot fixed it
  ([troubleshooting](../troubleshooting.md#driver-options-do-nothing-after-a-reboot)).
- `tools/staged_baseline` printed `(CUDA peer access)` once P2P was on, but measured the same as before (27.8 GB/s, and
  10 µs for 4 bytes). It never turns peer access on, so its copies still went through system RAM. Its output now says
  so.

**Not tested:** which of the settings are needed on their own; this guide's integrity test (it needs the guide's
patched driver); `NCCL_P2P_READ_ENABLE=1`; driver 620; llama.cpp; more than two cards.

<a id="outside-report-four-rtx-3060s-behind-a-pex8749-switch-on-an-asus-b650"></a>
## Four RTX 3060s behind a PEX8749 switch on an ASUS B650, three of one chip (works with limits)

**In short:** three RTX 3060s on the GA106 chip passed this guide's integrity test on every pair, behind a PCIe 3.0
switch card. The fourth RTX 3060 is a GA104, a different chip: CUDA gave it no peer access with the others, before
the driver was even asked. The chip shim, which made such a pair work on another reader's machine
([below](#outside-report-three-rtx-3060s-two-chips-on-a-gigabyte-x570-ud)), was not tried here. On the patched driver the RTX 3060 is opt-in: each card needs
`RMDynBar1P2PEnable=1`.

| | |
|---|---|
| Cards | 4x RTX 3060 12 GB: three GA106 (`10de:2504`, LHR; Gigabyte, Peladn, NVIDIA reference), one GA104 (`10de:2487`, NVIDIA reference); each at PCIe 3.0 x8 behind the switch; BAR1 16384 MiB each, from geforce-bar1-resize |
| Board | ASUS PRIME B650-PLUS, Ryzen 5 9600, 128 GB RAM; a PEX8749 PCIe 3.0 switch card (one x16 link to the CPU slot shared by four cards) in the CPU's x16 slot, x8 to each card |
| Software | Arch Linux, kernel 6.18.66-1-lts; this guide's patched driver 615.71.09 (the fork at `13533a2e`), built as a DKMS package; per card `RMForceStaticBar1=0;RMDynBar1P2PEnable=1` at every boot; kernel options `amd_iommu=on iommu=pt pcie_aspm=off pci=realloc`; Secure Boot off |
| Who, when | [ffr31mr](https://github.com/ffr31mr), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3), 2026-12-06; not reproduced here |

**Result:**

- **The three GA106 pairs:** the integrity test passed on each, 264 cases and 1,403.6 GiB byte-exact both ways.
  6.59 GB/s each way and 12.4 GB/s both ways at once, what PCIe 3.0 x8 carries. No Xid, AER or DMAR lines.
- **The three pairs with the GA104:** `nvidia-smi topo -p2p r` said `OK`, and the driver logged no refusal, but
  `cudaDeviceCanAccessPeer` was 0 both ways. CUDA refuses two different chips of one generation, so the test did not
  run them.
- llama.cpp in layer split on all four cards generated 61.3-61.6 tokens/s with a 35B Q8 model. Nothing was run with
  P2P off, so that number says nothing about P2P.

**On the way:** `p2p-check.sh` printed two `FAIL` lines for `.ko` files that an earlier manual build had left in the
build folder. The modules loaded were the DKMS ones, and they were right.

**Not tested:** the chip shim on the GA104 pairs; anything with P2P off for comparison; NCCL.

<a id="outside-report-two-rtx-3060s-ga104-on-an-msi-b550-a-pro"></a>
## Two RTX 3060s (GA104) on an MSI B550-A PRO, one in the chipset slot (works)

**In short:** two RTX 3060s on the GA104 chip passed this guide's integrity test, one card in the chipset slot and
one in the CPU slot, at the chipset slot's speed of about 3 GB/s. It is the first report for the GA104. In the
reader's HyperQwen server with the model split across both cards, P2P gave 20 % more tokens per second with 96
clients at once.

| | |
|---|---|
| Cards | 2x ZOTAC RTX 3060 12 GB, GA104 (`10de:2487`, subsystem `19da:b617`, vBIOS 94.04.71.00.AD); BAR1 16384 MiB on both as they came. Card A in the chipset slot at PCIe 3.0 x4, card B in the CPU slot at PCIe 4.0 x16; `PHB` |
| Board | MSI B550-A PRO (MS-7C56), Ryzen 5 3600 |
| Software | Gentoo, kernel 7.3.8; this guide's patched driver 620.73.04 (the fork at `cfcccdc`), trial load with `P2P_ENABLE=1`, then installed for every boot; CUDA 13.0; `iommu=pt`; Secure Boot off |
| Who, when | [EmilienIT](https://github.com/EmilienIT), [geforce-dynbar1-p2p#5](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/5), 2026-12-14; not reproduced here |

**Result:**

- **Integrity test** on the trial load: 264 of 264 cases, 1,403.6 GiB byte-exact both ways. After the install and a
  reboot, a shorter run (256 MiB at most): 192 of 192. No Xid, AER or DMAR lines.
- **Copies** (256 MiB x 20, checked): 3.28 GB/s from A to B, 2.70 GB/s from B to A, 5.21 GB/s both ways at once. The
  chipset slot's PCIe 3.0 x4 link sets the speed.
- NCCL 2.30.7 chose P2P (`P2P/CUMEM`) both ways by itself after the reboot.
- **HyperQwen**, two cards in tensor parallel, NCCL at `NCCL_P2P_LEVEL=PHB`, P2P off against on: 96 clients with short
  prompts and 512 tokens out each, 1,157 -> 1,384 tokens/s (+20 %); Vision at 8 clients, 381 -> 438 tokens/s
  (+15 %, retries counted). The reader's numbers:
  [syv-ai/HyperQwen#575](https://github.com/syv-ai/HyperQwen/issues/575).

**On the way:** on this kernel the build needed `-mfunction-return=thunk-extern` for the main NVIDIA module.

**Not tested:** llama.cpp; more than two cards.

<a id="outside-report-three-rtx-3060s-two-chips-on-a-gigabyte-x570-ud"></a>
## Three RTX 3060s, two different chips, on a Gigabyte X570 UD, with the chip shim (works)

**In short:** an RTX 3060 on the GA106 chip and two on the GA104 got P2P on every pair, with this guide's chip-ID
[shim](../glossary.md#the-shim-the-patched-copy-of-libcuda) for CUDA. Every pair passed the integrity test, both
mixed pairs included. Two of the cards sit behind the X570's chipset, and that pair passed as well: on the Intel Z390
and the AMD B550 tried before, two cards behind one chipset got nothing through. NCCL needed the shim and
`NCCL_P2P_LEVEL=PHB` together to use P2P between all three cards; a 16 MiB all-reduce then took 22 % less time. A
35B vision model then ran split across all three cards, over P2P.

| | |
|---|---|
| Cards | 3x RTX 3060 12 GB: GPU 0 GA106 (`10de:2504`) and GPU 1 GA104 (`10de:2487`) in chipset slots at PCIe 4.0 x4, GPU 2 GA104 in the CPU slot at PCIe 4.0 x16; BAR1 16 GiB each |
| Board | Gigabyte X570 UD, Ryzen 5 3600 |
| Software | Gentoo, kernel 7.3.8; this guide's patched driver 620.73.04 (the fork at `cfcccdc`), per card `RMDynBar1P2PEnable=1`; CUDA 13.0; `iommu=pt`; the shim with `P2P_CHIP_IMPL_MAP=0x170:0x6:0x4` |
| Who, when | [EmilienIT](https://github.com/EmilienIT), [geforce-dynbar1-p2p#3](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7739457931), 2026-12-15, trying the shim at my suggestion; the model and the second chipset pair 2026-12-16 ([follow-up](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/3#issuecomment-7787582208)); not reproduced here |

**Result:**

- **CUDA:** without the shim it paired only the two GA104 cards (2 of 6 directions). The shim reports the GA106
  (implementation `0x6`) as a GA104 (`0x4`) under Ampere (architecture `0x170`): 6 of 6.
- **Integrity test** (the fork's `p2p-integrity` binary, 4 GiB at most): 264 of 264 cases, 1,403.6 GiB byte-exact both
  ways, on all three pairs. The driver's refusal and BAR1 gate counters stayed at 0, and so did the PCIe error
  counters. The kernel log was not checked.

| Pair | Chips | Slots | One way | Both ways at once |
|---|---|---|---:|---:|
| GPU 0 + GPU 1 | GA106 + GA104 | both behind the chipset | 6.45 GB/s | 6.45 GB/s in all |
| GPU 0 + GPU 2 | GA106 + GA104 | chipset + CPU | 6.59 GB/s | 12.73 GB/s in all |
| GPU 1 + GPU 2 | GA104 + GA104 | chipset + CPU | 6.59 GB/s | 12.73 GB/s in all |

**NCCL** 2.30.7 from PyTorch 2.14, three processes, a BF16 all-reduce, the medians of three launches:

| Shim | `NCCL_P2P_LEVEL` | Route between the cards | 2 MiB | 16 MiB | 64 MiB |
|---|---|---|---:|---:|---:|
| off | default | system RAM | 1.26 ms | 9.71 ms | 38.5 ms |
| off | `PHB` | P2P on one of the three links | 1.25 ms | 9.66 ms | 38.3 ms |
| on | default | P2P on one of the three links | 1.16 ms | 9.29 ms | 36.8 ms |
| **on** | **`PHB`** | **P2P on all three** | **1.00 ms** | **7.59 ms** | **30.3 ms** |

- The shim alone put the GA106 + GA104 link on P2P, `PHB` alone the link through the CPU; only both did all three.
  Every result was checked on every card. The shim was loaded into each process.
- **A model across all three cards:** HyperQwen (vLLM) with Qwen4-35B-A3B Vision split in three stages (pipeline
  parallel), four requests at once, NCCL on P2P: 231 tokens/s out, 379 with the reader's own change for MTP drafting
  in this layout. Two of the GA104 cards alone in tensor parallel did 281, and 394-397 with drafting: for this
  model, which fits on two cards, the third card added no speed. The reader's numbers:
  [syv-ai/HyperQwen#575](https://github.com/syv-ai/HyperQwen/issues/575#issuecomment-7745697087).
- **The two chipset cards again, both GA104:** later the reader swapped the GA106 for a third GA104, in the same
  chipset slot. That pair passed the integrity test without the shim, 264 of 264 cases, 6.45 GB/s each way.

**Not tested:** the model without the shim (the GA106 was gone by then), so what P2P bought there is not measured;
training; the kernel log during the runs; VRAMShare between the two chipset cards.

## Add your report

Tell me how it went on your cards and your board, working or not. A failure is as useful as a success: it saves the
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
