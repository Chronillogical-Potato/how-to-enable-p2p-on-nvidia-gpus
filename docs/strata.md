# Strata across several cards: our build of its engine, with P2P (experimental)

- **What you get:** Strata reads prompts 16 to 19 % faster across your cards and generates about 2 % faster. That was
  measured on three RTX 3090s with Qwen3.8-Flash-Next, against Strata's main on the same driver. The prompt gain comes
  from [NCCL](glossary.md#nccl) going through system RAM: it does not use P2P. P2P adds the generation gain, and with
  it prompts were 1.5 to 1.8 % slower. NCCL over P2P read prompts 9 to 10 % more slowly than through system RAM.
  Strata as released gains nothing from P2P by itself: it sends everything between the cards through system RAM.
- **Who it is for:** Strata users on Linux with two or more RTX 30 cards of one kind, running Qwen3.8-Flash-Next on
  Strata's split engine (`--split-engine on`), which needs the whole model in the cards' memory. Other models and the
  layer split do not use these changes.
- **What you need first:** CUDA Toolkit 13.5 ([procedure.md](procedure.md) step 5), the NCCL that step 15 builds, and
  Strata itself, installed the usual way and running. For the push between the cards, also P2P working (the procedure
  through step 16). The prompt gain was measured on the patched driver with NCCL going through system RAM; a machine
  on NVIDIA's stock driver was not measured.

The changes are two pull requests to Strata that are not merged yet:
[#7380](https://github.com/Niko1221/Strata/pull/7380) adds up the cards' parts of each prompt through
[NCCL](glossary.md#nccl), and [#7554](https://github.com/Niko1221/Strata/pull/7554) lets each card store its share of
each generated token straight into the other cards' memory, which needs P2P. Until Strata merges them, you run a build
of Strata's engine from [Cinderella-Man/Strata](https://github.com/Cinderella-Man/Strata), branch `nccl` (Strata's
main plus those changes), and Strata's own updates do not carry them. That branch is not updated any more: it stays
at the commit of step 2, which follows Strata's main of early December 2026.

## 1. Time Strata as it is

This is your "before". Strata's own benchmark sends the same fixed prompts every time:

```bash
strata bench run
```

Keep its result file. Run it with the model and settings you use every day, and change nothing between this run and
step 4.

## 2. Build the engine from the fork

```bash
git clone -b nccl https://github.com/Cinderella-Man/Strata.git ~/strata-p2p
cd ~/strata-p2p && git checkout c8441952
```

```bash
B=$PWD/build CUDA=/usr/local/cuda-13.5 ARCH=86 CARDS="<number of cards>" PEER=1 SRC=$PWD \
  bash tools/packaging/build_split_cuda.sh
```

`PEER=1` builds the push between the cards in; without it the build is Strata's default. Each card count takes about
17 minutes. Expected: the script ends without an error, and `build/` holds `strata-split-<number of cards>`.

## 3. Let Strata use it

Strata's launcher looks for the split engine in the folder of the engine your run config uses: first
`strata-split-<N>-sm<compute capability>`, then `strata-split-<N>`. Put your build there under the first name, so the
packaged one stays as it is (RTX 30 cards: `sm86`):

```bash
find ~ -name 'strata-split-*' -type f 2>/dev/null
```

```bash
cp ~/strata-p2p/build/strata-split-3 <that folder>/strata-split-3-sm86
```

(`3` for three cards, `2` for two.) Then start Strata with NCCL for the prompt and the path to the NCCL of step 15:

```bash
export FNX_PF_NCCL=1
export LD_LIBRARY_PATH=~/how-to-enable-p2p-on-nvidia-gpus/tools/nccl/build/lib
strata launch --split-engine on
```

Expected, in the engine's first lines:

```text
fnx: The prompt sums use NCCL (libnccl.so.2).
fnx: Peer push between the cards is on (all 6 directed pairs: ...)
```

(6 pairs for three cards, 2 for two.) If the second line says the cards cannot push into each other's memory, P2P is
not working: go back to [procedure.md](procedure.md) step 13's checks. The engine then runs through system RAM as
before.

- Leave `NCCL_P2P_LEVEL` unset for Strata. On the board measured, NCCL over P2P read prompts 9 to 10 % more slowly
  than NCCL's own choice through system RAM.
- Always pair the push with `FNX_PF_NCCL=1`. With Strata's own exchange for the prompt, turning P2P on made prompts 10
  to 12 % slower (not explained yet).
- Our runs started the engine directly, not through `strata launch`. If the launcher does not pass the two settings
  on, or does not pick the build up, the first lines above are missing: tell us in an issue.

## 4. Time it again, and check the answers

Run `strata bench run` again, with the same model and settings as step 1, and compare.

For the answers, run one greedy prompt twice with this build: once as it is, once with `FNX_PEER=0`. The two answers
must be the same, word for word: the push changes no number. Against Strata as released they are not: NCCL adds the
cards' parts in another order (as Strata's AMD path does), so a long answer parts from it after some tokens.

## Back to Strata as it was

Delete `strata-split-<N>-sm86` from the engine's folder and `unset FNX_PF_NCCL`. `FNX_PEER=0` keeps the build but turns
the push off.

## Results

Three RTX 3090 (24 GB; one at PCIe 4.0 x4 behind the X570 chipset, two at PCIe 4.0 x8 on CPU lanes), Ryzen 9 5900X,
Ubuntu 26.04, NVIDIA 615.71.09 with this guide's patched driver, NVIDIA's NCCL 2.32.7, Qwen3.8-Flash-Next IQ3_S from
an NVMe drive, CUDA 13.5, `strata-split-3` started directly, 128 tokens generated, two rounds, 2026-12-01.

| | Prompt 8K, tokens/s | Prompt 32K | Prompt 128K | One generation round |
|---|---|---|---|---|
| Strata's main (`8db8753d`), its own exchange | 2,691 | 2,751 | 2,676 | 14.87 ms |
| `nccl` (`c8441952`), NCCL through system RAM | 3,200 (+19 %) | 3,239 (+18 %) | 3,112 (+16 %) | 15.49 ms |
| `nccl`, NCCL through system RAM, the push on | measured 2026-11-30: prompts 1.5 to 1.8 % below the row above | | | 14.58 ms (-2 %) |

- **The push** makes each generation round about 6 % shorter than the same build without it, with the same tokens.
  Against Strata's main the rounds are 2 % shorter. Compare generation by the time of a round: tokens per second
  depend on how many drafted tokens are accepted, and NCCL's other order of adding changes that.
- **NCCL over P2P** (`NCCL_P2P_LEVEL=SYS`) read prompts at 2,905 to 2,914 tokens/s at 8K: slower than through system
  RAM on this board, where the third card sits behind the chipset.
- After 64K, 128K and 255K-token prompts the push still made rounds 5 to 6 % shorter (2026-11-30).

**Not tested:** two cards, other RTX 30 cards than the RTX 3090, Turing, other models, the layer split, and starting
the build through `strata launch`.
