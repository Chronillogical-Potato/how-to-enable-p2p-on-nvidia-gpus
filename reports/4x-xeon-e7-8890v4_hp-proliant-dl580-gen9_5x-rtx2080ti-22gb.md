<a id="outside-report-five-rtx-2080-ti-22-gb-on-a-four-socket-server"></a>
# Five RTX 2080 Ti 22 GB in a four-socket HP ProLiant DL580 (works with limits)

**In short:** between cards on different CPU sockets, every copy that was checked arrived right, but P2P was far
slower than the detour through system RAM: 0.23 GB/s for peer writes, about 25 times slower by the reporter's
estimate. Every pair of PCIe
cards in this machine is on two sockets, so P2P only made things slower there. On such a machine, put the cards that
exchange data on one socket. The driver this guide pins now refuses pairs on two sockets, as NVIDIA's own does.

| | |
|---|---|
| Result | works with limits |
| CPU | 4x Intel Xeon E7-8890 v4 (four sockets) |
| Board | HP ProLiant DL580 Gen9 (server) |
| Cards | 5x RTX 2080 Ti modified to 22 GB (four `10de:1e07`, one `10de:1e04`, all TU102), windows grown to 32 GiB with geforce-bar1-resize |
| Switches, splitters, cables | no switch; two of the cards joined by an NVLink bridge |
| Machine | HP ProLiant DL580 Gen9, 4x Xeon E7-8890 v4 (Broadwell-EX). Each card on its own CPU root port (`8086:6f08`, `8086:6f04`), PCIe 3.0 x16: three cards on three sockets, two on the fourth, those two joined by an NVLink bridge. `nvidia-smi topo -m`: `SYS` between every pair except the bridged one, `NV2` (two links); the reporter's table is in [troubleshooting](../docs/troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory) |
| Software | AlmaLinux 10, kernel 6.12, this guide's patched driver 615.71.09 built through the fork's DKMS package, before `acd74cf` |
| Who, when | [gordan-bobic](https://github.com/gordan-bobic), [issue 3](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/3); not reproduced here |

**Result:** works, but between sockets slower than through system RAM.

- **P2P offered** on all ten pairs with that build (`nvidia-smi topo -p2p r` and `w`: `OK`); the data below.
- **NVLink pair:** 60.8 GiB copied byte-exact in 192 cases, about 38 GB/s on 256 MiB copies. NVLink is not PCIe P2P:
  NVIDIA's stock driver offers it too.
- **Two cards on two sockets:** 246 of 252 cases, every one byte-exact both ways, up to 4 GiB, then the test's time
  limit ([troubleshooting](../docs/troubleshooting.md#p2p-checksh---integrity-times-out-on-a-slow-pair-every-case-clean)). No
  `Xid`, AER or DMAR events.
- **Speed between sockets:** 0.23 GB/s for peer writes, 1.3 GB/s for peer reads. Copies from system RAM to a
  card peak at a little over 12 GB/s on that machine, so even a copy staged through system RAM (two such trips) is
  about 25 times faster than the peer writes, by the reporter's estimate. ACS and the IOMMU made no real difference
  (at most 0.4 GB/s with both off). Every pair of PCIe cards in this machine is on two sockets, so P2P only made
  things slower there.

That is the path between the sockets, which NVIDIA's own driver refuses on these CPUs, and the patched driver did not.
The pinned commit refuses it too
([troubleshooting](../docs/troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)).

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
  [`TNS`](../docs/glossary.md#ok-gns-cns-tns-ns) (topology not supported) for the nine pairs between sockets and `OK` for
  the NVLink pair. That is the expected table, but NVIDIA's own driver shows the same one, and which of the two was
  loaded is not reported yet, so the fix still waits for its first run on two sockets.
- Two cards on one socket of a four-socket Xeon E7 have not been measured: here the only two are the NVLink pair,
  which CUDA connects over NVLink.
