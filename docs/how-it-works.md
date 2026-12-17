<a id="how-the-patched-driver-works"></a>
# How the patched driver works, for the curious

- **What you get:** what the patched driver does differently from NVIDIA's own, and every change my fork adds on
  top of it, commit by commit, each with its reason.
- **Who it is for:** the curious, and anyone who wants to know what the code does before loading it. **Nobody needs
  this page to use the guide:** [procedure.md](procedure.md) has every step.
- **How to use it:** read "In plain words" for the idea. Search the table for a commit you met on another page, such
  as `b70b69c`. Whether the code is safe to load is a different question, answered in
  [security-review.md](security-review.md).

## In plain words

NVIDIA's [stock driver](glossary.md#stock-driver-patched-driver) offers GeForce cards no
[P2P](glossary.md#p2p-peer-to-peer-peer-access), the direct route between two cards: `nvidia-smi topo -p2p r` says
[`GNS`](glossary.md#ok-gns-cns-tns-ns) (GPU not supported), and `cudaDeviceCanAccessPeer` returns 0. The guide swaps
NVIDIA's [open kernel modules](glossary.md#closed-driver-open-kernel-modules) for a patched build of the same
version, 620.73.04. The rest of the driver (`libcuda`, `nvidia-smi`) stays Ubuntu's own package.

The patched build is [Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p), my
fork of [noon-at-cgn/geforce-dynbar1-p2p](https://github.com/noon-at-cgn/geforce-dynbar1-p2p). With it, one card
reaches the other's video memory through that card's [memory window](glossary.md#bar1-the-memory-window) (BAR1).
The driver maps pieces of the window as programs ask for them
([dynamic BAR1](glossary.md#static-and-dynamic-bar1)). On the GA102 cards (RTX 3080, RTX 3080 Ti, RTX 3090,
RTX 3090 Ti) it switches P2P on and skips NVIDIA's chipset and topology checks, except two that the fork has put
back (`acd74cf` and `e067c4a` in the table). That is why the [integrity test](glossary.md#integrity-test), which
compares every byte that crosses, is not optional
([security review, risk 1](security-review.md#risky-but-legitimate-know-these)).

## What the fork changes compared to upstream

Upstream is noon-at-cgn's repository. The fork's `main` is upstream `ab0ee7d` (upstream `main` as of 2026-11-23) plus
the commits below: eighteen on NVIDIA's 615.71.09, then the port to 620.73.04 and two more (the last three rows):

| Commit | Why |
|---|---|
| [`9504c3e`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/9504c3e0237a2a46c24cb43664b1654b5222a3b3) CXL guard | Linux 7.0 has `<cxl/cxl.h>` but not the CXL API the 615.71.09 sources expect, so `make modules` fails. Cherry-picked from [Ubsefor's commit `0e23c574`](https://github.com/Ubsefor/open-gpu-kernel-modules/commit/0e23c574b430c27d7b5ae394bc6ca488aff346cd), with the original authorship kept. |
| [`e5ad35d`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/e5ad35de7fe517ffa85ff6d057777be7cb9ff465) `.ko.zst` | Ubuntu's stock DKMS modules are `nvidia.ko.zst`. The helper scripts only matched `nvidia.ko`, so `p2p-fallback.sh` reported every stock module as `MISSING` and refused. It only affects the scripts. |
| [`21f0c27`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/21f0c27555dfb12bbbdd21430084440541369e23) no false `ALL PASS` | `p2p-check.sh --integrity` ended in `ALL PASS` even when it had tested no pair at all (every pair skipped as unsupported, or without peer access). Now it counts the pairs and a run that tests none is a `FAIL`. Only the script and its tests change. |
| [`25c929e`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/25c929e8cfebe69f98fd07267aa28cab52b9a6b8) `RMPeerIoMemBar1` | An opt-in driver key, off unless you set it: with `RMPeerIoMemBar1=1` a GPU may register another GPU's memory window as I/O memory, the second route in [mixed-generations.md](mixed-generations.md). Without the key the driver refuses as before. |
| [`4c5a97a`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/4c5a97ae993e0ec636b3c7ac2bf1c2686c7bb62b) leftover `.sig` | After a switch from Ubuntu's prebuilt 595 modules, their leftover `nvidia.ko.sig` could be taken for the stock module, and `p2p-load.sh` stopped ([troubleshooting](troubleshooting.md#p2p-loadsh-nvidiakosig-not-found-then-neither-the-stock-driver-nor-the-build)). The scripts now take only module files. Only the scripts and their tests change. |
| [`b70b69c`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/b70b69c85093fd68d927add3d54bdadc8167c54f) peer budget per card | With three or more cards and peer access between all of them, each card could map only one card's BAR1 of all the others' memory together ([troubleshooting](troubleshooting.md#three-or-more-cards-cudamalloc-runs-out-of-memory-with-peer-access-between-all-of-them)). Now it counts per other card, and a refused allocation leaves a line in the [kernel log](glossary.md#kernel-log). With two cards nothing changes (each card has one other). Tested on three RTX 3090s ([results](../reports/ryzen9-5900x_gigabyte-x570-aorus-ultra_2x-rtx3090_rtx3090-chipset.md)). |
| [`acd74cf`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/acd74cf67bfe935c08c2b7855243d030a667f0dc) two CPU sockets | NVIDIA's driver refuses P2P between cards on two Intel CPU sockets of the Xeon E5/E7 generations up to v4 (`TNS`): it is slower there than copying through system RAM. The patched driver skipped that check along with the ones it has to skip for GeForce cards, and an outside report measured 0.23 GB/s between sockets ([troubleshooting](troubleshooting.md#two-cpu-sockets-p2p-works-but-slower-than-copying-through-host-memory)). Now it keeps it, and `p2p-check.sh --pairs` says why such a pair is not supported. Cards on one socket: no change. Compiles; not run on a GPU. |
| [`d8f11e2`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/d8f11e2b345d66c1a4c16468188ac142e9e0b017) slow pair | When the integrity test reaches its time limit for a pair but every case so far was byte-exact, `p2p-check.sh --integrity` now says `incomplete` with a larger limit to try, instead of "the GPUs may be wedged", and goes on to the next pair ([troubleshooting](troubleshooting.md#p2p-checksh---integrity-times-out-on-a-slow-pair-every-case-clean)). Only the script and its tests change. |
| [`9f80306`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/9f803069d60e2aae46baac0bfee2e75fd7e19260) no `ALL PASS` without a data check | `p2p-check.sh` without `--integrity` moves no data, but a clean run ended in `ALL PASS`, which reads as "P2P works" while `nvidia-smi topo -p2p r`'s `OK` only says the driver offers it ([`OK` is not proof](compatibility.md#ok-is-not-proof)). Such a run now ends in `SETUP OK, DATA NOT CHECKED`, its `topo` lines say `OK (P2P offered; no data check)`, and `ALL PASS` comes only from `--integrity`. Same exit status. Text only, with its stand-in tests |
| [`44562b5`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/44562b5f) links | The compatibility-report link, the clone and the geforce-bar1-resize links point at the Cinderella-Man forks, whose issues are open. Text only |
| [`e067c4a`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/e067c4a9) Intel client CPUs | An Intel desktop or laptop CPU (Core, and the Xeon E3/E/W-1x00 on the same dies) forwards peer writes between its [root ports](glossary.md#root-port-host-bridge-socket) but not peer reads, and the fork offered reads all the same: in an outside report (Z590, Core i7-11700K, 2x RTX 3090) copies were byte-exact while kernel reads of the other card came back wrong. Such pairs are now refused (`TNS`), as NVIDIA's stock rule effectively does; cards below one PCIe switch and NVIDIA's [`ForceP2P`](glossary.md#forcep2p) are not. A check added in `p2p_caps.c` (CPU family and model, root port vendor), the same rule in `contrib/chips.sh`, a stand-in test |
| [`4361112`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/43611128eda058e474cdc616b9c19d4f0fa5ba51) verified cards | The GA102 cards with passing integrity tests on this driver count as verified (RTX 3080 10/12/20 GB, 3080 Ti, 3080 Ti 20GB, 3090, 3090 Ti), and the original repository's ten compatibility reports are in its README with the platform limits they showed. Scripts' verdict texts and docs |
| [`2d2f6c6`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/2d2f6c61) depmod.d kernel field | depmod reads the kernel field of an `override` line as a regular expression, so the `+` of a Debian kernel version (`6.12.115+deb13.1-amd64`) made the [boot install](glossary.md#trial-load-boot-install)'s override never apply and the stock modules kept loading (an outside report). `p2p-install.sh` writes the field anchored, with such characters in brackets, and checks that it matches |
| [`1d38c89`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/1d38c89b) depmod.d conflicts | `p2p-install.sh` refuses, before changing anything, when another depmod.d file read after its own overrides one of the modules for this kernel (the last override read wins), naming the file and line |
| [`6a79a2a`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/6a79a2a9) boot install check | With a boot install, `p2p-check.sh` FAILs when modprobe resolves a module to anything but the installed build, and says why (a later override, its own line not applying, or modules.dep not rebuilt) |
| [`85929ec`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/85929ec7ad9fda064f5d08fbc00172d86c5a4a46) integrity test | A failed transfer prints the first and last wrong word as read and as expected (an outside report's failing reads printed no value). Passing output unchanged |
| [`2d07df9`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/2d07df99) card names, package hold | The scripts printed "RTX 3080 20GB" for every verified card; they now name it by its device id (an RTX 3090 is `2204`). `p2p-install.sh` warns, without refusing, when installed 615 packages are not held ([step 3](procedure.md#pin-the-driver-version)): after a boot install an upgrade to a newer 615 user space leaves the modules behind |
| [`13533a2`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/13533a2e3beb2bfed640f3552d5072f81fe37319) shellcheck | Two `shellcheck` comments, so the fork's own test case 90 passes with shellcheck 0.11 |
| [`739ea20`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/739ea202cd8529c60fdc82907852f61eb8a19cbb) port to 620.73.04 | Ubuntu's archive replaced 615.71.09 with 620.73.04. Rooster-Cogburn77's port merges NVIDIA's 620.73.04 under every change above; where NVIDIA's 620 code already does what a fork change did, the change is dropped ([security review](security-review.md#the-62073-04-version)) |
| [`c60a1fb`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/c60a1fb7ef112981d8ac126a2acd5218b4e4ae56) trial load beside an old install | `p2p-load.sh` and `p2p-check.sh` can load and check the 620 build while a 615 boot install is still in place, say how to get from one to the other, and the scripts' stop file also blacklists each module |
| [`ec96e9d`](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/commit/ec96e9d9327bc9616cb5faaac3e976032624996c) kernel 7.0 dma-buf renames | The build checks kernel 7.0's renamed dma-buf function and callback apart (the fix Canonical ships in Ubuntu's 620 packages) |

To see the full difference:

```bash
git diff ab0ee7d HEAD --stat
```
