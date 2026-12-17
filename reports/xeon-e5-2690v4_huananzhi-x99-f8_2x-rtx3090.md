<a id="outside-reports-rtx-30-pairs-on-two-huananzhi-x99-boards"></a>
<a id="outside-report-two-rtx-3090s-on-a-huananzhi-x99-f8"></a>
# Two RTX 3090s on a Huananzhi X99-F8, no Resizable BAR setting in the BIOS (works)

**In short:** both cards came up with a 256 MB [memory window](../docs/glossary.md#bar1-the-memory-window) (BAR1), too
small for P2P, and this board's BIOS has no [Resizable BAR](../docs/glossary.md#resizable-bar-above-4g-decoding) setting
at all. [geforce-bar1-resize](../docs/glossary.md#geforce-bar1-resize) grew both windows, and P2P then passed the
[integrity test](../docs/glossary.md#integrity-test), which compares every byte that crosses, at 10.27 GB/s each way. If
your BIOS has no such setting either, this is the report to read.

| | |
|---|---|
| Result | works |
| CPU | Intel Xeon E5-2690 v4, one socket |
| Board | Huananzhi X99-F8 (Intel X99) |
| GPU 0 | RTX 3090 24 GB, Colorful iGame Advanced OC (`10de:2204`, subsystem `10de:a042`, vBIOS 94.02.59.00.6F), on its own CPU [root port](../docs/glossary.md#root-port-host-bridge-socket), PCIe 3.0 x16 |
| GPU 1 | RTX 3090 24 GB, Galax Hall of Fame (`10de:2204`, subsystem `7377:140a`, vBIOS 94.02.26.40.72), on its own CPU root port, PCIe 3.0 x16 |
| Switches, splitters, cables | none |
| Machine | Huananzhi X99-F8 (AMI Aptio firmware from 2020), Xeon E5-2690 v4, Ubuntu 26.04, kernel 7.0.0-42; **legacy boot** (CSM), Secure Boot off; **no Re-Size BAR option in the BIOS** |
| Software | the [patched driver](../docs/glossary.md#stock-driver-patched-driver) 615.71.09, geforce-bar1-resize, kernel options `iommu=pt pci=realloc` |
| Who, when | [bluebirdlboro](https://github.com/bluebirdlboro), [geforce-dynbar1-p2p#5](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/5), 2026-11-14: a compatibility report sent to the original repository of the patched driver, not reproduced here |

**Result:** P2P works, and the data was checked. `p2p-check.sh --integrity`: **ALL PASS**, 264 cases, 2112
transfers, 1403.6 GiB byte-exact (`nvidia-smi topo -m`: [`PHB`](../docs/glossary.md#phb-sys-node-pix-nv2), the path
through the CPU). Peer copies (256 MiB x 20, contents checked): 10.27 GB/s each way, 19.64 GB/s both ways at once,
the same as the original repository's own X99 machine (10.27 / 19.33 GB/s,
[boards.md](../docs/boards.md#what-is-known-board-by-board)).

The memory windows (BAR1): 256 MiB on both cards as found, 32768 MiB on both after geforce-bar1-resize, by two
different routes on the same model in the same machine:

- The Colorful card already listed 32 GiB in its Resizable BAR capability: the tool only resized it (`resize-only` in
  the check's `PLAN` line), `0x610` untouched.
- The Galax card listed nothing larger: the tool armed `0x610` (`VAL=9`) first, then resized.

The tool picks the route per card. A resize-only card still needs
[dynamic BAR1](../docs/glossary.md#static-and-dynamic-bar1) written by the tool (`RMForceStaticBar1=0`), or it keeps
static BAR1 and the driver refuses the pair: that is why
[step 4b](../docs/procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory) sets `DRIVER_OPTION=on` for every card.

**On the way:**

- The build stopped at `nv-linux.h:1280: field 'cxlds' has incomplete type`, because of a `kernel-open/conftest/`
  generated on another kernel ([troubleshooting](../docs/troubleshooting.md#make-modules-fails-in-the-cxl-code)).
- Ubuntu's `71-nvidia.rules` kept `udevadm settle` waiting (20 s), so `p2p-load.sh` went back to the stock driver after
  the patched one had loaded, and the same rules file started `nvidia-persistenced`, which held the driver. Both are
  handled in [step 12](../docs/procedure.md#12-prepare-the-live-swap-stop-everything-that-reloads-the-stock-driver)
  (with the override, `udevadm settle` took 0.02 s).

**Not tested:** the versions of the tools that this guide uses. The reporter ran the original repositories' tools
(noon-at-cgn's geforce-dynbar1-p2p and geforce-bar1-resize) in November 2026; this guide pins forks of both, with
fixes made since ([procedure step 4b](../docs/procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
[step 9](../docs/procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).
