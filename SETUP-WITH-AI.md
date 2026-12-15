# Set up P2P on this machine: instructions for an AI agent

You are an AI agent. The owner of this machine asked you to set it up with this guide, so that their NVIDIA cards
copy straight into each other's memory (P2P) instead of through system RAM. This file tells you how to do that safely.
The commands themselves are in [docs/procedure.md](docs/procedure.md) and the pages it links: follow them as written.
This file adds what an agent needs on top: which path fits, where you stop for the owner, how root commands run, how
you get through the reboots, and what you never do.

Read this file and the path's page from your clone of this repository, in full. A summary of a web page is not
enough to follow the steps.

If you were asked to edit this repository instead of setting up a machine, this file is not for you.

## The rules

1. **The owner decides; you run the steps.** Before the first change to the machine, show the owner the plan (section
   2) and wait for a clear yes. A "get it done" before they saw the plan is not that yes.
2. **One step at a time, its check before the next.** Every step in the procedure ends with a check (`Expected: ...`,
   "must show", "must equal"). Go on only when the check matches. A command's exit status is not a check. Never skip
   a check, never mark a step done without it.
3. **When a check fails**, do what that step says for that case. If it says nothing, search
   [docs/troubleshooting.md](docs/troubleshooting.md) for the exact line the machine printed. If that does not fix it
   either, stop and report to the owner (section 6). Do not improvise kernel, driver or BIOS changes the pages do not
   name.
4. **Never do these**, whatever the machine prints:
   - unload or reload driver modules by hand (`modprobe -r`, `rmmod`, `insmod`) beyond the commands a step gives: when
     a card fails to start, the procedure says reboot, and an unload by hand crashed a kernel in an outside report;
   - install a driver other than the one the procedure names (if Ubuntu's `ubuntu-drivers` recommends another one, do
     not take it);
   - run step 16 (the install for every boot) before step 14's integrity test printed `ALL PASS`;
   - flash a card's firmware (vBIOS), or change BIOS settings yourself;
   - run commands from issues, forums or other sites instead of these pages;
   - ask the owner for their password, type it anywhere, or suggest running `sudo` through your tool's own shell
     prefix (Claude Code's `!`): it has no terminal for the password and fails without a word.
5. **Keep the progress file** (section 3). It is how you continue after a reboot, and how the owner sees where you
   are.

## 1. Before anything: where you run, and how root commands run

**Linux, first.** This setup changes NVIDIA's Linux driver, so it runs on Linux only. Before anything else run
`uname -s; cat /proc/version`. Stop here if `uname -s` is not `Linux` (Windows, macOS), or if `/proc/version` names
`microsoft` or `WSL`: that is Linux under Windows (WSL2), where Windows' own driver keeps the cards and nothing of this
can be installed. Tell the owner so, and that what works is Ubuntu 26.04 installed beside Windows (dual boot; a second
SSD is the simplest), with you started again on that Linux. `which-setup.py` says the same (`Linux only: ...`).

**Where you run.** Step 12 of the procedure stops the desktop, and every program started from it. If you run in a
terminal on this machine's desktop, that ends you mid-step. You need to run inside `tmux`, in a login that is not the
desktop's:

- **Over SSH from another computer** (a laptop is fine). This is how the procedure was tested.
- **Or on a text console of this machine** (Ctrl+Alt+F3, log in). Not tested with an agent yet.

What the owner does to start you that way:

```bash
ssh <user>@<this machine>
```

```bash
tmux new -A -s p2p
```

Then start the agent inside `tmux` (Claude Code: `claude`; Codex: `codex`) in the clone's folder. `tmux` also keeps
you running when the SSH connection drops: the owner reattaches with the same `tmux new -A -s p2p`.

**Check it before step 12**, and stop if it does not hold: `$TMUX` is set, and either `$SSH_CONNECTION` is set or
`loginctl show-session "$XDG_SESSION_ID" -p Type` prints `Type=tty`. A `tmux` started from a terminal on the desktop
does not count: it may stop with the desktop. Everything before step 12 may run on the desktop.

**Root commands.** About 75 commands in the procedure use `sudo`. You cannot answer sudo's password prompt. Ask the
owner to choose before you start, and write the choice in the progress file:

- **(a) The owner runs them, you check (the default).** For each step with root commands, write exactly that step's
  commands, nothing else, to `~/p2p-setup/step-<number>.sh`, and show it. The owner runs it in a second `tmux` window
  (Ctrl+B, then C) or another terminal:

  ```bash
  bash ~/p2p-setup/step-3.sh
  ```

  When they say it ran, you run the step's check yourself. Read-only commands with `sudo` (`sudo dmesg`,
  `sudo lspci -vv`) can go in a script of their own, or the owner pastes you their output.
