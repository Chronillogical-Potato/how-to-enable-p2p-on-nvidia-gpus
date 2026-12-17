# Two RTX 4060 Ti 16GB on an ASUS B460, one behind the chipset (does not work: writes only)

**In short:** two identical RTX 4060 Ti cards, one on the CPU's lanes and one behind the Intel B460 chipset. Writes
into the other card's memory arrived byte-exact both ways, but **every read from the other card came back as
`0xffffffff`**, with no error, no hang and nothing in the kernel log. Most programs that use P2P read across at some
point, so P2P is not usable on this board. The chipset passes peer writes on and drops peer reads.

| | |
|---|---|
| Result | does not work: writes arrive, reads return `0xffffffff` |
| CPU | Intel Core i5-10400 |
| Board | an ASUS B460 board (Intel B460; model not reported) |
| Cards | 2x RTX 4060 Ti 16GB (AD106, Ada): GPU0 on CPU lanes, PCIe 3.0 x8; GPU1 in a chipset slot, x4 over DMI 3.0 |
| Switches, splitters, cables | none |
| Software | NVIDIA's open driver 620.70.06 with a different P2P patch than this guide's |
| Who, when | an outside report, not reproduced here; no public link recorded |

**Result:** writes byte-exact both ways, 5.44 GB/s both ways at once (as on the test rig's chipset slot). Every read,
both directions, `0xffffffff`.

**On the way:** `nvidia-smi topo -p2p r` said `OK` while reads failed
([troubleshooting](../docs/troubleshooting.md#peer-reads-return-0xffffffff-writes-work)).

**Not tested:** this guide's patched driver; both cards on CPU lanes (would need a board that splits the CPU's lanes
x8/x8). A route that only writes, such as memory sharing in write mode, is not P2P and not part of this guide.
