<a id="three-rtx-3090s"></a>
# Three RTX 3090s, one behind the chipset (works)

**In short:** all three pairs passed the integrity test. The two cards on CPU lanes exchange 13.12 / 13.17 GB/s one
way, and a pair with the card behind the chipset 6.60 GB/s. With the build at `b70b69c` each card could allocate
23552 MiB of its 24 GB while the other two cards reached into it. The older build ran out of memory above
16352 MiB.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 5900X |
| Board | Gigabyte X570 AORUS ULTRA (AMD X570) |
| Cards | three RTX 3090s, 24 GB each, with 32 GiB memory windows |
| Switches, splitters, cables | none |
| Machine | another machine: GPU0 behind the chipset on an x4 link, GPU1 and GPU2 on CPU lanes at x8 |
| Software | the build at `b70b69c`; the old build at `25c929e` for the comparison |
| Who, when | another machine of mine, 2026-11-25 ([three-cards.md](../docs/three-cards.md), which has the machine's table) |

## Integrity test

`p2p-check.sh --integrity`, the build at `b70b69c`, all three pairs (264 cases each, both directions, 1.4 TiB
byte-exact each):

| Pair | Path | One way | Both ways at once | Result |
|---|---|---|---|---|
| GPU0 <-> GPU1 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.75 GB/s | **PASS** |
| GPU0 <-> GPU2 | chipset x4 <-> CPU x8 | 6.60 / 6.60 GB/s | 12.76 GB/s | **PASS** |
| GPU1 <-> GPU2 | CPU x8 <-> CPU x8 | 13.12 / 13.17 GB/s | 16.65 GB/s | **PASS** |

The [kernel log](../docs/glossary.md#kernel-log) had no [`Xid`](../docs/glossary.md#xid), [`AER`](../docs/glossary.md#aer) or
[IOMMU](../docs/glossary.md#iommu-passthrough-iommupt) lines. The chipset card's x4 link sets the pace for its two pairs.

## Peer memory, old and new build

With the new build every card allocated up to 23552 MiB while the other two cards mapped it, and every byte was
right. The old build ran out of memory above 16352 MiB per card:

| MiB per card | Old build (`25c929e`) | New build (`b70b69c`) |
|---|---|---|
| 15000, 16000 | all three ok, data exact | |
| 16352 | all three ok, data exact | |
| 16400 | **GPU1: out of memory** (23.9 GB free) | all three ok, data exact |
| 17408, 20480 | **GPU1: out of memory** | all three ok, data exact |
| 22528, 23552 | | all three ok, data exact |

How it was tested: [`tools/p2p_peermap`](../tools/p2p_peermap.cu) turns on peer access between all three cards,
then allocates the same size on each card in turn, so each allocation is mapped into the other two. Then every card
writes into the end of every other card's allocation, and the owner checks it word by word:

```bash
nvcc -O2 -arch=native tools/p2p_peermap.cu -o tools/p2p_peermap -lnvidia-ml
```

```bash
./tools/p2p_peermap 20480
```

16352 MiB is exactly what the old check allowed: each card may map 32768 - 64 MiB of the other two cards together,
so 16352 MiB of each. With the new build each card can map the whole of the others' memory. Each card's BAR1 holds
its own allocation once, however many cards map it (`BAR1 used` 23.5 of 32 GiB per card at 23552 MiB), so 24 GB cards
with 32 GiB windows have room to spare. An outside report with three RTX 3090s on an EPYC 7302 got the same at
23552 MiB: all six peer writes right, `BAR1 used` 23555 of 32768 MiB on each card
([geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1)).

## Other runs on this machine

The same three cards, the one behind the chipset included:

- **llama.cpp**, Qwen3.8-27B Q8_0 split by tensor across all three, tokens per second for a 2048-token prompt /
  generation: built without NCCL 348 / 32.5, with NCCL through system RAM 1,366 / 51.2, with NCCL and P2P
  **1,695 / 54.7** (+24 % / +7 % for P2P) ([three-cards.md](../docs/three-cards.md)).
- **Driver 620.73.04**, the one the procedure installs now: the way up from 615.71.09, the build, the trial load, the
  integrity test, the boot install and a reboot, verified 2026-12-11.
- **The boot install with VRAMShare's change in the same build**: P2P and memory sharing at every boot, verified over
  one reboot (2026-11-30); a new kernel through step 17, with a second installed kernel standing in (2026-11-30).
- **Strata** across the three cards (Qwen3.8-Flash-Next): NCCL over P2P read prompts 9 to 10 % more slowly than
  through system RAM; P2P helped generation about 2 % through Strata's own push between the cards
  ([strata.md](../docs/strata.md)).