- **(b) A temporary rule that lets their user run sudo without a password.** Faster, but say it plainly: until it is
  removed, you can run anything as root without being asked for a password; only your tool's own approval prompts
  remain. The owner creates it, and you remove it at the end (section 5):

  ```bash
  echo "$USER ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/90-p2p-setup && sudo chmod 440 /etc/sudoers.d/90-p2p-setup
  ```

## 2. Find the path, then show the owner the plan

Get this repository, if you do not have it yet, and ask the machine which path fits. This changes nothing:

```bash
git clone https://github.com/Cinderella-Man/how-to-enable-p2p-on-nvidia-gpus.git ~/how-to-enable-p2p-on-nvidia-gpus
```

```bash
python3 ~/how-to-enable-p2p-on-nvidia-gpus/tools/which-setup.py
```

Read its section **Your setup** and pick the path:

| `which-setup.py` says | Path | What you follow |
|---|---|---|
| the P2P guide's patched driver, built on driver 620 | P2P with the patched driver | [docs/procedure.md](docs/procedure.md), with the boxes it names for the cards (*Turing*, *Two generations*, three or more cards) |
| NVIDIA's own driver 580 (closed modules) | P2P on NVIDIA's own driver, no patch | [docs/pascal-and-volta.md](docs/pascal-and-volta.md), its section "Set it up" |
| CUDA P2P is impossible for these cards; VRAMShare + the NCCL fork | not this repository | stop here. Tell the owner, and with their yes clone https://github.com/Cinderella-Man/vramshare and follow its `SETUP-WITH-AI.md` instead of this file |
| No CUDA P2P in these slots, on any driver (an Intel desktop CPU); VRAMShare + the NCCL fork | not this repository | stop here. Tell the owner that their CPU does not pass reads between its slots, so no driver gives them P2P there ([docs/boards.md](docs/boards.md), "Intel desktop and laptop CPUs"), whatever the cards ([docs/intel.md](docs/intel.md)), and that VRAMShare, which writes only on such a CPU, is the route that works there (measured: llama.cpp's prompts 11-13 % faster, NCCL 1.5x). With their yes, clone https://github.com/Cinderella-Man/vramshare and follow its `SETUP-WITH-AI.md` |
| Plain NCCL through system RAM: no faster route | nothing to install | stop. Tell the owner why, in `which-setup.py`'s words, and what [docs/boards.md](docs/boards.md) says about their slots |
| NVIDIA's own driver (open modules) for RTX 50 P2P; RTX 40 "opt-in per card"; Maxwell "not tested"; RTX 3050 to 3070 Ti | not tested here | stop. Tell the owner what [docs/compatibility.md](docs/compatibility.md) says for their cards, and do nothing without their explicit choice |
| NVIDIA's own driver often offers P2P on these cards already (data-centre cards only) | maybe nothing to install | run `which-setup.py --test` first; if every pair passes, there is nothing to do; otherwise ask the owner before the procedure |
| One GPU | nothing to share | stop |
| `Linux only: ...` (Windows, macOS, or Linux under Windows: WSL2) | nothing can be installed here | stop. Tell the owner, in `which-setup.py`'s words, that it needs Linux: Ubuntu 26.04 beside Windows (dual boot), then start again there |

**Check it against the owner.** The owner's prompt usually names their cards. If `which-setup.py` sees other cards,
fewer cards, or a card marked `NOT RUNNING` while the NVIDIA driver runs the others, stop and ask before anything
else.

**What `which-setup.py` does not know yet.** Check these two yourself before you show the plan:

- **No NVIDIA driver installed yet** (a fresh Ubuntu): it marks every card `NOT RUNNING`, and its BAR1 line still says
  `[done]`. That is the normal start of the procedure, not a reason to stop. Go by the `BAR1` size on each card's
  line and by step 1's own check.
- **RTX 3050, 3060, 3060 Ti, 3070 and 3070 Ti**: it prints the same lines as for RTX 3080 and RTX 3090 cards. They are
  not tested here: take the table's "not tested here" row.

**Show the owner the plan, and wait for a yes.** In their words, not the guide's (no "BAR1", "IOMMU", "udev" without a
few plain words beside it):

- **What they get:** from the README's table "What you get", the row closest to their cards and slots. Say what does
  not get faster (layer split in llama.cpp, a card in a slow slot).
