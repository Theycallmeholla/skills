---
name: team-of-rivals
description: 'Run several LLM CLIs at once (claude -p, codex exec, agy -p for Antigravity, opencode) on the same task, make them critique each other anonymously, then judge the winner. Use for "team of rivals", "ask all the models", "get codex and agy to weigh in", "have them argue it out", "second/third opinion", "bake-off", "which model is right", or running the same prompt through multiple terminals in parallel. Modes: ask, review, build.'
---

# Team of Rivals

You are Lincoln. The rivals are other LLM CLIs running headless on the user's Mac. They each answer blind, then tear into each other's answers, then you judge. You do not vote-count. You check.

Runner: `scripts/rivals.py` in this skill's folder (stdlib Python 3.9+).
Define it at the top of each command, because shell state doesn't carry over (a function, since zsh won't split a `$R` variable):

```bash
rivals() { python3 "<this skill's folder>/scripts/rivals.py" "$@"; }
```

**Needs:** these CLIs installed and signed in on this machine, two or more for a real rivalry: `claude` (Claude Code), `codex`, `agy` (Antigravity), `opencode`. Plus git for build mode.

## Commands

| User says | Do |
|---|---|
| `/team-of-rivals doctor` | `rivals doctor --live` and report who's ready and who needs a login |
| `/team-of-rivals ask <question>` | Mode `ask`: a question, plan, decision, debug theory. Read-only. |
| `/team-of-rivals review [path]` | Mode `review`: audit code in a repo. Read-only. |
| `/team-of-rivals build <task>` | Mode `build`: each rival implements in its own git worktree, then they review each other's diffs |
| `/team-of-rivals` + anything else | Pick the mode that fits. Default `ask`. |

## The rivals

Default: `claude,codex,agy`. Add `opencode` if asked. Those four are the only supported rivals.

- Spec is `cli[:model]`. Same CLI twice is fine with different models: `agy:gemini-4-neon-high,agy:claude-opus-5-5-high`.
- `agy` can run Claude models. For a real rivalry, pin agy to a Gemini model unless the user asks otherwise. `agy models` lists them.
- `codex`: the runner prefers the CLI bundled with the Codex app (`~/.codex/packages/.../bin/codex`) when it's there, because Homebrew and npm copies are often stale; otherwise it uses the `codex` on PATH. Override with `RIVALS_CODEX_BIN`.
- If the user names the rivals ("agy only", "just codex and agy"), pass exactly those to `--rivals`. One rival is fine: it gives a single blind answer with no cross-exam.
- **Never drop or swap a rival on your own.** If a default rival, or one the user named, is missing or fails `doctor --live`, stop before the run, quote its real error, and ask. Being out of credits and being signed out need different fixes, so pass on the error, not a guess. Don't carry on with other work while they think it's running.

### The free fourth rival

`opencode` runs `opencode/deepseek-v4.1-flash-free` unless you name another model. Good for a fourth vendor's view at no cost, mostly when the default three share a blind spot or one is unavailable (ask first).

- It was picked because OpenCode states that its provider keeps nothing and doesn't train on it. **Several other free OpenCode models do use your prompts to improve the model**, including Big Pickle, which plain `opencode run` may choose. Check the Privacy section of https://opencode.ai/docs/zen/ before naming a different free one, and never send private work to one that collects data.
- Free models are offered for a limited time. If it's gone, say so and check `opencode models`; set `RIVALS_OPENCODE_MODEL` to change the default.

## What each rival is like

Seen across dozens of runs. The runner already adds the matching instructions to each rival's prompt (`HOUSE_RULES`, `CLI_NOTES` and `FAMILY_NOTES` in `rivals.py`), so don't repeat them in the task file. Use this after the reveal, not to guess who is who.

| Rival | Strong at | Watch for | What the runner tells it |
|---|---|---|---|
| `claude` | Finding the thing nobody asked about, checking sources | Slow in round 1, sometimes close to the time limit. Its own setup (output style, terse plugins) can leak into its writing, so those are off for its session | One complete final message, at most one subagent, don't lean on memory of the user |
| `codex` | Careful with evidence, says what is unproven | Can be thin or too cautious. No internet from its shell. Dies when its workspace is out of credits | Commit to one recommendation, use web search, cover every part |
| `agy` (Gemini) | Breadth, finds the most items | Longest answers, invented specifics, high confidence, gives way fastest in cross-exam. A tool that needs approval can end its run with no answer (the runner retries once) | Go narrow, check numbers or mark them unchecked, simple read-only commands, no MCP |
| `opencode` (free) | A different vendor's view | New here: only three test tasks so far, where it kept up but found nothing the others missed | Do the sums twice, quote the line it relies on |

Every rival must also mark key claims (checked) or (unchecked) and stay under about 1,500 words (`RIVALS_MAX_WORDS`).

## Workflow

