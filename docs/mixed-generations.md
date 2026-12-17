<a id="two-generations-rtx-2060-turing--rtx-3060-ampere-experimental"></a>
# An RTX 20 or GTX 16 card with an RTX 30 card: P2P between two generations, experimental

- **What you get:** an RTX 20 or GTX 16 card and an RTX 30 card send data straight to each other instead of through
  system RAM. That is [P2P](glossary.md#p2p-peer-to-peer-peer-access), which CUDA refuses between two
  [generations](glossary.md#card-generations). In
  [an outside report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md) an RTX 2070 + RTX 3060
  then generated 92.1 tokens/s in llama.cpp, against 91.6 through system RAM: generation gains little, and prompt
  speed was not compared. The exchange through [NCCL](glossary.md#nccl), the library PyTorch, vLLM and llama.cpp move
  data with, rose from 1.83 to 2.72 GB/s on the test rig's RTX 2060 + RTX 3060.
- **Who it is for:** owners of one RTX 20 or GTX 16 card (Turing) and one RTX 30 card (Ampere) in the same machine.
  If you want to stay on NVIDIA's [stock driver](glossary.md#stock-driver-patched-driver), or your program uses
  Vulkan rather than CUDA, use VRAMShare instead ([below](#the-two-routes)).
- **What you need first:** [procedure.md](procedure.md). Follow it and open its boxes marked *Two generations*, plus
  the *Turing* box of step 4b for the Turing card. This page adds what to check before you start, the trial load for
  this pair, a second route, the undo, why CUDA refuses the pair, and the results.

**Experimental.** Verified here on one pair, one board and one driver version (615.71.09), on 2026-11-24. On driver
620.73.04, which the procedure installs now, route 1 needs the new version of aikitoria's script (procedure M2): it
applies to 620's `libcuda`, but no two-generation pair has run with it yet. Report yours. Route 1 also worked on
an RTX 2070 + RTX 3060 on an AMD X570 board, in an outside report
([the report](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md)). Run the
[integrity test](glossary.md#integrity-test), which compares every byte that crosses, on your own pair before
trusting either route, and keep a way to reach the machine if it hangs.

## The two routes

CUDA never offers peer access, its word for P2P, between cards of two generations, whatever the driver says. On this
pair `cudaDeviceCanAccessPeer` is 0 both ways, and NCCL, PyTorch and vLLM send every GPU-to-GPU copy through system
RAM ([why](#why-cuda-says-no)). On the test rig two ways around that worked, byte-exact in both directions.

| | Route 1: CUDA peer access | Route 2: I/O memory |
|---|---|---|
| Who uses P2P | everything: NCCL, PyTorch, vLLM, CUDA programs | only programs written for it, such as [`tools/p2p_iomem.cu`](../tools/p2p_iomem.cu), run as root |
| Result | integrity test **PASS**, 264 cases, 1.4 TiB byte-exact; NCCL `via P2P`, all-reduce 2.72 GB/s (1.83 without P2P); a 4-byte copy in 2.1 µs (13.5-18 µs through system RAM) | 62 GiB byte-exact; writes 2.93 / 3.28 GB/s, a 4-byte copy in 1.8 µs |
| Changes | NVIDIA's `libcuda` binary (4 bytes, in a copy; [aikitoria's script](https://github.com/aikitoria/open-gpu-kernel-modules/blob/1650e67d6798b88b5184099716002356ea450c9c/patch-libcuda-p2p.py)) | a driver key of the fork, `RMPeerIoMemBar1=1` |
| How | a patched **copy** of `libcuda`, loaded only by the programs you start with it | the GPU writes into the other card's [memory window](glossary.md#bar1-the-memory-window) (BAR1), registered as I/O memory; CUDA's peer check is never asked |

Both routes run at the test rig's ceiling: the RTX 2060 sits in the B550 board's
[chipset slot](glossary.md#cpu-slot-cpu-lanes-chipset-slot), PCIe 3.0 x4 (about 3.3 GB/s each way at most), the RTX
3060 in a CPU slot, PCIe 4.0 x16.

If neither fits, because you want to stay on NVIDIA's stock driver or your program uses Vulkan rather than CUDA, the
fallback is [memory sharing](glossary.md#memory-sharing-vramshare) with
[VRAMShare](https://github.com/Cinderella-Man/vramshare/blob/main/docs/dmabuf-615.md). It is not P2P: Vulkan programs
use it, and NCCL programs through its NCCL fork. It was tested on this same pair
([when to use it](../README.md#when-p2p-is-not-possible-vramshare)).

## Before you start

**1. The procedure up to the build.** Do [procedure.md](procedure.md) steps 1-10, 11a and 16a: BIOS
([step 1](procedure.md#1-bios): **Above 4G Decoding on**, without it no P2P; Resizable BAR on if the BIOS has it),
Ubuntu, driver 620, [IOMMU](glossary.md#iommu-passthrough-iommupt) in passthrough mode, CUDA 13.5, the fork at the
pinned commit, the build, `contrib/config.sh` with both cards' addresses, the initramfs fix.

**2. The Turing card's memory window.** Do
[procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory), the bigger memory window at
every boot, with [turing.md T2](procedure.md#t2-add-the-usb-c-pre-step) before its reboot. `geforce-bar1-resize`
records the RTX 3060 too and leaves it alone: its firmware already gives it a window larger than its memory. Step 4b
sets `DRIVER_OPTION=on`, so the tool writes `RMForceStaticBar1=0` for the RTX 3060 as well. That option switches a
card to [dynamic BAR1](glossary.md#static-and-dynamic-bar1), which
[procedure.md step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10) needs for every card
(with the default `auto` the tool writes it only for the card it enlarges). Check:

```bash
sudo modprobe -c | grep NVreg_RegistryDwordsPerDevice
```

Expected: `pci=0000:04:00.0;RMForceStaticBar1=0;pci=0000:2b:00.0;RMForceStaticBar1=0;`, read at the next driver load.

**3. Check both windows.** Each `Region 1` must be at least the card's memory:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'Region 1:.*size=[0-9A-Z]+\]')"; done
```

Expected on the test rig: `[size=8G]` for the RTX 2060 and `[size=16G]` for the RTX 3060.

## M1. Trial load with P2P on

This loads the patched build with P2P on for both cards, until the next reboot: a
[trial load](glossary.md#trial-load-boot-install). Do
[procedure.md step 12](procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver) first
(udev override, mask `nvidia-persistenced`, stop the desktop).
`RMPeerIoMemBar1=1` is the fork's key for route 2; leave `EXTRA_NVIDIA_OPTS` out if you only want route 1:

```bash
cd ~/geforce-dynbar1-p2p
sudo env P2P_ENABLE=1 EXTRA_NVIDIA_OPTS="NVreg_RegistryDwords=RMPeerIoMemBar1=1" contrib/p2p-load.sh --yes
```

Expected: the end of its output shows `OK` in both `topo -p2p` tables, and `events after: Xid 0 AER 0 DMAR 0 ...`.
`OK` means the driver [offers](glossary.md#offered-and-verified) P2P for the pair; the data is checked in the routes
below. Then:

```bash
grep -E '^RegistryDwords' /proc/driver/nvidia/params
```

Expected: `RegistryDwords: "RMPeerIoMemBar1=1"`, and the per-device line with `RMDynBar1P2PEnable=1` for both cards.

## Route 1: CUDA peer access through a patched copy of libcuda

Route 1 gives P2P to every CUDA program you start with the patched copy: NCCL, PyTorch, vLLM. Its steps are in
[procedure.md](procedure.md), in the boxes marked *Two generations* in steps 14 and 15: M2 to M5, starting at
[M2](procedure.md#m2-patch-a-copy-of-libcuda).

## Route 2: I/O memory, without CUDA peer access

Route 2 needs no changed CUDA library: one card writes straight into the other card's memory window. Only programs
written for it can use it, such as [`tools/p2p_iomem.cu`](../tools/p2p_iomem.cu), and they run as root. It needs the
fork's key `RMPeerIoMemBar1=1`, set in M1.

**Move data one way at a time.** Heavy reads in both directions at once reset the whole machine on this test rig
([troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)). The reason is
[below](#how-route-2-works).

### M6. Build and run

This builds the test program, then copies between the two cards in each direction and checks every word:

```bash
sudo apt install -y libvulkan-dev libegl1
cd ~/how-to-enable-p2p-on-nvidia-gpus/tools
nvcc -O2 -arch=native p2p_iomem.cu -o p2p_iomem -lvulkan
```

`libegl1` is for NVIDIA's Vulkan driver, which a machine without a desktop may lack
([troubleshooting](troubleshooting.md#vulkan-finds-no-nvidia-card-on-a-machine-with-no-desktop)).

Then each direction, with GPU numbers as `nvidia-smi` counts them. The first number owns the memory, the second
writes and reads it. Run it with `sudo`: NVIDIA's driver lets only root register I/O memory, and as a normal user the
run stops at `operation not permitted`. (NVIDIA's own key `PeerMappingOverride=1` would open that to every user; this
guide does not use it.)

```bash
sudo env CUDA_DEVICE_ORDER=PCI_BUS_ID ./p2p_iomem 0 1 64
```

```bash
sudo env CUDA_DEVICE_ORDER=PCI_BUS_ID ./p2p_iomem 1 0 64
```

Expected: the last line is `ALL OK`. Without the key, the run stops at `B cannot register A's BAR1 as I/O memory` and
`the driver refuses BAR1 ranges without RMPeerIoMemBar1=1`.

On the test rig, 30 runs of 64 MiB and 1 GiB, 62 GiB checked word by word, 0 errors (medians where runs differ):

| | RTX 3060 into the RTX 2060 | RTX 2060 into the RTX 3060 |
|---|---|---|
| Kernels write | 2.93 GB/s | 3.28 GB/s |
| Copy engine writes | 2.93 GB/s | 3.28 GB/s |
| Kernels read (one direction at a time) | 1.11-1.14 GB/s | 2.85-2.91 GB/s |
| `cudaMemcpyPeer`, through system RAM | 2.47-2.51 GB/s | 2.78-2.79 GB/s |
| 4-byte copy | **1.77 µs** (13.5 µs through system RAM) | **1.78 µs** (18.0 µs through system RAM) |

Writes in both directions at once (two copies with `NO_READ=1`, 1 GiB each): 2.73 + 2.89 = 5.62 GB/s, byte-exact.

To time route 1 with the same steps, run it again with the copy from M2. CUDA then offers peer access, the tool turns
it on, and the `cudaMemcpyPeer` lines say `CUDA peer access` instead of `staged through host RAM`:

```bash
sudo env LD_LIBRARY_PATH=$HOME/libcuda-p2p CUDA_DEVICE_ORDER=PCI_BUS_ID ./p2p_iomem 0 1 64
```

### How route 2 works

CUDA lets a GPU register another PCIe device's memory window as I/O memory
(`cudaHostRegister(..., cudaHostRegisterIoMemory)`) and then read and write it from kernels and
[copy engines](glossary.md#copy-engine). [`tools/p2p_iomem.cu`](../tools/p2p_iomem.cu) uses that between two GPUs:
Vulkan allocates memory on GPU A that the driver maps through A's BAR1, CUDA on A imports it as an ordinary buffer,
and CUDA on B registers the mapping. B then reaches A's memory over PCIe. CUDA's peer check is never asked, so the
architectures do not matter.

NVIDIA's driver refuses to register a range inside a GPU's BAR1 (`overlaps with FB or GPU BAR2` in the
[kernel log](glossary.md#kernel-log)). Its source says why: "an architectural deadlock scenario involved when
full-duplex P2P enabled over BAR1". The fork's key `RMPeerIoMemBar1=1` (set in M1) lifts that one refusal; without it
the driver behaves as before. Heavy reads in both directions at once are the deadlock, which is why data should move
one way at a time.

## Undo

- Route 1: stop using `LD_LIBRARY_PATH=~/libcuda-p2p` and delete `~/libcuda-p2p`. The system library was never
  changed.
- Both: the trial load ends at the next reboot, which loads the stock driver again. Put udev and
  `nvidia-persistenced` back as in [procedure.md](procedure.md#put-udev-and-nvidia-persistenced-back-to-ubuntus-defaults).

## Why CUDA says no

With the fork's driver and P2P switched on, the kernel driver offers P2P for this pair: `nvidia-smi topo -p2p r` shows
`OK` both ways. The refusal is in NVIDIA's closed CUDA library, `libcuda`. At start-up it asks the driver each GPU's
architecture (`0x160` Turing, `0x170` Ampere) and allows peer access only between matching ones. Faking the
architecture does not help: CUDA derives the compute capability from it too (the RTX 3060 then shows up as `sm_75`),
and cannot even create a context on the faked card. Two different chips of the *same* architecture are a smaller
problem, solved by the shim in [turing.md T5](procedure.md#t5-cuda-and-the-integrity-test).

The fork's own pair check knows this and says so:

```
0000:04:00.0 <-> 0000:2b:00.0: not supported (TU104 + GA106: CUDA itself refuses peer access between Turing and Ampere GPUs)
```

## RTX 2060 + RTX 3060, the RTX 2060 in a chipset slot (works)

**In short:** an RTX 2060 and an RTX 3060 send data straight to each other by both routes, and every byte arrived in
both directions. Both routes are as fast as the RTX 2060's slot allows. It ran as a trial load: an install for every
boot is not tested for this pair.

| | |
|---|---|
| Cards | GPU0 `04:00.0`: EVGA GeForce RTX 2060, chip TU104 (`10de:1e89`), Turing, 6 GB, B550 chipset slot, PCIe 3.0 x4. Memory window (BAR1) 8 GB, from [procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory) (turing.md T1-T3) |
| | GPU1 `2b:00.0`: MSI GeForce RTX 3060 VENTUS 2X 12G OC (LHR), chip GA106 (`10de:2504`), Ampere, 12 GB, CPU slot, PCIe 4.0 x16. Memory window (BAR1) 16 GB, from the firmware's Resizable BAR |
| Board | a B550 board, GPU0 behind its chipset |
| Software | Ubuntu 26.04.1, kernel 7.0.0-44-generic, driver 615.71.09 with the fork at `25c929e`, CUDA 13.5, aikitoria's repository at `efed674` |
| Who, when | my test rig, 2026-11-24 |

**Result:** each route's numbers are in [the table of the two routes](#the-two-routes), route 2's in detail under
[M6](#m6-build-and-run), and both beside the copies through system RAM in
[results/setups.md](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md).

**On the way:**

- With the default `DRIVER_OPTION=auto`, `geforce-bar1-resize` writes `RMForceStaticBar1=0` only for the card it
  enlarges, here the RTX 2060. Found on the test rig on 2026-11-25, when Vulkan could map only 4 GB of the RTX 3060's
  16 GB window
  ([VRAMShare troubleshooting](https://github.com/Cinderella-Man/vramshare/blob/main/docs/troubleshooting.md)).
  Step 4b's `DRIVER_OPTION=on` writes it for both cards.
- Heavy reads in both directions at once through route 2 reset the machine
  ([troubleshooting](troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).

<a id="not-tested-yet"></a>
**Not tested:**

- A boot install for this pair (`p2p-enable.sh`, [procedure.md step 16](procedure.md#16-boot-install-make-it-survive-a-reboot)):
  only the trial load above was run here. In the outside report, P2P was still on after a cold reboot.
- vLLM across the two cards (two architectures in one tensor-parallel group).
- Other mixed pairs: one more in the outside report (RTX 2070 + RTX 3060). For RTX 30, 40 and 50 cards,
  aikitoria's fork documents P2P between generations with the same `libcuda` patch.

## Steps moved to the procedure

Sections that were on this page, for older links:

| Step | Now in |
|---|---|
| <a id="m2-patch-a-copy-of-libcuda"></a>M2. Patch a copy of libcuda | [procedure.md](procedure.md#m2-patch-a-copy-of-libcuda) |
| <a id="m3-check-peer-access"></a>M3. Check peer access | [procedure.md](procedure.md#m3-check-peer-access) |
| <a id="m4-integrity-test"></a>M4. Integrity test | [procedure.md](procedure.md#m4-integrity-test) |
| <a id="m5-nccl-pytorch-vllm"></a>M5. NCCL, PyTorch, vLLM | [procedure.md](procedure.md#m5-nccl-pytorch-vllm) |

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="results"></a>Results | [results/setups.md](../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx2060-chipset.md) |
| <a id="outside-report-rtx-2070--rtx-3060-on-an-x570"></a>Outside report: RTX 2070 + RTX 3060 on an X570 | [results/outside-reports.md](../reports/ryzen7-5800x_asus-tuf-gaming-x570-pro_rtx2070_rtx3060-chipset.md) |