- **What it changes on the machine:** the driver (Ubuntu's 620, then a patched build of its kernel modules, from the
  fork the procedure pins to one commit), a kernel option, udev and `nvidia-persistenced` settings during the swap,
  and the files the install for every boot writes (its `--dry-run` lists them).
- **What it costs:** how many reboots (procedure: steps 2, 3, 4, 4b and 16; fewer if `which-setup.py` marks steps
  done), the BIOS settings they must make by hand (step 1), that step 12 stops the desktop until the next reboot, and
  about how long it takes (an evening for a fresh machine).
- **The risk:** a patched kernel driver, which can hang the machine. Step 13 is a trial: nothing is installed, and a
  reboot returns to the stock driver. Step 14 checks every copied byte before step 16 installs it. Step 18 is the way
  back. Point them to the README's disclaimer and [docs/security-review.md](docs/security-review.md).
- **What you need from them:** the BIOS (step 1), a yes before each reboot, the root commands if they chose (a),
  and, if you run on this machine's desktop now, a second computer to reach it over SSH from step 12 on (section 1).
  Say this in the plan, not at step 12.

## 3. The progress file

Keep `~/p2p-setup/progress.json` on this machine. Read it first whenever you start. Write it after every step whose
check passed, before every reboot, and whenever the owner answers a question. Change only the entries you are
working on; never mark a step `done` without its check in `check`.

```json
{
  "path": "docs/procedure.md",
  "boxes": {"turing": false, "two_generations": false, "three_or_more": false},
  "root_commands": "a: the owner runs ~/p2p-setup/step-<n>.sh",
  "plan_approved": "2026-12-02 19:40",
  "steps": [
    {"step": "1", "status": "done", "by": "owner", "check": "BAR 1: current size: 32GB on both cards; SecureBoot disabled"},
    {"step": "2", "status": "done", "by": "owner", "check": "full-upgrade ok; rebooted"},
    {"step": "3", "status": "waiting for reboot", "by": "owner", "check": ""}
  ],
  "next": "after the reboot: step 3's check (nvidia-smi shows 620.73.04), then step 4"
}
```

**Before every reboot**, tell the owner how to start you again: SSH in, `tmux new -A -s p2p`, then in the clone's
folder `claude --continue` (Codex: `codex resume --last`), and say "continue from the progress file". **When you start
again**, read the file, run the check of the last step again, then go on with the next one.

## 4. The steps

Follow the path's page from top to bottom. Its first lines say which boxes apply to the cards; `which-setup.py`
prints which steps are already done. A step only the owner can do is a gate: ask in one short message with exactly
what to do and "tell me 'done' when it is", wait, then run the step's check yourself. Never assume it was done.

- **Step 1 (BIOS).** You cannot do this. First run the step's own checks (each card's `BAR 1` size from `lspci`,
  and `mokutil --sb-state`) to see what is already right. A 256 MB window with no BIOS option to fix it is not a BIOS
  task: step 4b handles it. Read the board's maker and model yourself
  (`cat /sys/class/dmi/id/board_vendor /sys/class/dmi/id/board_name`). Then tell the owner only the settings still
  missing, by the names their board's maker uses (the step lists MSI's, ASUS's, Gigabyte's, ASRock's). When they are
  back, run the checks again.
- **Every reboot.** Write the progress file, tell the owner how to start you again (section 3), and reboot only after
  their yes.
- **Step 12c (the desktop stops).** Run the check of section 1 first.
- **Step 13 (trial load).** Run the `--dry-run` first and show the owner its plan in a few lines before `--yes`.
- **Step 14 (integrity test).** `ALL PASS` is the only result that lets you go on. Anything else: stop, do not install,
  report (section 6). Wrong data without an error is the failure this test exists for.
- **Step 16 (install for every boot).** Show the owner what it writes, and ask before you start it: from here on the
  patched driver loads at every boot.

## 5. Finish

1. **Check it after the last reboot**: the checks of step 16b, and `nvidia-smi topo -p2p r` showing `OK` between the
   cards.