1. **Check who's ready.** Run `rivals doctor --live` with a 5-minute Bash timeout (it can take 3 on a busy machine). If a rival you're about to use shows FAIL, stop and ask, as above.

2. **Write the task file.** The rivals don't see this conversation, so the file has to stand on its own:
   - the goal, the context they need (paths, stack, constraints, what was already tried), and what "done" looks like
   - **leave out your own opinion and any leading phrasing**, or you'll anchor them
   - no secrets, keys, or client PII: every rival sends the task to its own vendor (Anthropic, OpenAI, Google, opencode's provider)

   Save it to a temp file, e.g. `/tmp/rivals-task.md`.

3. **Run it.**
   ```bash
   rivals run --task-file /tmp/rivals-task.md --mode ask --rivals claude,codex,agy:gemini-4-neon-high --cwd <repo or .> --title "<short name>"
   ```
   - `--rounds 1` = blind answers only (just "-p everyone in parallel"). `2` (default) adds cross-exam. `3` adds a rebuttal round. Go above 2 only when they're still split.
   - Expect 2-4 min per round, and up to 10 when the machine is busy. In Claude Code, use Bash `run_in_background: true`, then poll `rivals status <run_dir>` (the run dir is printed in the `run dir:` log line). From a cloud or Cowork session the CLIs aren't on that machine: run it on the user's Mac through a connector that runs local commands (desktop-commander, if connected) with `nohup /usr/bin/python3 ... > /tmp/rivals.log 2>&1 &`, then poll with `sleep 100; tail /tmp/rivals.log`. Device calls time out at about 140s, so never sleep longer than that. With no such connector, say this skill has to run from Claude Code on the machine that has the CLIs, and stop.
   - `--timeout` is per rival per round (default 900s; don't go lower, because `agy` can need 10 minutes). A rival that fails or times out drops out, and the rest carry on.

4. **Judge blind.** Read only `<run_dir>/brief.md`. The experts are lettered at random (Expert A, B, C), so you don't know which one is you (claude -p). Leave the `.prompt.md` and log files and `manifest.json` alone until after the verdict, because they show who is who. If the brief opens with "Problems in this run", a rival dropped out or its answer looks cut off: put that at the top of the verdict with the real error. "Who moved" is each expert's concessions from the last round. Start there.
   - For every point where they disagree, **verify it yourself**: open the file, run the test, check the docs. Two against one isn't evidence.
   - "(checked)" is the rival's word, not proof. Check the claims your verdict rests on.
   - You may be the same model as one of the experts. If an answer reads like yours, that's a reason to check it harder, not to trust it.
   - Watch for claims nobody backed up, plus fake agreement (one copied another's mistake in round 2).
   - Build mode: inspect each `round1/<L>.diff` and run the tests in each worktree (`<run_dir>/wt/<L>`) before you pick a winner.

5. **Write the verdict** to `<run_dir>/verdict.md`, using letters only:

   ```
   **TL;DR:** one line, the answer.
   **Do this:** the one path you recommend (build: which branch ships).
   **They agreed on:** 1-3 bullets.
   **They split on:** each split, who was right, and how you checked (or "unverified").
   **Best catch:** the single most valuable thing one rival found that the others missed.
   **Scoreboard:** per letter: who held up, who folded, who made something up.
   ```
   Keep it short. One recommendation, not a menu.

6. **Then reveal.** Run `rivals reveal <run_dir> --best <letter>` with the letter of the best catch (two letters if shared, leave it off if nobody earned it). It prints who was who, adds that to `verdict.md`, and records the catch for `stats`. Send the user the verdict with the names filled in.

## Build mode

- Needs a git repo. Each rival gets branch `rivals/<run_id>/<L>` in its own worktree. The runner commits each rival's edits on its branch after round 1. Round 2 is read-only review of the diffs.
- Uncommitted changes in the user's repo are **not** copied into the worktrees. The runner warns about this. Tell the user before running if their tree is dirty.
- To adopt the winner, tell the user the command. Run it only when they say to:
  `git -C <repo> merge --squash rivals/<run_id>/<L>`
- Cleanup deletes the worktrees and branches, so ask first: `rivals clean <run_dir> --keep <L>`

## Other commands

- `rivals stats`: failures (with the real error), speed, answer length and best catches per model across every run. Read it before changing a model's instructions. The judge is Claude, so don't treat a high `best` count for `claude` as proof it's the better model.
- `rivals list`: recent runs (all stored in `~/.rivals/runs/`)
- Each run folder has `task.md`, `manifest.json` (identities, exit codes, timings), `round<N>/<L>.md` answers, `<L>.prompt.md` (exact prompt sent), `<L>.stderr.log`, and `brief.md`.

## Rules

- Never edit a rival's answer before judging. Quote it.
- If only one rival survives, say so plainly. That's a single opinion, not a rivalry.
- Don't re-run just to get a different answer you like better.
