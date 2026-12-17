# Report template: what to gather from your machine

- **What you get:** a list of everything a report needs, why each thing matters for P2P, and the command that shows
  it. Then the report itself, to copy and fill in. A report like this saves the next owner of the same board or cards
  an evening, working or not.
- **The quick way:** most of it comes from one command, run in this repository's folder (it changes nothing):

  ```bash
  python3 tools/which-setup.py --test --report
  ```

  Its last part is a report in the shape below, with a file name. Fill in the lines in `[brackets]`, check the rest
  against the list, and paste it into [a new issue](https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus/issues/new?template=report.yml).
- **Not on one machine yet?** The list below is also what to write down while you set up, so nothing has to be looked
  up later.

## What to gather

The machine. What matters most is where each card sits: in a slot wired to the CPU, behind the board's chipset, behind
a PCIe switch, or on a splitter, riser or cable. That decides whether P2P can work and how fast.

| What | Why it matters | How to find it |
|---|---|---|
| **CPU**, and how many sockets | An Intel desktop CPU (Core) passes writes between its slots but not reads, so P2P cannot work between two of its slots. Between two sockets P2P can be slower than system RAM | `lscpu \| grep -E 'Model name\|Socket'` |
| **Board**: maker, model and chipset (B550, X570, Z390, ...) | Chipset slots and the BIOS options differ per board. Two cards behind one chipset lost every byte on some boards | `cat /sys/class/dmi/id/board_vendor /sys/class/dmi/id/board_name`; the chipset is on the maker's page for the board |
| **BIOS** version, and the settings you changed | Above 4G Decoding and Resizable BAR give the cards their memory windows; Secure Boot blocks unsigned modules; bifurcation splits a slot | `cat /sys/class/dmi/id/bios_version`; the settings: write down what you set |
| **Each card**: model, memory, chip | Two different chips (an RTX 3060 with an RTX 3090) need the chip shim; Turing and Ampere together need a patched `libcuda` | `nvidia-smi --query-gpu=index,name,pci.bus_id,memory.total --format=csv` |
| **Where each card sits**: CPU slot, chipset slot, or behind a PCIe switch | A chipset slot caps the speed and can drop reads; a switch can carry P2P between its cards | `nvidia-smi topo -m` (`PHB`, `PIX`, `NODE`, `SYS`), `lspci -tv`, the board manual's slot table; `which-setup.py` names it for each card |
| **A PCIe switch card**, and its model (PEX8749, PEX88096, ...) | Cards behind one switch reach each other without the CPU | `lspci \| grep -i -E 'PLX\|PEX\|ASMedia\|switch'` |
| **A splitter, riser, OCuLink cable or M.2 adapter**, and which card is on it | They change the link, and some do not train at full speed. Software cannot see a splitter: write it down | by hand: what you plugged where |
| **Each card's link** under load (PCIe generation and width) | The slowest link sets every speed between two cards | `sudo lspci -vv -s <bus> \| grep LnkSta` while the card is busy; an idle card drops to 2.5 GT/s |
| **Memory window (BAR1)** of each card | P2P needs it at least as large as the card's memory | `nvidia-smi -q -d MEMORY \| grep -A3 BAR1` |
| **IOMMU** mode | Translating instead of passthrough lost every copy on two machines | `cat /proc/cmdline` (`iommu=pt`) |
| **Driver**: version; NVIDIA's own or this guide's patched build; trial load or boot install | Each driver version behaves differently | `cat /proc/driver/nvidia/version` |
| **OS and kernel** | Builds depend on them | `uname -r`; `grep PRETTY /etc/os-release` |

The result. `OK` from `nvidia-smi` is not proof: on some boards every copy was lost while it said `OK`.

| What | How |
|---|---|
| **What the driver offers** | `nvidia-smi topo -p2p r` (and `-p2p w`) |
| **The data check**: every byte compared | the integrity test ([procedure step 14](../docs/procedure.md#14-integrity-test)): its last line `ALL PASS`, or the `FAIL` lines; with NVIDIA's own driver `tools/p2p_patterns`, as in the procedure |
| **Speed between the cards** | the integrity test's bandwidth line, or `./tools/p2p_bandwidth` |
| **Your program, with and without P2P** | the same command and settings twice: once as usual, once with `NCCL_P2P_DISABLE=1` (P2P off for NCCL). Tokens per second for a prompt and for generation, or ms per step |
| **What went wrong on the way** | the error line from the screen, and what fixed it |

## The report, to copy

```markdown
# <Cards>, <board or what is special> (<works | works with limits | does not work>)

**In short:** what you ran and what you saw, in a sentence or two: faster, slower, the same, an error.

| | |
|---|---|
| Result | works, works with limits, or does not work |
| CPU | model; the number of sockets if more than one |
| Board | maker and model (its chipset); BIOS version; the settings you changed |
| Cards | each card: model, memory, the slot (CPU lanes, behind the chipset, behind a switch), its link (PCIe 4.0 x16), its memory window |
| Switches, splitters, cables | a PCIe switch card and its model, a splitter, a riser, an OCuLink cable, an M.2 adapter, and which card is on it; or none |
| Software | OS, kernel, the driver (version, NVIDIA's own or the patched build), CUDA, IOMMU mode |
| Who, when | your GitHub name, or "anonymous"; the date |

**Result:** what `nvidia-smi topo -p2p r` says, the data check, the speed between the cards, and your program's numbers
with and without P2P.

**On the way:** what went wrong before it worked, with the error line.

**Not tested:** what you did not try.
```

## The file name

Every report here is a file named after its hardware: `<cpu>_<board>_<card>_<card>.md`. Lowercase, `-` inside a part,
`_` between parts. `which-setup.py --report` suggests one.

- **CPU**: `ryzen9-3900x`, `core-i9-10900kf`, `xeon-e5-2690v4`, `epyc-7302`; two or more sockets `2x-xeon-e5-2699v3`.
- **Board**: maker and model, `msi-mpg-b550-gaming-plus`, `gigabyte-x570-aorus-ultra`; if you do not know the model,
  the chipset (`x99`, `z390`).
- **Cards**: one part each, equal cards counted: `rtx3090`, `2x-rtx3060`, `tesla-v100-32gb`. Cards in slots wired to
  the CPU come first.
- **Where a card sits**, when it is not a CPU slot: `-chipset`, `-splitter`, `-riser`, `-oculink`, `-m2`, or the switch
  it is behind (`-pex8749`, `-pex88096`, `-asm1184e`).

Example: `ryzen9-3900x_msi-mpg-b550-gaming-plus_rtx3060_rtx3090-chipset.md` is an RTX 3060 in the CPU slot and an RTX
3090 behind the chipset of an MSI MPG B550 GAMING PLUS.

## What not to paste

Host names, user names, serial numbers, GPU UUIDs and IP addresses do not belong in a report. `which-setup.py`'s report
block leaves them out. Its main output, above the report, names folders on your machine, such as your home folder:
look it over before you paste it, or paste only the report block.
