<a id="outside-report-three-rtx-3090s-on-a-supermicro-h12ssl-i-epyc-7302"></a>
# Three RTX 3090s on a Supermicro H12SSL-i, EPYC 7302, every card at x16 on CPU lanes (works)

**In short:** three RTX 3090s on a server board with one CPU, each on its own CPU root port at PCIe 4.0 x16, with
this guide's patched driver. Every byte arrived on all three pairs, at 26.4 GB/s each way. In llama.cpp, tensor
split with [NCCL](../docs/glossary.md#nccl) and P2P generated 69 % faster than llama.cpp's default layer split, at the
same prompt speed. Without P2P, tensor split read prompts three times more slowly. NCCL needed `NCCL_P2P_LEVEL`,
and `NCCL_P2P_READ_ENABLE=1` made prompts 45 % slower. This is the machine behind the second row of the README's
table.

| | |
|---|---|
| Result | works |
| CPU | AMD EPYC 7302, one socket |
| Board | Supermicro H12SSL-i (server, no chipset slots used) |
| Cards | three Gigabyte RTX 3090 24 GB (GA102), each at PCIe 4.0 x16; 32 GiB memory windows, grown by the reporter's own service before the driver loads |
| Switches, splitters, cables | none |
| Machine | Supermicro H12SSL-i, AMD EPYC 7302 (one socket). Every card on its own CPU root port, over two of the CPU's root complexes: `nvidia-smi topo -m` says `PHB` for one pair and `NODE` for the other two. No switch, no chipset; `iommu=pt` |
| Software | Ubuntu 26.04, kernel 7.0.0-44, driver 615.71.09 with the fork at `85929ec`, as a trial load; CUDA Toolkit 12.4; llama.cpp `8cb0d98c`; NCCL from a Python package (2.30.7 in the follow-up run; not recorded for the first); cards capped at 300 W |
| Who, when | [Rooster-Cogburn77](https://github.com/Rooster-Cogburn77), [geforce-dynbar1-p2p#1](https://github.com/Cinderella-Man/geforce-dynbar1-p2p/issues/1), 2026-11-29, with a follow-up in the same issue; not reproduced here |

**Result:** the [integrity test](../docs/glossary.md#integrity-test) passed on all three pairs: 264 cases and 1,403.6 GiB
each, 4.1 TiB in all, 26.4 GB/s each way and 51.2 GB/s both ways at once on every pair. With peer access between
all three cards, each card allocated 23,552 MiB, and every write into it from the other two was right
([`tools/p2p_peermap`](../tools/p2p_peermap.cu)).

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
  ([troubleshooting](../docs/troubleshooting.md#nccl-goes-via-shm-although-cuda-offers-peer-access)).
- `p2p-install.sh` refused the boot install because of the reporter's own `install nvidia` line in modprobe.d
  ([troubleshooting](../docs/troubleshooting.md#p2p-installsh-refuses-other-modprobed-lines-set-the-options-this-install-owns-or-hook-nvidia)).
  The reporter then loaded the build at every boot through their own service: two reboots, and the integrity test
  `ALL PASS` again.

**Not tested:** the driver's 620.73.04 version in these runs (the reporter ported the fork to it afterwards; the
numbers here are 615.71.09), two cards only, vLLM, and what holds this machine's route through system RAM back.