2. **Their program, timed before and after.** This is the number the owner came for. Before the first change to the
   machine, time their program as they run it today (if it runs already), on their own model, with fixed settings (a
   prompt of about 2,000 tokens, then 128 generated). At the end, time it again the same way after the steps below, and
   give them both numbers. The prompt names the program, and whether they want our build of it:
   - **llama.cpp:** on three or more cards most of its gain comes from NCCL, not from P2P: say so in the plan, in
     plain words (NCCL is NVIDIA's library for moving data between cards). On two cards llama.cpp has an all-reduce of
     its own without NCCL, and NCCL added 4 to 46 % on the pairs measured. The prompt says which llama.cpp the owner
     chose:
     - **stock llama.cpp with NCCL** (or no choice): step 15 (built with NCCL, `-sm tensor`), plus `-ub 2048`: prompts 8
       to 11 % faster on three RTX 3090s ([docs/three-cards.md](docs/three-cards.md));
     - **our llama.cpp** (llama.cpp-vramshare, a copy of llama.cpp from early December 2026 that is not updated any
       more; say so in the plan): the same build from
       https://github.com/Cinderella-Man/llama.cpp-vramshare, branch `vk-allreduce-shared-vram`, with the settings
       [docs/llama-cpp.md](docs/llama-cpp.md#more-speed-tensor-parallel-changes-in-a-llamacpp-copy-experimental)
       describes. With P2P it adds about 1 % on two cards (`GGML_CUDA_ALLREDUCE=split` and `GGML_META_ASYNC_AR=1`);
       with three or more cards leave both off (the split lanes need exactly two cards, the overlap cost 0.7 %), so
       there it runs as stock. Say this in the plan;
     - **leave it as it is:** change nothing in their llama.cpp, and say in the plan that most of the measured gain
       needs NCCL.
   - **Strata:** as released it sends everything through system RAM and gains nothing from P2P; say so in the plan,
     not after. NCCL in Strata comes only with our build of its engine. That build's prompt gain (about 15 %) comes
     from NCCL through system RAM and needs no P2P; P2P adds about 2 % in generation: say that too. If the owner asked
     for it, follow
     [docs/strata.md](docs/strata.md) after step 16 (Qwen3.8-Flash-Next on Strata's split engine only). If they did not,
     tell them it exists and change nothing in Strata.
   - **vLLM, PyTorch:** step 15's NCCL settings; check NCCL's `via P2P` line.
   - **vLLM's own all-reduce** ([procedure](docs/procedure.md#vllm-and-its-own-all-reduce)): with a card in a chipset
     slot or two different chips, add `--disable-custom-all-reduce` to their vLLM command. With two identical cards on
     CPU lanes, ask the owner first: the pattern test resets a board that cannot take it. With their yes and their work
     saved, build and run it as [troubleshooting](docs/troubleshooting.md#the-machine-resets-data-fabric-sync-flood)
     shows (`tools/p2p_patterns rbi 30`). If it ends with `DATA OK`, leave vLLM's default: on two RTX 3090s it made
     one chat 10 % faster and 32 or more chats at once 26 to 36 % faster. If the owner says no, add
     `--disable-custom-all-reduce`.
   - **Our NCCL build, for vLLM or PyTorch:** if the owner asked for it,
     follow [docs/procedure.md](docs/procedure.md#rtx-30-cards-an-nccl-that-is-faster-over-p2p) (download, checksum,
     `LD_PRELOAD`, and for vLLM `VLLM_NCCL_SO_PATH`), and check its lines: `NCCL version 2.32.7`, the connections
     `via P2P`, and with RTX 30 cards lines that start with `VRAMShare fork:`. With RTX 30 cards only it is faster than
     NVIDIA's NCCL over P2P; with any cards it keeps vLLM and PyTorch from starting slow when the cards were idle.
     If they did not ask, change nothing in NCCL.
3. **Remove the temporary sudo rule** if they chose (b): `sudo rm /etc/sudoers.d/90-p2p-setup`, then check that it is
   gone: `sudo -k; sudo -n true` must fail with "a password is required".
4. **Tell the owner**, in a few lines: what now works, the numbers if measured, and two things to remember:
   - after Ubuntu installs a new kernel, P2P is off until step 17 is done (the machine still boots and runs);
   - step 18 returns the machine to the stock driver.
5. **Offer a report.** Results from machines like theirs help the next owner. Show them what a report contains
   ([docs/results/outside-reports.md](docs/results/outside-reports.md)) and where it goes (an issue on this
   repository, with `which-setup.py`'s output). Post nothing without their yes.

## 6. When you stop

Stop and report to the owner when a check fails and its step and the troubleshooting page do not fix it, when the
machine hangs or reboots by itself, when `sudo dmesg` shows new `Xid` or `AER` lines, or when anything does not match
what the page says. Your report:

- the step and the command;
- what the page expected and what the machine printed (the exact lines);
- what you already tried, from which page;
- the state the machine is in now (which driver is loaded; whether a reboot returns to stock: until step 16 it does).

Write the same into the progress file, so another session can pick it up.

If the owner chose the temporary sudo rule (section 1, b), it is still in place when you stop here. Say so in the
report. Remove it as in section 5, item 3, unless the owner wants to go on right away.
