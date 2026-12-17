# Two RTX 3090s on a Supermicro H12SSL-i, EPYC 7F52 (works)

**In short:** two ASUS ROG Strix RTX 3090s on CPU lanes of an EPYC server board. P2P passed the
[integrity test](../docs/glossary.md#integrity-test) on the trial load and again after the boot install, at 26.4 GB/s
each way and 51.2 GB/s both ways at once: about 2.4 times the copies through system RAM. One card's firmware capped its
window at 256 MB; geforce-bar1-resize's `0x610` route gave it 32 GiB. The reporter's single-chat model speed did not
change with P2P, which they explain: a layer split passes only a few kilobytes between the cards per token.

| | |
|---|---|
| Result | works |
| CPU | AMD EPYC 7F52 (16 cores, one socket) |
| Board | Supermicro H12SSL-i (server) |
| Cards | 2x ASUS ROG Strix RTX 3090 24 GB (`10de:2204`, subsystem `1043:87af`, vBIOS 94.02.42.00.A9), on CPU lanes (`01:00.0`, `81:00.0`); BAR1 32768 MiB each (one card natively, one through the `0x610` route); an RTX 4070 in the same machine, left out |
| Switches, splitters, cables | none |
| Software | kernel 6.8.0; Ubuntu's `nvidia-driver-615-open` 615.71.09 with the original patch's modules, trial load, then the boot install (`p2p-install.sh`) |
| Who, when | [brainbox3090](https://github.com/brainbox3090), [geforce-dynbar1-p2p#8](https://github.com/noon-at-cgn/geforce-dynbar1-p2p/issues/8) (the original repository of the patch), 2026-11-23, with a follow-up on programs; not reproduced here |

**Result:** `RESULT PASS`, 264 cases, 1403.6 GiB, after the boot install and before it; **26.39 / 26.39 GB/s** one way,
**51.21 GB/s** both ways at once, 0 `Xid` / `AER` / `DMAR`. On the stock driver: no peer access, copies through system
RAM about 10.6-11 GB/s, 13-15 µs latency. A single-engine layer-split decode measured no difference with P2P.

**On the way:** one card's resizable-BAR capability stops at 256 MB, which no BIOS setting changes; the `0x610` route of
geforce-bar1-resize fixed it. The NVIDIA driver must stay out of the initramfs so that the resize runs before the
driver binds.

**Not tested:** tensor parallel (vLLM, llama.cpp's tensor split), where the reporter expects P2P to show.
