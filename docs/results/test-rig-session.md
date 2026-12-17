# What was done on the test rig (2026-11-22)

- **What you find here:** the log of how this guide's procedure was worked out on my test rig: what was done, in
  the order it happened, with the times and the dead ends.
- **In short:** two RTX 3090s passed their first [integrity test](../glossary.md#integrity-test), which compares
  every byte that crosses between the cards, at 19:30 on the first day: 264 cases, 1403.6 GiB. Before that, the
  [stock driver](../glossary.md#stock-driver-patched-driver) kept coming back every few seconds, from 18:16 to
  19:26. The next day the written procedure was followed twice more, the second time on a fresh Ubuntu 26.04.1
  install by a session that knew only this repository. The same two slots then took four more pairs of cards. The
  limit: all of it is one machine, with one card in a slow slot.
- **Who it is for:** the curious, and anyone who wants to see where a step of [procedure.md](../procedure.md) comes
  from. You do not need this page to set up your own machine: the procedure has every step.

This was reconstructed from the shell history, apt/dpkg logs, the systemd journal of that boot, and the reports of the
upstream scripts. Times are CET. It records where [procedure.md](../procedure.md) comes from, including the dead ends.

## The log at a glance

| When | What | How it ended |
|---|---|---|
| 2026-11-22 | [Hardware](#hardware) and [timeline](#timeline) of the first day: Ubuntu, the driver, the build, the first [trial load](../glossary.md#trial-load-boot-install) | integrity test ALL PASS at 19:30, once the reload loop was found and stopped |
| 2026-11-23 | [State the next morning](#state-the-next-morning-2026-11-23) | back on the stock driver after the reboot; what the session left behind |
| 2026-11-23 | [Re-run from the fork](#re-run-from-the-fork-2026-11-23) | steps 1-16 passed, with no hand patching |
| 2026-11-23 | [Blind run on a fresh Ubuntu 26.04.1 install](#blind-run-on-a-fresh-ubuntu-26041-install-2026-11-23) | steps 6 and 16 failed and step 11c differed; all three are fixed in the procedure since |
| 2026-11-23 | [RTX 3080 pair](#rtx-3080-pair-2026-11-23) | ALL PASS, with nothing rebuilt or reconfigured |
| 2026-11-23 | [RTX 2060 + GTX 1650 SUPER](#turing-pair-rtx-2060--gtx-1650-super-2026-11-23) (Turing) | ALL PASS, after one hard freeze, larger [memory windows](../glossary.md#bar1-the-memory-window) and a [shim](../glossary.md#the-shim-the-patched-copy-of-libcuda) for CUDA |
| 2026-11-23 | [Pascal software check on driver 580](#pascal-software-check-on-driver-580-2026-11-23): RTX 2060 + GTX 1070 Ti | CUDA 12.4 and PyTorch work on both cards; no P2P for this pair ([`NS`](../glossary.md#ok-gns-cns-tns-ns)) |
| 2026-11-23 | [Two P106-090s on driver 580](#two-p106-090s-on-driver-580-2026-11-23) | P2P [offered](../glossary.md#offered-and-verified) by the stock driver, and the full integrity run passed |

## Hardware

| | |
|---|---|
| GPUs | 2x ASUS GeForce RTX 3090 (`10de:2204`, subsystem `1043:87b5`, vBIOS `94.02.42.00.B2`), 24 GiB, BAR1 32 GiB ([Resizable BAR](../glossary.md#resizable-bar-above-4g-decoding)) |
| CPU / board | AMD Ryzen 9 3900X, MSI MPG B550 GAMING PLUS |
| PCIe | GPU0 `04:00.0`: B550 [chipset slot](../glossary.md#cpu-slot-cpu-lanes-chipset-slot), x4. GPU1 `2b:00.0`: CPU slot, x16. `nvidia-smi topo -m`: [`PHB`](../glossary.md#phb-sys-node-pix-nv2) |
| OS | Ubuntu 26.04.1 LTS, kernel `7.0.0-44-generic`, GCC 15.2 |
| Driver | `nvidia-driver-615-open` 615.71.09-0ubuntu0.26.04.2 (DKMS, [open kernel modules](../glossary.md#closed-driver-open-kernel-modules)) |
| CUDA | 13.5.0 (`cuda-toolkit-13-5`, local repo deb) |
| Boot | [Secure Boot](../glossary.md#secure-boot-mok) disabled; `amd_iommu=on iommu=pt` |

## Timeline

### 15:16-16:46: OS and driver

- 15:16: installed from the **Ubuntu 24.04.4** ISO. The installer's third-party driver option pulled
  `nvidia-driver-595-open`.
- 15:59: `apt update && apt upgrade`.
- 16:03-16:23: **release upgrade 24.04 -> 26.04** with the GUI upgrader. It brought kernel `7.0.0-44-generic`.
- 16:29-16:33: remote access tooling (not part of this guide).
- 16:36: `ubuntu-drivers devices`, then `sudo apt install nvidia-driver-615`. That replaced the 595 packages and
  installed `nvidia-dkms-615-open`, `nvidia-firmware-615-615.71.09`, and the rest of the 615 stack. Reboot.
- 16:45: a `gpu-power-limit.service` (oneshot `nvidia-smi -pm 1` and `-pl 250` per card, with
  `Wants=nvidia-persistenced.service`) was created and enabled. It is not needed for P2P, but it later played a part in
  keeping the GPUs busy.

### 16:46-17:58: baseline, CUDA, IOMMU

- `nvidia-smi topo -p2p r` / `-p2p w`: `GNS` between the cards. `nvidia-smi nvlink -s`: nothing (no bridge).
- A small `cudaDeviceCanAccessPeer` program ([`tools/p2p_access.cu`](../../tools/p2p_access.cu)) needed `nvcc`, so
  **CUDA 13.5** was installed from NVIDIA's local repo deb (17:01) and `/usr/local/cuda/bin` added to `PATH`. Result:
  `NO` both ways.
- Checked Resizable BAR (`lspci -vv`: BAR1 32 GiB on both cards), Secure Boot (off), and the
  [IOMMU](../glossary.md#iommu-passthrough-iommupt) (`dmesg | grep AMD-Vi`).
- Added `amd_iommu=on iommu=pt` to `GRUB_CMDLINE_LINUX_DEFAULT`, ran `update-grub`, rebooted (17:58).

### 18:02-18:14: build

- `apt install git build-essential dkms linux-headers-$(uname -r) pciutils`
- `git clone https://github.com/noon-at-cgn/geforce-dynbar1-p2p.git` (HEAD `ab0ee7d4`)
- `make modules`: **failed** in the CXL code. Fixed with Ubsefor's patch:
  `curl -L .../0e23c574...patch -o /tmp/nvidia-cxl-fix.patch && git apply /tmp/nvidia-cxl-fix.patch`
  (now commit [`9504c3e`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/9504c3e0237a2a46c24cb43664b1654b5222a3b3) in the fork).
- `make modules`: **failed** again, this time because `pahole` was missing. 18:08: `apt install pahole`.
- `make modules`: **OK**. Then `sha256sum nvidia*.ko > SHA256SUMS`.
- Edited `contrib/config.sh`: `GPUS="0000:04:00.0 0000:2b:00.0"`, `OUT=<repo>/kernel-open`.
- `contrib/p2p-check.sh --pairs`, then checked the GSP firmware in `/lib/firmware/nvidia/615.71.09/`.

### 18:14-18:19: first trial load

- `sudo env P2P_ENABLE=1 contrib/p2p-load.sh --dry-run`
- `--yes`: refused, because the desktop held the GPUs. `systemctl stop display-manager`.
- `--yes`: refused, because `nvidia-persistenced` held them. `systemctl stop nvidia-persistenced`.
- 18:16:38 `--yes`: the patched module loaded at 18:16:47. A second later udev unloaded it, and stock `nvidia` came
  back. **The reload loop started** (one unload/reload about every 4 s).
- 18:19 `sudo contrib/p2p-check.sh --integrity`: 9 FAIL lines. `nvidia`/`nvidia-uvm` were the stock modules, there was
  no per-device entry, and the result was `NO_P2P`.

### 18:25-18:37: fallback attempts, two script problems

- `p2p-fallback.sh --yes --live`: refused with *restore the RMForceStaticBar1=0 option first*. The scripts expect
  geforce-bar1-resize's per-card line.
- 18:30: wrote `/etc/modprobe.d/zz-geforce-bar1-resize.conf` by hand
  (`options nvidia NVreg_RegistryDwordsPerDevice="pci=0000:04:00.0;RMForceStaticBar1=0;pci=0000:2b:00.0;RMForceStaticBar1=0;"`).
- `p2p-fallback.sh --yes --live` again: its verification reported every stock module `MISSING`. Cause: Ubuntu's
  `.ko.zst`. 18:37: patched `resolution()` in `contrib/common.sh` (now commit [`e5ad35d`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/e5ad35de7fe517ffa85ff6d057777be7cb9ff465) in the
  fork).

### 18:37-19:26: hunting the reload loop

The kernel log showed the stock driver loading about every 4 seconds, roughly 150 times per 10 minutes. What was tried:

- `udevadm monitor --kernel --udev --property`: a steady stream of `remove`/`add` events for
  `/bus/pci/drivers/nvidia`.
- `ps --forest`, `/proc/<pid>/stack` of stuck `modprobe` processes, `journalctl -u systemd-udevd`.
- `auditctl` (not installed), then **bpftrace** on `sys_enter_delete_module` and on `execve` of `modprobe`. The
  unloading `modprobe -r` was started by a `(udev-worker)`. Its `/proc/<pid>/environ` named the `remove` event of the
  nvidia driver.
- `cat /usr/lib/udev/rules.d/71-nvidia.rules`: the `ACTION=="remove" ... RUN+="/sbin/modprobe -r ..."` lines.
- Several more `p2p-load.sh --yes` runs with `udevadm control --stop-exec-queue` around them. All were undone as soon as
  the queue resumed.
- 19:19: `systemctl mask nvidia-persistenced`, because udev kept starting it again.

### 19:26-19:40: the fix and a passing test

- `udevadm control --stop-exec-queue` and `pkill` of the hanging `modprobe` processes. The loop stopped at 19:26:14.
- `cp /usr/lib/udev/rules.d/71-nvidia.rules /etc/udev/rules.d/` and commented out the `ACTION=="remove".*modprobe -r`
  lines, then `udevadm control --reload-rules`.
- 19:29:21 `sudo env P2P_ENABLE=1 contrib/p2p-load.sh --yes`: patched build loaded at 19:29:30 and **stayed**.
- 19:30 `sudo contrib/p2p-check.sh --integrity`: **ALL PASS** (264 cases, 1403.6 GiB copied, A->B 3.27 GB/s, B->A
  2.96 GB/s, both 5.53 GB/s). `nvidia-smi topo -p2p r`: `OK`.

### 19:40-22:09: checks, cleanup, shutdown

- `./p2p` (the `cudaDeviceCanAccessPeer` program) ran again. The [kernel log](../glossary.md#kernel-log) for the rest
  of the boot has no [Xid](../glossary.md#xid), [AER](../glossary.md#aer), DMAR, `RmInitAdapter` or `DynBar1P2P:`
  lines.
- `rm /etc/udev/rules.d/71-nvidia.rules` and `udevadm control --reload-rules`. The override was removed again. That is
  harmless while the patched modules are loaded, but it is needed for the next live swap.
- `lspci` link check, plus [`tools/pcie_bandwidth.cu`](../../tools/pcie_bandwidth.cu) and
  [`tools/p2p_bandwidth.cu`](../../tools/p2p_bandwidth.cu).
- `shutdown`.

## State the next morning (2026-11-23)

After the reboot the rig runs the **stock** modules again (`nvidia` srcversion `040E903C...` = the DKMS
`.ko.zst`), and `nvidia-smi topo -p2p r` shows `GNS`. `p2p-install.sh` (the
[boot install](../glossary.md#trial-load-boot-install)) was never run. These are left over from the session:

| What | State |
|---|---|
| `/etc/modprobe.d/zz-geforce-bar1-resize.conf` (`RMForceStaticBar1=0` per card) | present; the stock driver boots fine with it |
| `nvidia-persistenced` | masked |
| `/etc/udev/rules.d/71-nvidia.rules` override | removed |
| `amd_iommu=on iommu=pt` | in GRUB |
| `contrib/common.sh` patch, CXL patch, `config.sh` edits | in the build tree, uncommitted |
| `/var/lib/geforce-dynbar1-p2p/integrity-pass` | one PASS for the pair with this build |

## Re-run from the fork (2026-11-23)

The whole of [procedure.md](../procedure.md) was then followed on the same rig, from a new folder, with a clone of the
fork at `e5ad35d` (no hand patching):

| Step | Result |
|---|---|
| 1-7 | checks as documented; the 615 packages put on hold (they were not before) |
| 8-10 | clone and `make modules` OK in 47 s, first try. `nvidia`/`nvidia-uvm` srcversions identical to the hand-patched build of the day before |
| 11 | the generated `zz-geforce-bar1-resize.conf` is byte-identical to the hand-written one |
| 12-13 | with the udev override in place the live swap held on the first try: 2 driver loads this boot, 0 udev `modprobe -r` |
| 14 | integrity test ALL PASS (264 cases, 1403.6 GiB, 10.4 min) |
| 15 | test programs OK; `p2pBandwidthLatencyTest` needed v13.3 and `-arch=native` (see troubleshooting) |
| 16 | boot install, reboot: patched build loaded at boot (1 driver load), `p2p-check.sh` ALL PASS. Then udev override removed and persistenced unmasked, rebooted again: still patched, P2P `OK`, `p2p-check.sh` and the integrity test ALL PASS |

Final state of the rig: boot install for `7.0.0-44-generic` in `/lib/modules/7.0.0-44-generic/updates/p2p`, Ubuntu's
default udev rules, `nvidia-persistenced` running, 615 packages on hold.

## Blind run on a fresh Ubuntu 26.04.1 install (2026-11-23)

The rig was then wiped and installed from the Ubuntu 26.04.1 image (third-party drivers ticked, so it started with the
595 driver). A new session, with no knowledge beyond this repository, followed procedure.md steps 1-16 in order and
logged every deviation without editing the docs.

| Step | Result |
|---|---|
| 1-5 | as documented; step 3 replaced the installer's 595 driver. The kernel logged `AMD-Vi: Unknown option - 'on'`: `amd_iommu=on` is not a valid AMD option (harmless; dropped from step 4 since) |
| 6 | **failed**: `git: command not found` (a fresh install has no git; the doc installed it only in step 7). Fixed: step 6 now installs it |
| 7-10 | as documented (build 48 s; more harmless warnings than were listed) |
| 11c | **differed**: `--pairs` judges the running stock driver, so it reported `static BAR1 ... no RMForceStaticBar1=0`. Expected on a first run; documented since |
| 12-15 | as documented; the integrity test passed (264 cases, 1403.6 GiB, 3.27 / 2.96 / 5.53 GB/s, 10.4 min). The doc's `modprobe -r` counter gave false positives; replaced by the driver-load count |
| 16 | **failed**: `ABORT: the initramfs carries an nvidia module`. Fresh 26.04 builds the initramfs with dracut, which carried the stock modules (they loaded at 6.09 s, before the root switch at 6.92 s). Fixed by step 16a (dracut `omit_drivers`); then 16 ran as documented |
| 16, two reboots | patched driver loaded at boot (after the root switch), 1 driver load, `p2p-check.sh` ALL PASS, integrity test ALL PASS again with udev and `nvidia-persistenced` back to defaults |

Not run in the blind run: the NVIDIA benchmarks of benchmarks.md, and steps 17-18.

## RTX 3080 pair (2026-11-23)

The two RTX 3090s were then swapped for an RTX 3080 12 GB (`10de:220a`, in the chipset slot) and an RTX 3080 10 GB
(`10de:2206`, in the CPU slot), both Zotac cards, in the same two slots. Nothing was rebuilt or reconfigured.

- Resizable BAR was active on both (16 GiB BAR1, more than the 12 / 10 GB of VRAM), the patched driver loaded at boot
  (one driver load), and `nvidia-smi topo -p2p r` showed `OK` straight away.
- `p2p-check.sh`: ALL PASS, verdict `on by default, untested (GA102 + GA102 ...)`.
- Integrity test: ALL PASS, 264 cases, 1403.6 GiB, 3.27 / 2.91 / 5.46 GB/s, 10.4 min.
- benchmarks.md followed as written on the fresh install (submodules, builds, runs): every tool built first time. The
  numbers match the 3090 pair within a few percent; see [benchmarks.md](../benchmarks.md).
- A second full round (all benchmarks plus the integrity test) matched the first: bandwidth within 2 %, latency within
  3.5 %, NCCL 8-byte timings within 0.9 µs. The integrity test passed again with identical bandwidth.

## Turing pair: RTX 2060 + GTX 1650 SUPER (2026-11-23)

The two RTX 3080s were then swapped for Turing cards, in the same two slots: an EVGA RTX 2060 (`10de:1e89`, TU104,
6 GB) in the chipset slot and an MSI GTX 1650 SUPER (`10de:2187`, TU116, 4 GB) in the CPU slot. The result is
[turing.md](../turing.md); this is how it got there. Times are CET.

| Time | What happened |
|---|---|
| 16:11 | First boot had a **GTX 1070 Ti** (Pascal, GP104) in the chipset slot by mistake. The open driver rejects it: `not supported by open nvidia.ko because it does not include the required GPU System Processor (GSP)`. Swapped for the RTX 2060 |
| 16:17 | Both Turing cards run on the patched driver, BAR1 256 MB each. `p2p-check.sh --pairs`: `not supported (BAR1 ... is 256 MiB, smaller than its ... MiB of VRAM)`. `geforce-bar1-resize check` (at commit `5346660`, reviewed first, no malicious code found): all six checks `ok`, plan 8 GB for the 2060 and 4 GB for the 1650 SUPER |
| 16:20 | Installed with the layout module in dry-run mode, rebooted. Both resizes failed: `resize failed (No space left on device)`. The firmware had given each slot a 289 MB window. The layout module planned a new layout, then refused it: the chipset's USB and SATA controllers and the GPUs' own USB-C functions already had drivers, and the 1650 SUPER is the console card. Everything was rolled back; the network card (behind the same chipset) stayed up |
| 16:26 | Armed `0x610` by hand, warm reboot: the firmware still gave 256 MB |
| 16:29 | Removed the whole chipset root port and rescanned, with BAR1's size set by hand: **hard freeze**. A software reboot timer armed beforehand never fired. Power-cycled by hand at 16:41 |
| 16:43 | Armed the chipset's hardware watchdog (`sp5100_tco`, systemd `RuntimeWatchdogSec=60s`) and set the kernel to panic and reboot on lockups, all runtime only |
| 16:44 | Looked at what sits in the 2060's window: besides BAR1, the 64-bit ranges of the card's own USB-C (`.2`) and UCSI (`.3`) functions. Unbound the GPU, removed those two functions, armed `0x610`, resized through `resource1_resize`: **8 GB**. The kernel grew all three bridge windows above it by itself (8224 MiB each), behind the chipset. Same for the 1650 SUPER: **4 GB**. Both cards rebound fine |
| 16:45 | `--pairs`: `untested (TU104 + TU116)`. Trial load with `P2P_ENABLE=1`: `topo -p2p` `OK` both ways |
| 16:46 | Integrity test: `RESULT NO_P2P`, CUDA's `cudaDeviceCanAccessPeer` 0 both ways |
| 16:47-16:54 | Traced the driver calls of libcuda with a small preload tracer. The kernel's P2P capability answer was `0x2043` (supported) for both directions, so the refusal is inside libcuda. The deciding difference was the chip implementation from `MC_GET_ARCH_INFO`: `0x4` (TU104) vs `0x8` (TU116), same architecture `0x160`. Rewriting it in one process made `cudaDeviceCanAccessPeer` return 1 |
| 16:55 | Integrity test with that shim: **ALL PASS**, 240 cases (the 4 GB sizes skipped), 636.0 GiB byte-exact, 3.28 / 2.95 / 5.52 GB/s, 4.9 min. No Xid, AER or DMAR lines |
| 16:56 | Made it permanent: `tools/turing/gpu-usbc-off` as `ExecStartPre=` of the resize service, layout mode `off`, `p2p-enable.sh --skip-integrity` for both cards, boot install. Reboot: `gpu-usbc-off` removed the four functions, both cards `armed and resized`, one driver load, `p2p-check.sh` ALL PASS with `opted in (on, TU104 + TU116 ...)` |
| 17:00 | Benchmarks rebuilt for `sm_75` and run twice, with the integrity test once more in between: ALL PASS again (3.28 / 2.93 / 5.49 GB/s). Both rounds matched within 2.1 % on bandwidth; every NCCL run used `P2P/direct` by default and reported 0 wrong. Numbers: [benchmarks.md](../benchmarks.md#turing-pair-rtx-2060--gtx-1650-super) |

## Pascal software check on driver 580 (2026-11-23)

The Turing setup was taken down to try Pascal, which needs NVIDIA's closed driver 580 instead of the patched 615.
Results and how to repeat them: [pascal-and-volta.md](../pascal-and-volta.md).

| Step | What happened |
|---|---|
| Turing undo | `p2p-enable.sh --undo`, the USB-C pre-step and `geforce-bar1-resize` (with its DKMS layout module) removed. `p2p-fallback.sh` then refused with `ABORT: restore the RMForceStaticBar1=0 option first`: `uninstall.sh` had removed that option. Put back for a moment, the fallback moved the boot install to a backup. [turing.md](../turing.md#undo) now says to run the fallback first |
| Driver swap | the 21 packages of 615.71.09 removed, `nvidia-driver-580` 580.178.04 installed and held, DKMS built the closed module for both kernels: 153 s in all. Rebooted with the Turing cards still in: one driver load, no errors, windows back to 256 MB, `topo -p2p` `NS` |
| Cards | the GTX 1650 SUPER swapped for the GTX 1070 Ti (GP104), which now worked: RTX 2060 in the chipset slot, GTX 1070 Ti in the CPU slot. `topo -p2p` `NS`; the driver's capability answer for the pair `0x0800`, for the 1070 Ti with itself `0x67` |
| CUDA 12.4 | Ubuntu's `nvidia-cuda-toolkit` next to CUDA 13.5: 73 packages, 48 s. `tools/` and `p2pBandwidthLatencyTest` built for `sm_61` and `sm_75`; no peer access, copies through [system RAM](../glossary.md#system-ram) 2.3-2.5 GB/s, 22 µs |
| PyTorch | 2.14.1, CUDA 12.6 build, in a venv (6.3 GB). Failed twice first: `python3-venv` missing, then `No space left on device` from the 3.6 GB RAM-backed `/tmp`; `TMPDIR` on disk fixed it. Correct results on both cards against the CPU |

The rig was left on driver 580, CUDA 12.4 next to 13.5, with the RTX 2060 and GTX 1070 Ti installed.

## Two P106-090s on driver 580 (2026-11-23)

Two P106-090 mining cards (GP106, Pascal, 6 GB, passive heatsinks) were taken from a 9-card mining box and put in the
rig's two usual slots, still on the stock driver 580.178.04 with `iommu=pt`. Results:
[pascal-and-volta.md](../../reports/ryzen9-3900x_msi-mpg-b550-gaming-plus_p106-090_p106-090-chipset.md).

| Step | What happened |
|---|---|
| First boot | stopped at POST with the VGA debug LED: P106s have no video outputs and the 3900X no integrated graphics |
| Display card | the GTX 1070 Ti on a mining riser in a PCIe x1 slot: POST passed. When the driver loaded it [fell off the bus](../glossary.md#falls-off-the-bus) (`Xid 79`, `RmInitAdapter failed`), and every CUDA program then failed with `cudaGetDeviceCount: invalid device ordinal`; `tools/p2p_access` looped over a garbage count until killed (fixed since). Removing the card from the PCI bus (`/sys/bus/pci/devices/.../remove`) let CUDA start on the two P106s |
| Verdict | `nvidia-smi topo -p2p r`: `OK` both ways, no override (`RegistryDwords` empty). Both cards at PCIe 1.0 x4, their maximum. Peer copies 0.84 / 0.83 GB/s, at the link limit |
| Heat | the cards have only passive cooling, so: power limit 60 W (minimum), a guard logging temperatures every 2 s and set to stop the tests at 75 °C. Peak 46 °C |
| Integrity | 64 MiB run: PASS (168 cases, 13.1 GiB, 26 s). Full run: PASS (264 cases, 1403.6 GiB, 33.7 min), 0 IOMMU faults, AER or Xid |
| Benchmark | `p2pBandwidthLatencyTest`: latency 22 -> 3.1 µs, both directions 1.09 -> 1.48 GB/s |
