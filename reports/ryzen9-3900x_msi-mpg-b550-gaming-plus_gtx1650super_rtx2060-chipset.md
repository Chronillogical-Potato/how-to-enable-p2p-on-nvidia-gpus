<a id="turing-pair-rtx-2060--gtx-1650-super"></a>
# RTX 2060 + GTX 1650 SUPER, a Turing pair with one card in a chipset slot (works)

**In short:** these two cards of the RTX 20 / GTX 16 generation (Turing) exchange data directly as fast as two
RTX 3080s in the same slots, and 1.3 TB of test copies arrived without an error. With both cards sending at once:
5.49 GB/s, against 3.26 GB/s through system RAM. One card's slot, not the cards, sets these speeds.

| | |
|---|---|
| Result | works (experimental) |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | RTX 2060 (GPU0) and GTX 1650 SUPER (GPU1, the 4 GB card): two different Turing chips |
| Switches, splitters, cables | none |
| Machine | the test rig, same two slots as the RTX 3080 pair in [benchmarks.md](../docs/benchmarks.md): GPU0 in the B550 [chipset slot](../docs/glossary.md#cpu-slot-cpu-lanes-chipset-slot), PCIe 3.0 x4, which caps every transfer; GPU1 in a CPU slot |
| Software | set up with [turing.md](../docs/turing.md); every CUDA program ran with the [shim](../docs/glossary.md#the-shim-the-patched-copy-of-libcuda), a small library loaded before the program |
| Who, when | my test rig, 2026-11-23 ([the log](../docs/results/test-rig-session.md#turing-pair-rtx-2060--gtx-1650-super-2026-11-23)) |

**Result:** without P2P (through system RAM) -> **with P2P**:

| | Turing pair | RTX 3080 pair |
|---|---|---|
| Delay for one GPU to send a copy to the other, average of both directions | 29 -> **1.5 µs** | 19 -> 1.4 µs |
| Both GPUs sending to each other at the same time | 3.26 -> **5.49 GB/s** | 3.50 -> 5.46 GB/s |
| NCCL all_reduce (syncing a model split across both GPUs), 512 MiB | 1.89 -> **2.74 GB/s** | 1.85 -> 2.72 GB/s |
| NCCL all_gather (each GPU collects the other's data), 512 MiB | 1.53 -> **2.73 GB/s** | 1.56 -> 2.69 GB/s |
| NCCL send/recv, 512 MiB | 1.86 -> **2.49 GB/s** | 1.79 -> 2.72 GB/s |
| Errors in 1.3 TB of GPU-to-GPU test copies (two integrity runs) | **0** | 0 |

P2P on Turing is as fast as on the RTX 3080s here: GPU0's x4 chipset link sets the pace for both pairs. NCCL's
largest size is 512 MiB because of the 4 GB card. All numbers, how they were measured, and how repeatable they are:
[benchmarks.md](../docs/benchmarks.md#turing-pair-rtx-2060--gtx-1650-super).

**On the way:** each card's [memory window](../docs/glossary.md#bar1-the-memory-window) (BAR1) had to be grown first,
and five ways of doing that did not work. They are in the next section.

<a id="what-did-not-work-and-why"></a>
## Growing the Turing cards' memory windows: what did not work, and why

**In short:** the RTX 2060 and the GTX 1650 SUPER start with a 256 MB memory window (BAR1), too small for P2P. The
resize tool alone could not grow it on this board, and four ways around that did not work either, one of them
ending in a hard freeze. What works is [T2](../docs/procedure.md#t2-add-the-usb-c-pre-step), the USB-C pre-step of the
procedure.

All of these were tried on the test rig, so you do not have to:

| Tried | What happened |
|---|---|
| The resize tool alone | `resize failed (No space left on device)` for both cards: the GPUs' own USB-C functions sat in the windows. Fixed by T2. |
| The tool's layout module (`--layout dryrun`) | Plan only. It would refuse anyway: the chipset's USB and SATA controllers and the GPUs' USB-C functions already have drivers when it runs, and it never touches the boot VGA card. Upstream has not tested it on real switch hardware, and on this board it would hold the network card. |
| Arm `0x610`, then a warm reboot, hoping the firmware sizes the window | The firmware still assigned 256 MB. |
| Remove the whole chipset [root port](../docs/glossary.md#root-port-host-bridge-socket) and rescan, with the BAR1 size set by hand | **Hard freeze**, power cycle needed; not even a software reboot timer fired. Do not. |
| Smaller windows | No help: the patch needs BAR1 at least as large as VRAM, and the firmware's 289 MB windows had no room above 256 MB anyway. |

**Not tested:** the cmp50hx-unlock project solved the same window problem on TU102 cards (RTX 2080 Ti, CMP 50HX)
differently, with the kernel options `pci=realloc,hpmemsize=8G` plus a firmware or kernel ReBAR patch. Not tried
here.

For experiments like these, arm the AMD chipset's hardware watchdog first, so a frozen machine resets itself
(runtime only, gone after a reboot):

```bash
sudo modprobe sp5100_tco
sudo mkdir -p /run/systemd/system.conf.d
printf '[Manager]\nRuntimeWatchdogSec=60s\n' | sudo tee /run/systemd/system.conf.d/90-watchdog.conf
sudo systemctl daemon-reexec
```

## vLLM's own all-reduce reset the machine (does not work)

vLLM 0.34.0 with tensor parallel 2 on this pair: through NCCL's P2P it ran, about as fast as without P2P (the GTX 1650
SUPER computes far slower than the exchange). With vLLM's own all-reduce, its default whenever CUDA offers P2P, the
first prompt reset the whole machine: "an uncorrected error caused a data fabric sync flood event". `tools/p2p_patterns`
reproduced it without vLLM, with both cards' kernels reading each other's memory at once at 36 x 512 threads. Pass
`--disable-custom-all-reduce` on such a pair
([the full report](../benchmarks/vllm/README.md#rtx-2060--gtx-1650-super-on-a-b550-vllms-custom-all-reduce-reset-the-machine-does-not-work),
[troubleshooting](../docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).
