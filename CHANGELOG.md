# Changelog

What changed when, newest first: the procedure, the fork it pins
([Cinderella-Man/geforce-dynbar1-p2p](https://github.com/Cinderella-Man/geforce-dynbar1-p2p)) and these pages. The
guides describe the current state only; the dates live here. Each pin's full story, with what ran at it:
[results](docs/results/README.md#status-of-each-step) and the [security review](docs/security-review.md).

## 2026-12-01

- **DRMShare is now VRAMShare** (the same project under a clearer name:
  [Cinderella-Man/vramshare](https://github.com/Cinderella-Man/vramshare); GitHub forwards the old addresses). This
  guide's links, step 16c (its option file is now `/etc/modprobe.d/vramshare.conf`; an existing `drmshare.conf` keeps
  working), `tools/which-setup.py` (it recognizes a boot install made under either name) and `tools/vllm-volta` say
  VRAMShare. The NCCL fork's settings are `NCCL_VRAMSHARE_*`; the old `NCCL_DRMSHARE_*` names are still read.
- **vLLM on a Tesla V100 beside a newer card, in one process, with volta-forever's `main`**
  ([pascal-and-volta.md](docs/pascal-and-volta.md)): volta-forever fixed on its `main` (since `c37caa2`) the bug we
  reported, [nbald/volta-forever#27](https://github.com/nbald/volta-forever/issues/27) (v0.1.6 broke cuBLAS on the
  newer card), so vLLM's own start runs every card through `vf`, with the NCCL given by `VF_AUDIT_MAP`. Tested at
  `2cd5e9b` on a V100 + RTX 3090 with stock NCCL through host memory: the same answers as one process per card, prefill
  about 1 % faster, decode level; `vf vllm serve --tensor-parallel-size 2` too. `tools/vllm-volta` stays for the
  release v0.1.6; it says so, and so do `which-setup.py` and the which-setup picture.

## 2026-11-30

- **These pages reorganised by reader**: a short README, the procedure with its nine-line overview first, the setup
  pages, reference pages, and the measurements in [docs/results](docs/results/README.md). Every old link still lands:
  moved sections are listed at the end of the page they left, with their old anchors.
- **Fork pin `13533a2`** (scripts only): the verified cards are named by their device id, where every one was called
  "RTX 3080 20GB"; `p2p-install.sh` warns when installed 615 packages are not held (fork commit `2d07df9`). The driver
  code is `85929ec`'s.
- **P2P and DRMShare at every boot, as one build and one install** ([procedure step 16c](docs/procedure.md#16c-drmshare-too-one-build-one-install)):
  on three RTX 3090s on an X570, the integrity test `ALL PASS`, the boot install and a reboot.
- **Step 17 verified for a new kernel**: a second installed kernel booted with the stock driver, then with the build
  after the rebuild; building for a kernel not yet booted (`KERNEL_UNAME`, `KVER`). A real kernel update through apt
  was not run.

## 2026-11-29

- **`NCCL_P2P_READ_ENABLE=1`** recommended with P2P when every card is on CPU lanes, and left off with a card behind a
  chipset.
- `tools/which-setup.py`, the which-setup picture, and `tools/vllm-volta` (vLLM with a Tesla V100 beside newer cards).
- DRMShare's NCCL fork serves programs with one process per GPU too (PyTorch DDP, vLLM).
- Copy engines reading both ways reset the B550 test rig with DRMShare as well
  ([troubleshooting](docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood)).

## 2026-11-28

- **"Offered" and "verified" instead of "OK"**: `OK` from the driver is not proof, and the README lists every case
  where it was wrong. Fork pin `9f80306`: `p2p-check.sh` without `--integrity` ends in
  `SETUP OK, DATA NOT CHECKED`.
- **Fork pin `4361112`**: cards on two root ports of an Intel desktop or laptop CPU are refused (fork commit `e067c4a`):
  such a CPU does not route peer reads. The GA102 cards with passing integrity tests are verified.
- **Fork pin `85929ec`** (scripts and the integrity test): a boot install that works on Debian's kernel versions,
  checks that the next boot loads it, and shows the values a failed transfer read. Run at this pin on three RTX 3090s,
  everything but the reboot.
- Step 4b run on a Zotac RTX 3080 12 GB and an RTX 4080 SUPER with Resizable BAR off.
- The guide points to our forks of noon-at-cgn's tools, `geforce-bar1-resize` included.

## 2026-11-25

- **Fork pin `b70b69c`**: peer access between all cards at once, for three or more cards; the scripts take only module
  files (fork commit `4c5a97a`). Three RTX 3090s, trial load.
- **Fork pin `d8f11e2`**: cards on two Intel CPU sockets of the Xeon E5/E7 generations up to v4 are refused, as in
  NVIDIA's own driver (fork commit `acd74cf`); the integrity test tells a slow pair from a hung one.
- **The DRMShare pages (then Hidden GEM) moved to their own repository**, with their history. Stubs stay at the old
  paths.

## 2026-11-24

- **Fork pin `25c929e`**: an opt-in driver key, off unless set.
- Two generations, RTX 2060 + RTX 3060 ([mixed-generations.md](docs/mixed-generations.md)), verified on one pair.
- vLLM on the Turing pair ([benchmarks/vllm](benchmarks/vllm/README.md)).

## 2026-11-23

- **The procedure verified twice**: on the original test rig, then on a fresh Ubuntu 26.04.1 install by a reader with
  only this repository. That run found two gaps, both fixed: `git` was missing in step 6, and the initramfs needed
  step 16a.
- The guide clones the user's fork of geforce-dynbar1-p2p, with the fixes on its `main`.
- The RTX 3080 pair, the Turing pair, two Tesla V100s and two P106-090s; the benchmarks; the security review of the fork.

## 2026-11-22

- The first run on the test rig: driver, build, trial load and integrity test
  ([test-rig session](docs/results/test-rig-session.md)).
