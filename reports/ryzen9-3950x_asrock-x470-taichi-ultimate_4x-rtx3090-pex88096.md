<a id="outside-report-four-rtx-3090s-behind-a-pex88096-switch-on-an-x470"></a>
# Four RTX 3090s behind a PEX88096 PCIe switch on an ASRock X470 (works)

**In short:** four RTX 3090s sit on one PCIe switch card, a Broadcom PEX88096, in the board's CPU slot. Each card
has its own PCIe 4.0 x16 link to the switch. P2P worked on all six pairs, at 26.4 GB/s each way, although the board
itself is PCIe 3.0. With the switch and P2P together, vLLM with the model split across all four cards generated
4.5 times faster for one user. The switch and P2P arrived together, so how much of that is P2P alone was not
measured. Behind the switch, the cards' memory windows took three extra steps.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3950X |
| Board | ASRock X470 Taichi Ultimate (AMD X470) |
| Cards | 4x RTX 3090 24 GB (GA102): NVIDIA (vBIOS 94.02.59.00.AF, the card the firmware starts the display on), MSI liquid-cooled (94.02.42.00.F1), NVIDIA Founders Edition (94.02.27.00.02), Gigabyte (94.02.42.80.88); each on its own port of the switch at PCIe 4.0 x16; power capped at 250 W; BAR1 32768 MiB on all four |
| Switches, splitters, cables | a Broadcom PEX88096 PCIe 4.0 switch card in the CPU x16 slot, linked to the CPU at PCIe 3.0 x16; all four cards behind it |
| Machine | ASRock X470 Taichi Ultimate, Ryzen 9 3950X, 128 GB ECC RAM; the switch card (Broadcom PEX88096, PCIe 4.0) in the board's CPU x16 slot, linked to the CPU at PCIe 3.0 x16; the reporter found no IOMMU (AMD-Vi) on this board |
| Software | this guide's [patched driver](../docs/glossary.md#stock-driver-patched-driver) 615.71.09 (the fork at commit `e5ad35d`, built from Ubuntu's `nvidia-dkms-open-615.71.09` package), boot install; noon-at-cgn's geforce-bar1-resize 0.2 (`5346660`) with its layout module, one check removed (see On the way); stock `libcuda`; Ubuntu 26.04.1, kernel 7.0.0-44, `iommu=pt`, Secure Boot off; vLLM in a container (a 0.30.1 development build with the reporter's own patches) |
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
  [boards.md](../docs/boards.md#what-is-known-board-by-board)).
- The integrity test passed on three of the six pairs: 264 cases each, both directions, 4 KiB to 4 GiB, every word
  compared, 1,403.6 GiB per pair. Which three was not reported.

**vLLM**, Qwen3.8-27B (int4, W4A16 GPTQ), the same model, container and 250 W cap before and after. Tokens per second
generated (all users together) and read from a 10K-token prompt, cold. Before the switch, two cards sat on the
board's CPU slots at PCIe 3.0 (6.7 / 6.6 GB/s). The other two sat behind an ASMedia ASM1184e, a small switch with a
PCIe 2.0 x1 link (0.38 GB/s). P2P was off on every pair (`GNS`).

| How the model is split | 1 user | 4 users | 8 users | 12 users | 10K-token prompt |
|---|---|---|---|---|---|
| Before: [tensor parallel](../docs/glossary.md#tensor-parallel-tensor-split-layer-split) over four cards (TP4) | 21.1 | 51.1 | | 80.1 | 145.7 |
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
  [Resizable BAR](../docs/glossary.md#resizable-bar-above-4g-decoding) capability; the other three list 32 GiB. The driver
  refused every pair with that card, half of all pairs
  ([troubleshooting](../docs/troubleshooting.md#kernel-log-dynbar1p2p--bar1-is-smaller-than-vram-bar1-p2p-not-advertised)).
  geforce-bar1-resize's `0x610` route (`VAL=9`) grew it to 32 GiB.
- **Behind the switch the plain resize failed** with `No space left on device`: the firmware had sized the switch's
  windows for the cards' windows at boot. geforce-bar1-resize's optional layout module (`gbr_layout`) repacked every
  window below the [root port](../docs/glossary.md#root-port-host-bridge-socket), and then the resize went through. This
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
  fixed that, as in [procedure step 16a](../docs/procedure.md#16a-keep-the-nvidia-driver-out-of-the-initramfs).
- **After a kernel update the stock driver came back, with no error anywhere**: `nvidia-smi` fine, `topo -p2p r`
  `GNS` on every pair. The boot install is for one kernel;
  [procedure step 17](../docs/procedure.md#17-kernel-and-driver-updates) brings P2P back
  ([troubleshooting](../docs/troubleshooting.md#nvidia-smi-shows-gns-again-after-a-reboot)). The reporter also found that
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
  forks, with fixes made since ([procedure step 4b](../docs/procedure.md#4b-a-bar1-at-least-as-large-as-each-cards-memory),
  [step 9](../docs/procedure.md#9-what-the-fork-changes-compared-to-upstream-nothing-to-do)).
