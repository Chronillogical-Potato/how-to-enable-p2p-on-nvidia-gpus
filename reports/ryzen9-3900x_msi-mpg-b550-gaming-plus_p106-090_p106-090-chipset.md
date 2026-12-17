<a id="p2p-on-the-test-rig-two-p106-090s-verified"></a>
# Two P106-090s in the test rig, nothing forced (works)

**In short:** two P106-090 mining cards get P2P from NVIDIA's own driver with no override, and every byte arrived.
The cards themselves cap the speed at about 0.84 GB/s each way, in any slot.

| | |
|---|---|
| Result | works |
| CPU | AMD Ryzen 9 3900X |
| Board | MSI MPG B550 GAMING PLUS (AMD B550) |
| Cards | 2x P106-090 (`10de:1c09`, GP106, 6 GB), mining cards without video outputs and with passive heatsinks |
| | Slots: the test rig's usual two, B550 chipset slot and CPU slot. Both cards link at **PCIe 1.0 x4**, the most a P106-090 supports (`lspci`: `LnkCap ... 2.5GT/s, Width x4`) |
| Switches, splitters, cables | none |
| Machine | the test rig's B550 board, Ryzen 9 3900X |
| Software | Ubuntu 26.04.1, kernel 7.0.0-44, `nvidia-driver-580` 580.178.04, CUDA 12.4, `iommu=pt` ([procedure.md step 4](../docs/procedure.md#4-iommu-in-passthrough-mode)). No `ForceP2P`, `RegistryDwords` empty |
| Who, when | my test rig, 2026-11-23 |

**Result:** `nvidia-smi topo -p2p r` showed `OK` straight away and CUDA reported peer access both ways. The integrity
test, built for `sm_61` ([step 4](../docs/pascal-and-volta.md#building-the-test-programs-for-pascal-and-volta)):

```
bandwidth (cudaMemcpyPeerAsync, 256 MiB x 20, contents checked): A->B 0.84 GB/s, B->A 0.83 GB/s, both ways at once 1.48 GB/s
RESULT PASS 0000:04:00.0 0000:2b:00.0 max-mib 4096 cases 264 transfers 2112 copied 1403.6 GiB
```

33.7 minutes, no IOMMU faults, AER or Xid lines. `p2pBandwidthLatencyTest`, P2P off (through system RAM) -> **on**:

| | GPU0 -> GPU1 / GPU1 -> GPU0 |
|---|---|
| Both directions at once | 1.09 -> **1.48 GB/s** (+36 %) |
| One direction | 0.82 / 0.74 -> 0.84 / 0.83 GB/s |
| Copy latency, GPU-timed | 22.4 / 22.2 -> **3.11 / 3.10 µs** |
| Copy latency, CPU-timed | 5.71 / 5.62 -> **1.72 / 1.73 µs** |

One direction stays at the cards' PCIe 1.0 x4 limit; P2P cannot change that. The gain is in latency and in traffic
both ways, as on every other pair.

**On the way:** three things to know before trying this with P106 cards:

- **The board needs a display card to boot.** A P106 has no video outputs and no display firmware, and the Ryzen 9
  3900X has no integrated graphics: with only the two P106s the board stopped at POST with its VGA debug LED on. A GTX
  1070 Ti on a mining [riser](../docs/glossary.md#riser-oculink-bifurcation-splitter) in a PCIe x1 slot fixed POST. (That card
  then [dropped off the bus](../docs/glossary.md#falls-off-the-bus) when the driver loaded,
  likely for lack of riser power, which stops every CUDA program:
  [troubleshooting](../docs/troubleshooting.md#cudagetdevicecount-invalid-device-ordinal-with-one-gpu-that-failed-to-start).)
- **Passive cooling.** These cards rely on a mining frame's airflow. The test ran with the power limit at its minimum
  (`sudo nvidia-smi -i 0,1 -pl 60`, until the next reboot) and a small script that logged the temperatures every 2 s and
  would have stopped the test at 75 °C. The peak was 46 °C: copies at PCIe 1.0 x4 keep the GPUs mostly idle. Heavier
  work would heat them far more.
- **The cards themselves cap the bandwidth** at about 0.84 GB/s each way, in any slot.
