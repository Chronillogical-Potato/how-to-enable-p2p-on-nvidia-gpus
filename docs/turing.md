# Turing cards (RTX 20 / GTX 16): experimental

P2P on Turing GeForce cards works, but it takes more than the RTX 30 route in [procedure.md](procedure.md): the cards
need a bigger memory window first, P2P has to be switched on per card, and a pair of two *different* chips needs a
workaround for CUDA itself. Everything here was done on the test rig on 2026-11-23 with:

| | Card | Chip | Memory | Slot |
|---|---|---|---|---|
| GPU0 `04:00.0` | EVGA GeForce RTX 2060 | TU104 (`10de:1e89`) | 6 GB | B550 chipset slot, PCIe 3.0 x4 |
| GPU1 `2b:00.0` | MSI GeForce GTX 1650 SUPER | TU116 (`10de:2187`) | 4 GB | CPU slot, PCIe 3.0 x16 |

Result: P2P on at every boot, the integrity test passed twice (240 cases, 636 GiB of byte-exact copies each time),
and the benchmarks match the RTX 3090 and 3080 pairs in the same slots ([results](results/setups.md#turing-pair-rtx-2060--gtx-1650-super)). As far as we could find, this is the first
integrity-verified P2P between two different Turing chips. Same-chip Turing P2P (RTX 2080 Ti with CMP 50HX cards, all
TU102) was reported earlier with other patches: [cmp50hx-unlock](https://github.com/xrip/cmp50hx-unlock/blob/master/docs/P2P.md).
With this guide, four identical TU102 cards (RTX 2080 Ti) on an Intel X79 board passed the integrity test on all six
pairs, in an outside report ([below](results/outside-reports.md#outside-report-four-rtx-2080-ti-on-an-x79-board)). Five RTX 2080 Ti 22 GB in a
four-socket server copied byte-exact too, but between sockets slower than through host memory
([below](results/outside-reports.md#outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server)). An RTX 2070 (TU106) reached an RTX 3060, a
card of the next generation, through [mixed-generations.md](results/outside-reports.md#outside-report-rtx-2070--rtx-3060-on-an-x570)
in a third outside report.

**Experimental.** Every piece below was verified on one pair, one board and one driver version. Run the integrity
test on your own pair before trusting it, and keep a way to reach the machine if it hangs.

**Not for GTX 10 (Pascal) or older.** NVIDIA's open kernel modules need the GSP processor that came with Turing. On
the test rig the driver rejected a GTX 1070 Ti with `not supported by open nvidia.ko because it does not include the
required GPU System Processor (GSP)`. Driver 615 and CUDA 13 no longer support Pascal at all. What does work on
Pascal and Volta with NVIDIA's stock driver: [pascal-and-volta.md](pascal-and-volta.md).

## How it differs from RTX 30 cards

| | RTX 3080 / 3090 (GA102) | Turing |
|---|---|---|
| Memory window (BAR1) | Resizable BAR from the firmware: 16 or 32 GB | **256 MB**; the cards never got NVIDIA's Resizable BAR. Grown at every boot by [geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize) plus a pre-step from this repository (T1-T3) |
| P2P in the patched driver | on by default | **opt-in** per card: trial load, integrity test, then `p2p-enable.sh` (T4-T6) |
| Integrity test | full run, 264 cases | cards with 6 GB or less skip the 4 GB sizes, so `p2p-enable.sh` needs `--skip-integrity` |
| CUDA | peer access as soon as the driver offers it | for **two different chips** (here TU104 + TU116) CUDA refuses; a small preload shim gets around it (T5). Two identical chips do not need it |

## Before you start

Every step is in [procedure.md](procedure.md): the boxes marked *Turing* add what these cards need, in steps 4b (the
USB-C pre-step), 14 (a shim for two different chips), 15 (using it) and 16 (P2P on at every boot). This page explains
why, and shows what the test rig's Turing cards printed at each step (T1, T3, T4).

Check that your cards are Turing and stuck at 256 MB:

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do lspci -nns $d; sudo lspci -vv -s $d | grep -E 'Region 1:|BAR 1:'; done
```

Expected: `TU1xx` in the names, `[size=256M]` and `BAR 1: current size: 256MB, supported: 64MB 128MB 256MB`.

## T1. Install geforce-bar1-resize (pinned)

This is [procedure.md step 4b](procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory), the same for every card
whose BAR1 is smaller than its memory: the pinned clone of
[geforce-bar1-resize](https://github.com/Cinderella-Man/geforce-bar1-resize), the read-only check, the install with
`DRIVER_OPTION=on`, and step 16a before the reboot. On the test rig the check ran with each card's memory size:

```bash
sudo scripts/geforce-bar1-resize check --vram 6G 0000:04:00.0
```

```bash
sudo scripts/geforce-bar1-resize check --vram 4G 0000:2b:00.0
```

Each card must show six lines starting with `ok` (S1 to S6) and a `PLAN` line `arm 0x610 VAL=7, resize to 8192 MiB`
(6 GB card) or `arm 0x610 VAL=6, resize to 4096 MiB` (4 GB card). An 8 GB card gets `VAL=7` too, a window as large as
its memory, which was enough for P2P on an RTX 2070 in an outside report. A card behind a chipset or other PCIe switch also
prints `behind a PCIe switch: yes` and a note that the plain resize usually fails there: T2 is what makes it work, so
add it before step 4b's reboot.

## T3. Reboot and check the windows

The reboot of step 4b, here with the USB-C pre-step:

```bash
sudo reboot
```

```bash
journalctl -b -u geforce-bar1-resize --no-pager -o cat | grep -E 'gpu-usbc-off|armed and resized'
```

Expected (test rig):

```
gpu-usbc-off: removing 0000:04:00.2 (class 0x0c0330) next to GPU 0000:04:00.0
gpu-usbc-off: removing 0000:04:00.3 (class 0x0c8000) next to GPU 0000:04:00.0
gpu-usbc-off: removing 0000:2b:00.2 (class 0x0c0330) next to GPU 0000:2b:00.0
gpu-usbc-off: removing 0000:2b:00.3 (class 0x0c8000) next to GPU 0000:2b:00.0
... 0000:04:00.0 armed and resized to 8192 MiB
... 0000:2b:00.0 armed and resized to 4096 MiB
```

```bash
for d in $(lspci -D -d 10de::0300 | awk '{print $1}'); do echo "$d $(sudo lspci -vv -s $d | grep -oE 'Region 1:.*')"; done
```

Each `Region 1` must be at least the card's memory (`[size=8G]`, `[size=4G]`). Then check that the driver started on
every card with the new windows:

```bash
sudo dmesg | grep -E 'RmInitAdapter failed|kbusVerifyBar2' || echo clean
```

It must print `clean`. If it prints `kbusVerifyBar2_GM107: ... returned garbage` and `RmInitAdapter failed`, the
windows moved to addresses the CPU does not pass on to the cards, as on an Intel X79 board in an outside report:
[troubleshooting](troubleshooting.md#after-the-bar1-resize-every-card-fails-kbusverifybar2_gm107--returned-garbage).
Reboot after fixing it; do not unload the driver.

Then the pair check:

```bash
cd ~/geforce-dynbar1-p2p && contrib/p2p-check.sh --pairs
```

Expected: `untested (TU104 + TU116): run p2p-check.sh --integrity on a trial load ...`. Before T1-T3 it said
`not supported (BAR1 of ... is 256 MiB, smaller than its ... MiB of VRAM ...)`.

## T4. Trial load with P2P on

Do [procedure.md step 12](procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver) (udev
override, mask `nvidia-persistenced`, stop the desktop), then load the patched build with P2P switched on for both
cards:

```bash
cd ~/geforce-dynbar1-p2p
sudo env P2P_ENABLE=1 contrib/p2p-load.sh --yes
```

The end of its output must show `OK` in both `topo -p2p` tables, and the windows keep their size through the driver
reload.

## Undo

```bash
cd ~/geforce-dynbar1-p2p && sudo contrib/p2p-enable.sh --yes --undo 0000:04:00.0 0000:2b:00.0
sudo rm -r /etc/systemd/system/geforce-bar1-resize.service.d /usr/local/sbin/gpu-usbc-off
cd ~/geforce-bar1-resize && sudo ./uninstall.sh
sudo reboot
```

`uninstall.sh` removes every `RMForceStaticBar1=0` from the modprobe option file. If you swap back to RTX 30 cards,
write that file again ([procedure.md step 11b](procedure.md#11b-driver-dynamic-bar1-for-each-card-rmforcestaticbar10)).

Leaving the patched driver as well? Run [procedure.md step 18](procedure.md#18-back-to-stock) (`p2p-fallback.sh`)
**before** `uninstall.sh`: the fallback refuses to run once that option is gone (`ABORT: restore the
RMForceStaticBar1=0 option first`). On the test rig it had to be put back for a moment to finish the switch to driver
580.

## Steps moved to the procedure

Sections that were on this page, for older links:

| Step | Now in |
|---|---|
| <a id="t2-add-the-usb-c-pre-step"></a>T2. Add the USB-C pre-step | [procedure.md](procedure.md#t2-add-the-usb-c-pre-step) |
| <a id="t5-cuda-and-the-integrity-test"></a>T5. CUDA, and the integrity test | [procedure.md](procedure.md#t5-cuda-and-the-integrity-test) |
| <a id="t6-switch-p2p-on-for-every-boot"></a>T6. Switch P2P on for every boot | [procedure.md](procedure.md#t6-switch-p2p-on-for-every-boot) |
| <a id="using-it"></a>Using it | [procedure.md](procedure.md#using-it) |

## Moved from this page

Sections that were on this page, for older links:

| Section | Now in |
|---|---|
| <a id="results"></a>Results | [results/setups.md](results/setups.md#turing-pair-rtx-2060--gtx-1650-super) |
| <a id="what-did-not-work-and-why"></a>What did not work, and why | [results/setups.md](results/setups.md#what-did-not-work-and-why) |
| <a id="outside-report-four-rtx-2080-ti-on-an-x79-board"></a>Outside report: four RTX 2080 Ti on an X79 board | [results/outside-reports.md](results/outside-reports.md#outside-report-four-rtx-2080-ti-on-an-x79-board) |
| <a id="outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server"></a>Outside report: five RTX 2080 Ti 22 GB on a four-socket server | [results/outside-reports.md](results/outside-reports.md#outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server) |
