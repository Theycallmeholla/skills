#!/usr/bin/env python3
"""team-of-rivals runner.

Fan one task out to several LLM CLIs at once (each in its own headless
"-p" style session), then make them cross-examine each other's answers
anonymously. Stdlib only, Python 3.9+, macOS/Linux.

  rivals.py doctor [--live]
  rivals.py run (--task "..." | --task-file F) [--mode ask|review|build]
                [--rivals claude,codex,agy] [--rounds 2] [--cwd DIR]
                [--timeout 900]
  rivals.py status RUN_DIR
  rivals.py reveal RUN_DIR [--best B]
  rivals.py stats                (how each model has done across all runs)
  rivals.py clean RUN_DIR        (build mode: removes worktrees + branches)
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import re
import shutil
import signal
import statistics
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

HOME = Path.home()
RIVALS_HOME = Path(os.environ.get("RIVALS_HOME", str(HOME / ".rivals")))
RUNS = RIVALS_HOME / "runs"
DEFAULT_RIVALS = os.environ.get("RIVALS_DEFAULT", "claude,codex,agy")
SUPPORTED = ["claude", "codex", "agy", "opencode"]
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
LETTERS = "ABCDEFGHIJKLMNOP"
MAX_WORDS = int(os.environ.get("RIVALS_MAX_WORDS", "1500"))
MAX_PEER_CHARS = int(os.environ.get("RIVALS_MAX_PEER_CHARS", "40000"))

# Plain `opencode` would use whatever that CLI defaults to, which can be a free model that trains on
# your prompts. Name one whose provider states zero retention and no training instead.
OPENCODE_MODEL = os.environ.get("RIVALS_OPENCODE_MODEL", "opencode/deepseek-v4.1-flash-free")

# The claude rival inherits the user's own Claude Code setup. A personal output style or a terse-mode
# plugin leaks into its answer and can give away which expert it is, so those are off for its session only.
# Hooks, CLAUDE.md and MCP servers stay on.
CLAUDE_SETTINGS = os.environ.get(
    "RIVALS_CLAUDE_SETTINGS", '{"outputStyle":"default","enabledPlugins":{"caveman@caveman":false}}')

AUTH_HINTS = {
    "claude": "run `claude` once and log in",
    "codex": "run `codex login` (or open the Codex app); set RIVALS_CODEX_BIN if the wrong codex is found",
    "agy": "run `agy` once and sign in",
    "opencode": "run `opencode auth login` or pass a model with opencode:provider/model",
}


# ---------------------------------------------------------------- binaries

def _extra_paths():
    paths = [HOME / ".local/bin", Path("/opt/homebrew/bin"), Path("/usr/local/bin"),
             HOME / ".bun/bin", HOME / ".npm-global/bin"]
    paths += [Path(p) for p in sorted(glob.glob(str(HOME / ".nvm/versions/node/*/bin")), reverse=True)]
    return paths


def _release_key(path):
    m = re.search(r"releases/(\d+)\.(\d+)\.(\d+)", path)
    return tuple(int(x) for x in m.groups()) if m else (0, 0, 0)


def find_bin(cli):
    env = os.environ.get("RIVALS_%s_BIN" % cli.upper().replace("-", "_"))
    if env:
        return env
    cands = []
    if cli == "codex":
        # The Codex app ships a current CLI; Homebrew/npm copies are often stale or broken.
        cands += sorted(glob.glob(str(HOME / ".codex/packages/app-server-daemon/releases/*/bin/codex")),
                        key=_release_key, reverse=True)
    w = shutil.which(cli)
    if w:
        cands.append(w)
    cands += [str(d / cli) for d in _extra_paths()]
    for c in cands:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def child_env(binpath):
    env = dict(os.environ)
    parts = [os.path.dirname(binpath)] + [str(p) for p in _extra_paths()] + env.get("PATH", "").split(":")
    seen, out = set(), []
    for p in parts:
        if p and p not in seen:
            seen.add(p)
            out.append(p)
    env["PATH"] = ":".join(out)
    env.setdefault("NO_COLOR", "1")
    env.setdefault("TERM", "dumb")
    return env


# ---------------------------------------------------------------- adapters

def build_cmd(cli, binp, model, prompt, write, last_file):
    """Return argv for one headless turn. write=False keeps the rival read-only."""
    if cli == "claude":
        cmd = [binp, "-p", prompt, "--output-format", "stream-json", "--verbose"]
        if CLAUDE_SETTINGS:
            cmd += ["--settings", CLAUDE_SETTINGS]
        if write:
            cmd += ["--permission-mode", "acceptEdits"]
        else:
            cmd += ["--disallowedTools", "Edit,Write,NotebookEdit"]
        if model:
            cmd += ["--model", model]
    elif cli == "codex":
        cmd = [binp, "exec", "--skip-git-repo-check",
               "-s", "workspace-write" if write else "read-only",
               "--output-last-message", last_file]
        if model:
            cmd += ["-m", model]
        cmd.append(prompt)
    elif cli == "agy":
        cmd = [binp, "-p", prompt, "--disable-slash-commands"]
        if write:
            cmd += ["--mode", "accept-edits"]
        if model:
            cmd += ["--model", model]
    elif cli == "opencode":
        cmd = [binp, "run"]
        if not write:
            cmd += ["--agent", "plan"]
        if model:
            cmd += ["-m", model]
        cmd.append(prompt)
    else:
        raise SystemExit("unsupported rival: %s (supported: %s)" % (cli, ", ".join(SUPPORTED)))
    return cmd


def clean_output(cli, text):
    text = ANSI.sub("", text).replace("\r", "")
    lines = text.split("\n")
    if cli == "opencode":
        # drop the "> build · model" banner opencode prints first
        while lines and (not lines[0].strip() or lines[0].lstrip().startswith(">")):
            lines.pop(0)
    return "\n".join(lines).strip()


def parse_claude(raw):
    """Read a stream-json run. Returns (answer, model, is_error)."""
    texts, final, model, is_error = [], "", None, False
    for line in raw.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        if d.get("type") == "system" and d.get("subtype") == "init":
            model = d.get("model")
        elif d.get("type") == "assistant" and not d.get("parent_tool_use_id"):
            for b in (d.get("message") or {}).get("content") or []:
                if isinstance(b, dict) and b.get("type") == "text":
                    texts.append(b.get("text", ""))
        elif d.get("type") == "result":
            final, is_error = d.get("result") or "", bool(d.get("is_error"))
    # The final message is normally the whole answer. When a turn is cut off, the real answer sits in an
    # earlier message and the final one is only a short apology, so hand back everything it wrote.
    if not is_error and sum(len(t) for t in texts) > 2 * max(len(final), 1):
        final = "\n\n".join(texts)
    return final.strip(), model, is_error


def model_used(rival, stdout, stderr):
    """The model that really answered, where the CLI prints it."""
    pat = {"codex": r"^model: *(\S+)", "opencode": r"^> \S+ · (\S+)"}.get(rival.cli)
    m = re.search(pat, ANSI.sub("", stderr) + "\n" + ANSI.sub("", stdout), re.M) if pat else None
    return m.group(1) if m else rival.model


def real_error(text):
    """The CLI's own error lines, else the last few lines it printed."""
    lines = [l.strip() for l in ANSI.sub("", text).splitlines() if l.strip()]
    errs = [l for l in lines if re.match(r"(error|fatal|jetski)\b", l, re.I)]
    if errs and errs[-1].endswith("{"):  # opencode prints its errors as a JSON block
        msg = re.findall(r'"message": *"([^"]+)"', "\n".join(lines))
        return ("Error: " + msg[-1])[-800:] if msg else "\n".join(lines[-8:])[-800:]
    return "\n".join(list(dict.fromkeys(errs))[-2:] if errs else lines[-4:])[-800:]


def hint_for(cli, error):
    """Advice that matches the error. A login hint on a billing error sends people the wrong way."""
    if "auto-denied" in error:
        return "it asked for a tool nobody can approve in headless mode"
    if re.search(r"credit|quota|(usage|rate).?limit|billing|\b429\b", error, re.I):
        return "out of credits or over a limit; logging in again will not help"
    if re.search(r"log.?in|sign.?in|unauthori[sz]ed|authenticat|credentials|api key|\b401\b", error, re.I):
        return AUTH_HINTS.get(cli, "")
    if cli == "opencode":
        return "check the model still exists: `opencode models` (free ones come and go)"
    return ""


# ---------------------------------------------------------------- running

class Rival(object):
    def __init__(self, spec):
        cli, _, model = spec.strip().partition(":")
        self.cli = cli.strip()
        self.model = model.strip() or (OPENCODE_MODEL if self.cli == "opencode" else None)
        self.label = self.cli + (":" + self.model if self.model else "")
        self.letter = None
        self.bin = None
        self.cwd = None          # per-rival cwd (worktree in build mode)
        self.latest = ""         # latest answer text
        self.alive = True


def run_one(rival, prompt, write, out_dir, tag, timeout):
    out_dir.mkdir(parents=True, exist_ok=True)
    base = out_dir / rival.letter
    last_file = str(base) + ".last.txt"
    cmd = build_cmd(rival.cli, rival.bin, rival.model, prompt, write, last_file)
    t0 = time.time()
    with open(str(base) + ".stdout.log", "w") as so, open(str(base) + ".stderr.log", "w") as se:
        try:
            p = subprocess.Popen(cmd, cwd=rival.cwd, stdin=subprocess.DEVNULL, stdout=so, stderr=se,
                                 env=child_env(rival.bin), start_new_session=True)
        except OSError as e:
            return {"ok": False, "error": "could not start: %s" % e, "secs": 0}
        try:
            code = p.wait(timeout=timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            timed_out = True
            try:
                os.killpg(p.pid, signal.SIGTERM)
                time.sleep(3)
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                pass
            code = -9
    secs = round(time.time() - t0, 1)
    raw = Path(str(base) + ".stdout.log").read_text(errors="replace")
    err = Path(str(base) + ".stderr.log").read_text(errors="replace")
    model, is_error = model_used(rival, raw, err), False
    if rival.cli == "claude":
        answer, claude_model, is_error = parse_claude(raw)
        model = claude_model or model
    elif rival.cli == "codex" and os.path.exists(last_file):
        answer = Path(last_file).read_text(errors="replace").strip()
    else:
        answer = clean_output(rival.cli, raw)
    ok = code == 0 and bool(answer) and not timed_out and not is_error
    if ok:
        (out_dir / (rival.letter + ".md")).write_text(answer + "\n")
    res = {"ok": ok, "exit": code, "secs": secs, "timed_out": timed_out, "chars": len(answer), "model": model}
    if not ok:
        res["error"] = answer[-800:] if is_error and answer else real_error(err[-3000:] or raw[-3000:])
        res["hint"] = "timed out after %ss" % timeout if timed_out else hint_for(rival.cli, res["error"])
    return res


def run_with_retry(rival, prompt, write, out_dir, tag, timeout):
    """One more try when a rival died only because it reached for a tool nobody could approve."""
    res = run_one(rival, prompt, write, out_dir, tag, timeout)
    if res["ok"] or "auto-denied" not in res.get("error", ""):
        return res
    for ext in (".stdout.log", ".stderr.log"):
        f = out_dir / (rival.letter + ext)
        f.replace(out_dir / (rival.letter + ".try1" + ext))
    log("  Expert %s asked for a tool that needs approval; retrying once" % rival.letter)
    again = run_one(rival, DENIED_RETRY.format(error=res["error"]) + prompt, write, out_dir, tag, timeout)
    again["retried"] = res["error"]
    return again


# ---------------------------------------------------------------- prompts

MODE_NOTES = {
    "ask": ("Working directory: {cwd}. You may read files there if the task needs it. "
            "Do NOT modify, create, or delete any files."),
    "review": ("You are reviewing the code in {cwd}. Read whatever you need (files, git log, git diff). "
               "Do NOT modify, create, or delete any files. Give each finding a severity "
               "(critical/high/medium/low) and a file:line reference."),
    "build": ("You are working in your own private git worktree at {cwd} (a throwaway copy of the repo). "
              "Implement the task by editing files there directly. Do not commit, push, or touch anything "
              "outside this directory. When done, summarize what you changed, why, and how you verified it."),
}

HOUSE_RULES = """House rules for every expert:
- Open with your answer, then the reasons.
- After each claim your answer depends on, write (checked: what you opened, ran or read) or (unchecked). \
"Checked" means you looked at it during this task, not that you remember it.
- Never invent a number, name, flag, quote or source. If you need an estimate, call it an estimate and show the arithmetic.
- Confidence covers the whole answer. If anything it depends on is unchecked, it is not high.
- Stay under about {words} words unless the task asks for a different length. Cut side points before you cut evidence.
- Use plain, complete sentences and ignore any personal output style or terse mode you were given. \
Do not say which model or company you are.
{notes}"""

# What each CLI can and cannot do when nobody is there to approve things.
CLI_NOTES = {
    "claude": "Put the whole answer in one final message; anything you write before a tool call may be lost. "
              "Use at most one subagent, and leave time to finish inside {minutes} minutes.",
    "codex": "Your shell has no internet access here. Use your built-in web search tool for anything outside this folder.",
    "agy": "Nobody can approve a tool here, and one that needs approval can end your run with no answer. Prefer your built-in "
           "file reading, file search and web tools{edit}, keep shell commands to simple read-only ones, and skip MCP tools. "
           "If something cannot be checked that way, mark it unchecked and carry on.",
    "opencode": "Nobody can approve a tool here. If one is refused, mark that point unchecked and carry on.",
}

# Habits seen across past runs, by model family rather than CLI (agy can run Claude).
FAMILY_NOTES = {
    "gemini": "Go narrow before broad: a few points you checked beat a long list. Before you write a percentage, price, date, "
              "setting or legal rule, find it or mark it unchecked. In cross-exam, keep a position you have evidence for.",
    "gpt": "Commit to one recommendation even when the evidence is incomplete, and say what would change it. Look up outside "
           "facts instead of leaving them open. Check that the answer covers every part of the task before you finish.",
    "claude": "Do not lean on what you remember about this user or project; use what the task and the files say. "
              "When you change one part of a plan, recheck the parts that depended on it.",
    "open": "Do the arithmetic step by step and check it once more. Quote the exact line or number you rely on.",
}

DENIED_RETRY = """Your last attempt ended with no answer because you called a tool that needs approval, and nobody can approve it:
{error}
Do not call that tool again. Answer with what you can read and search.

"""


def family(rival):
    name = (rival.model or "").lower()
    for key, fam in (("claude", "claude"), ("gemini", "gemini"), ("gpt", "gpt")):
        if key in name:
            return fam
    return {"claude": "claude", "codex": "gpt", "agy": "gemini"}.get(rival.cli, "open")


def house_rules(rival, write, timeout):
    cli = CLI_NOTES[rival.cli].format(minutes=max(1, int(timeout * 0.8) // 60),
                                      edit=" and your built-in file editing" if write else "")
    return HOUSE_RULES.format(words=MAX_WORDS, notes="- %s\n- %s" % (cli, FAMILY_NOTES[family(rival)]))


ROUND1 = """You are one of several independent experts given the same task. You cannot see the others' work yet. \
Afterwards you will all critique each other, so be specific and stand behind your reasoning.

{mode_note}

{rules}

=== TASK ===
{task}
=== END TASK ===

Do the task completely. End with two short sections:
## Key assumptions
## Confidence
(high / medium / low, and the one thing most likely to prove you wrong)
"""

ROUNDN = """You are expert "You" on a panel of {n} experts who all did the same task independently. \
Below are the task, your latest answer, and the other experts' latest answers (anonymized as Expert A, B, ...).

{mode_note}

{rules}

=== TASK ===
{task}
=== END TASK ===

=== YOUR LATEST ANSWER ===
{mine}
=== END YOUR ANSWER ===

{peers}

Respond in exactly these sections:
## Critiques
For each other expert: what they got right that you missed, and what is wrong, risky, or unsupported (quote them briefly). \
If an answer is solid, say so plainly. Do not invent disagreement to look tough.
## What I changed
What you now concede, and what you still hold and why. Change your mind only for a real reason, never just to agree.
## Final answer
Your complete revised answer, standalone: a reader should be able to read only this section.
{extra}"""

BUILD_REVIEW_NOTE = ("This round is read-only: do NOT edit files. Judge each implementation as code: correctness, "
                     "scope creep, tests, risk. In Final answer, name which implementation should ship (it can be "
                     "yours), and list anything worth borrowing from the others.")


def trunc(text, limit=MAX_PEER_CHARS):
    if len(text) <= limit:
        return text
    # Cut the middle: in later rounds the final answer sits at the end.
    head = limit * 2 // 5
    return "%s\n\n[... %d chars cut from the middle ...]\n\n%s" % (
        text[:head], len(text) - limit, text[-(limit - head):])


def peer_block(rivals, me):
    parts = []
    for r in rivals:
        if r is me or not r.alive:
            continue
        parts.append("=== EXPERT %s ===\n%s\n=== END EXPERT %s ===" % (r.letter, trunc(r.latest), r.letter))
    return "\n\n".join(parts)


# ---------------------------------------------------------------- git (build mode)

def git(args, cwd, check=True):
    p = subprocess.run(["git"] + args, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and p.returncode != 0:
        raise SystemExit("git %s failed: %s" % (" ".join(args), p.stderr.strip()))
    return p.stdout


def snapshot_worktree(wt, letter, run_id):
    """Commit the rival's edits on its throwaway branch and return the diff vs base."""
    git(["add", "-A"], wt)
    diff = git(["diff", "--cached", "HEAD"], wt)
    stat = git(["diff", "--cached", "--stat", "HEAD"], wt)
    git(["-c", "user.name=team-of-rivals", "-c", "user.email=rivals@localhost", "commit", "-q",
         "--no-verify", "--allow-empty", "-m", "rivals %s: expert %s" % (run_id, letter)], wt, check=False)
    return diff, stat


# ---------------------------------------------------------------- state

WRITE_LOCK = threading.Lock()


def write_json(path, data):
    tmp = str(path) + ".tmp"
    with WRITE_LOCK:  # rivals that finish at the same moment share status.json
        with open(tmp, "w") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, str(path))


def log(msg):
    print("[rivals %s] %s" % (datetime.now().strftime("%H:%M:%S"), msg), flush=True)


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40] or "task"


# ---------------------------------------------------------------- commands

def cmd_run(a):
    if a.task_file:
        task = Path(a.task_file).expanduser().read_text()
    elif a.task:
        task = a.task
    elif not sys.stdin.isatty():
        task = sys.stdin.read()
    else:
        raise SystemExit("give --task, --task-file, or pipe the task on stdin")
    task = task.strip()
    if not task:
        raise SystemExit("task is empty")
    cwd = str(Path(a.cwd).expanduser().resolve())

    rivals, seen = [], set()
    for spec in a.rivals.split(","):
        if not spec.strip():
            continue
        r = Rival(spec)
        if r.cli not in SUPPORTED:
            raise SystemExit("unsupported rival '%s' (supported: %s)" % (r.cli, ", ".join(SUPPORTED)))
        if r.label in seen:
            continue
        seen.add(r.label)
        r.bin = find_bin(r.cli)
        if not r.bin:
            log("skipping %s: CLI not found" % r.label)
            continue
        rivals.append(r)
    if not rivals:
        raise SystemExit("no usable rivals")
    if len(rivals) < 2:
        log("only one rival available; you will get an answer but no rivalry")

    letters = list(LETTERS[:len(rivals)])
    random.shuffle(letters)  # so position/letter never leaks which model is which
    for r, l in zip(rivals, letters):
        r.letter = l
    rivals.sort(key=lambda r: r.letter)

    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + slugify(a.title or task.splitlines()[0])
    run_dir = RUNS / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "task.md").write_text(task + "\n")

    repo_root = None
    if a.mode == "build":
        repo_root = git(["rev-parse", "--show-toplevel"], cwd).strip()
        rel = os.path.relpath(cwd, repo_root)
        if git(["status", "--porcelain"], repo_root).strip():
            log("WARNING: repo has uncommitted changes; worktrees start from HEAD and will not include them")
        for r in rivals:
            wt = run_dir / "wt" / r.letter
            branch = "rivals/%s/%s" % (run_id, r.letter)
            git(["worktree", "add", "-q", "-b", branch, str(wt), "HEAD"], repo_root)
            r.cwd = str((wt / rel).resolve()) if rel != "." else str(wt)
            r.branch = branch
    else:
        for r in rivals:
            r.cwd = cwd

    manifest = {
        "run_id": run_id, "mode": a.mode, "cwd": cwd, "repo_root": repo_root, "rounds": a.rounds,
        "timeout": a.timeout, "created": datetime.now().isoformat(timespec="seconds"),
        "rivals": {r.letter: {"label": r.label, "cli": r.cli, "model": r.model, "bin": r.bin, "cwd": r.cwd,
                              "branch": getattr(r, "branch", None)} for r in rivals},
        "results": {},
    }
    write_json(run_dir / "manifest.json", manifest)
    status = {"run_dir": str(run_dir), "state": "running", "round": 0, "rivals": {}}

    log("run dir: %s" % run_dir)
    log("rivals: %s" % ", ".join("Expert %s" % r.letter for r in rivals))

    for rnd in range(1, a.rounds + 1):
        live = [r for r in rivals if r.alive]
        if rnd > 1 and len(live) < 2:
            log("fewer than 2 rivals left; skipping cross-exam")
            break
        status["round"] = rnd
        status["rivals"] = {r.letter: ("running" if r.alive else "out") for r in rivals}
        write_json(run_dir / "status.json", status)
        rdir = run_dir / ("round%d" % rnd)
        rdir.mkdir(exist_ok=True)
        write = (a.mode == "build" and rnd == 1)
        log("round %d: %d rivals %s" % (rnd, len(live), "(writing code)" if write else "(read-only)"))

        prompts = {}
        for r in live:
            if rnd == 1:
                prompts[r.letter] = ROUND1.format(
                    mode_note=MODE_NOTES[a.mode].format(cwd=r.cwd), task=task, rules=house_rules(r, write, a.timeout))
            else:
                note = MODE_NOTES["review" if a.mode == "build" else a.mode].format(cwd=r.cwd)
                prompts[r.letter] = ROUNDN.format(
                    n=len(live), mode_note=note, task=task, rules=house_rules(r, write, a.timeout), mine=trunc(r.latest),
                    peers=peer_block(live, r), extra=BUILD_REVIEW_NOTE if a.mode == "build" else "")
            (rdir / (r.letter + ".prompt.md")).write_text(prompts[r.letter])

        results = {}

        def work(r):
            res = run_with_retry(r, prompts[r.letter], write, rdir, rnd, a.timeout)
            if res["ok"]:
                want = "Confidence" if rnd == 1 else "Final answer"
                if not re.search(r"^#+\s*%s" % want, (rdir / (r.letter + ".md")).read_text(), re.M | re.I):
                    res["warning"] = "no '%s' section, so the answer may be cut off" % want
            results[r.letter] = res
            status["rivals"][r.letter] = "done" if res["ok"] else "failed"
            write_json(run_dir / "status.json", status)
            log("  Expert %s %s in %ss" % (r.letter, "done" if res["ok"] else "FAILED", res["secs"]))
            if not res["ok"]:
                log("    %s: %s" % (r.label, problem(res)))
            elif res.get("warning"):
                log("    warning: %s" % res["warning"])

        threads = [threading.Thread(target=work, args=(r,)) for r in live]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        for r in live:
            res = results[r.letter]
            if not res["ok"]:
                r.alive = False
                continue
            answer = (rdir / (r.letter + ".md")).read_text()
            if a.mode == "build" and rnd == 1:
                diff, stat = snapshot_worktree(str(run_dir / "wt" / r.letter), r.letter, run_id)
                (rdir / (r.letter + ".diff")).write_text(diff)
                res["diffstat"] = stat.strip().splitlines()[-1] if stat.strip() else "no changes"
                answer = "%s\n\n## Diff\n```diff\n%s\n```\n" % (answer, diff if diff.strip() else "(no changes)")
            r.latest = answer
        manifest["results"]["round%d" % rnd] = results
        write_json(run_dir / "manifest.json", manifest)

    write_brief(run_dir, task, rivals, manifest)
    status["state"] = "done"
    write_json(run_dir / "status.json", status)
    ok = [r.letter for r in rivals if r.alive]
    bad = [r.letter for r in rivals if not r.alive]
    log("finished. survived: %s%s" % (", ".join(ok) or "none", ("; failed: " + ", ".join(bad)) if bad else ""))
    log("brief: %s" % (run_dir / "brief.md"))
    print(str(run_dir / "brief.md"))


def problem(res):
    """The rival's own error first, our advice second."""
    if res.get("timed_out"):  # anything it printed is only a reaction to being stopped
        return res.get("hint") or "timed out"
    return " -> ".join(x for x in ((res.get("error") or "").strip(), res.get("hint")) if x) or "no output, no error"


def write_brief(run_dir, task, rivals, manifest):
    rounds = sorted(manifest["results"].keys(), key=lambda k: int(k[5:]), reverse=True)
    out = ["# Team of rivals brief: %s" % manifest["run_id"], "",
           "Mode: %s | Rounds run: %d | Experts: %s" % (manifest["mode"], len(rounds),
                                                         ", ".join(r.letter for r in rivals)),
           "", "Identities are hidden on purpose. Judge on merit first, then run `rivals.py reveal %s`." % run_dir,
           ""]
    trouble = []
    for rk in sorted(manifest["results"], key=lambda k: int(k[5:])):
        for letter, res in sorted(manifest["results"][rk].items()):
            if not res["ok"]:
                trouble.append("- Expert %s dropped out in %s: %s" % (letter, rk, problem(res)))
            elif res.get("warning"):
                trouble.append("- Expert %s, %s: %s" % (letter, rk, res["warning"]))
    if trouble:
        out += ["## Problems in this run (tell the user)", ""] + trouble + [""]
    out += ["## Task", "", task, ""]
    if rounds and rounds[0] != "round1":
        out += ["## Who moved (latest round, 'What I changed')", ""]
        for r in rivals:
            f = run_dir / rounds[0] / (r.letter + ".md")
            if f.exists():
                m = re.search(r"##\s*What I changed\s*\n(.*?)(?=\n##\s|\Z)", f.read_text(), re.S)
                if m:
                    out += ["**Expert %s:** %s" % (r.letter, trunc(m.group(1).strip(), 1500)), ""]
    if manifest["mode"] == "build":
        out += ["## Implementations", ""]
        for r in rivals:
            res = manifest["results"].get("round1", {}).get(r.letter, {})
            out.append("- Expert %s: %s | worktree `%s` | diff `%s`" % (
                r.letter, res.get("diffstat", "failed" if not res.get("ok") else "?"),
                run_dir / "wt" / r.letter, run_dir / "round1" / (r.letter + ".diff")))
        out.append("")
    for i, rk in enumerate(rounds):
        out += ["## %s%s" % (rk.replace("round", "Round "), " (latest)" if i == 0 else ""), ""]
        for r in rivals:
            res = manifest["results"][rk].get(r.letter)
            if res is None:
                continue
            out += ["### Expert %s" % r.letter, ""]
            if res["ok"]:
                body = (run_dir / rk / (r.letter + ".md")).read_text().strip()
                out += [body, ""]
            else:
                out += ["FAILED. %s" % problem(res), ""]
    (run_dir / "brief.md").write_text("\n".join(out) + "\n")


def cmd_doctor(a):
    rows = []
    for cli in SUPPORTED:
        b = find_bin(cli)
        ver = ""
        if b:
            try:
                ver = subprocess.run([b, "--version"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, timeout=20, env=child_env(b)).stdout.strip().splitlines()[0][:60]
            except Exception as e:  # noqa
                ver = "version check failed: %s" % e
        rows.append({"cli": cli, "bin": b, "version": ver})
    if a.live:
        tmp = RIVALS_HOME / "doctor"
        tmp.mkdir(parents=True, exist_ok=True)
        live = {}

        def probe(row):
            r = Rival(row["cli"])
            r.bin, r.cwd, r.letter = row["bin"], str(tmp), row["cli"]
            res = run_one(r, "Reply with exactly the word OK and nothing else.", False, tmp, 0, 300)
            live[row["cli"]] = res

        ts = [threading.Thread(target=probe, args=(row,)) for row in rows if row["bin"]]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        for row in rows:
            res = live.get(row["cli"])
            if res:
                row["live"] = "OK (%ss)" % res["secs"] if res["ok"] else "FAIL: %s" % problem(res)
    for row in rows:
        print("%-13s %-8s %s%s" % (row["cli"], "found" if row["bin"] else "MISSING", row["version"] or "",
                                   ("  -> " + row["live"]) if row.get("live") else ""))
        if row["bin"]:
            print("              %s" % row["bin"])


def _load(run_dir):
    p = Path(run_dir).expanduser()
    if not (p / "manifest.json").exists() and (RUNS / run_dir / "manifest.json").exists():
        p = RUNS / run_dir
    return p, json.loads((p / "manifest.json").read_text())


def cmd_status(a):
    p, _ = _load(a.run_dir)
    print((p / "status.json").read_text() if (p / "status.json").exists() else "no status yet")


def cmd_reveal(a):
    p, m = _load(a.run_dir)
    if a.best:
        best = sorted(set(a.best.upper()) & set(m["rivals"]))
        if not best:
            raise SystemExit("--best takes expert letters from this run: %s" % ", ".join(sorted(m["rivals"])))
        m["best_catch"] = best
        write_json(p / "manifest.json", m)
    lines = []
    for letter, info in sorted(m["rivals"].items()):
        used = [r[letter].get("model") for r in m["results"].values() if letter in r]
        used = sorted({u for u in used if u and u != info["model"]})
        lines.append("Expert %s = %s%s" % (letter, info["label"], " (ran %s)" % ", ".join(used) if used else ""))
    print("\n".join(lines))
    verdict = p / "verdict.md"
    if not verdict.exists():
        print("note: no verdict.md in this run yet; write the verdict before you reveal")
    elif "\n## Who was who\n" not in verdict.read_text():
        with open(verdict, "a") as f:
            f.write("\n## Who was who\n\n%s\n" % "\n".join("- " + l for l in lines))


def cmd_stats(a):
    rows, scored = {}, 0
    for mf in sorted(RUNS.glob("*/manifest.json")):
        m = json.loads(mf.read_text())
        scored += bool(m.get("best_catch"))
        for letter, info in m["rivals"].items():
            row = rows.setdefault(info["label"], {"turns": 0, "secs": [], "chars": [], "best": 0, "fails": {}})
            row["best"] += letter in m.get("best_catch", [])
            for results in m["results"].values():
                res = results.get(letter)
                if res is None:
                    continue
                row["turns"] += 1
                if res["ok"]:
                    row["secs"].append(res["secs"])
                    row["chars"].append(res["chars"])
                else:
                    why = "timed out" if res.get("timed_out") else real_error(res.get("error") or "no output")
                    why = why.splitlines()[-1][:90]
                    row["fails"][why] = row["fails"].get(why, 0) + 1
    if not rows:
        print("no runs yet")
        return
    print("%-34s %6s %7s %8s %8s %6s" % ("rival", "turns", "failed", "med sec", "med chr", "best"))
    for label, row in sorted(rows.items(), key=lambda kv: -kv[1]["turns"]):
        print("%-34s %6d %7d %8d %8d %6d" % (
            label, row["turns"], sum(row["fails"].values()), statistics.median(row["secs"] or [0]),
            statistics.median(row["chars"] or [0]), row["best"]))
        for why, n in sorted(row["fails"].items(), key=lambda kv: -kv[1]):
            print("    %dx %s" % (n, why))
    print("best = best catches recorded with `reveal --best` (%d runs scored so far)" % scored)


def cmd_clean(a):
    p, m = _load(a.run_dir)
    if m["mode"] != "build" or not m.get("repo_root"):
        print("nothing to clean (not a build run). Run folder kept at %s" % p)
        return
    for letter, info in sorted(m["rivals"].items()):
        wt = p / "wt" / letter
        if wt.exists():
            git(["worktree", "remove", "--force", str(wt)], m["repo_root"], check=False)
        if info.get("branch") and letter not in (a.keep or ""):
            git(["branch", "-D", info["branch"]], m["repo_root"], check=False)
        print("removed worktree for Expert %s%s" % (letter, " (branch kept)" if letter in (a.keep or "") else ""))
    git(["worktree", "prune"], m["repo_root"], check=False)


def cmd_list(a):
    if not RUNS.exists():
        print("no runs yet")
        return
    for d in sorted(RUNS.iterdir(), reverse=True)[: a.n]:
        st = d / "status.json"
        state = json.loads(st.read_text()).get("state", "?") if st.exists() else "?"
        print("%-8s %s" % (state, d))


def main():
    ap = argparse.ArgumentParser(prog="rivals.py", description="Run several LLM CLIs as a team of rivals.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="fan a task out and cross-examine")
    r.add_argument("--task")
    r.add_argument("--task-file")
    r.add_argument("--title", help="short name for the run folder")
    r.add_argument("--mode", choices=["ask", "review", "build"], default="ask")
    r.add_argument("--rivals", default=DEFAULT_RIVALS,
                   help="comma list of cli[:model], e.g. claude,codex,agy:gemini-4-neon-high,opencode")
    r.add_argument("--rounds", type=int, default=2, help="1 = blind answers only, 2 = + cross-exam, 3 = + rebuttal")
    r.add_argument("--cwd", default=".")
    r.add_argument("--timeout", type=int, default=900, help="seconds per rival per round")
    r.set_defaults(fn=cmd_run)

    d = sub.add_parser("doctor", help="show which CLIs are installed (--live = test login)")
    d.add_argument("--live", action="store_true")
    d.set_defaults(fn=cmd_doctor)

    s = sub.add_parser("status")
    s.add_argument("run_dir")
    s.set_defaults(fn=cmd_status)

    v = sub.add_parser("reveal", help="show who was who, and add it to verdict.md")
    v.add_argument("run_dir")
    v.add_argument("--best", default="", help="letter(s) with the best catch, e.g. B; feeds `stats`")
    v.set_defaults(fn=cmd_reveal)

    t = sub.add_parser("stats", help="failures, speed, length and best catches per model, across all runs")
    t.set_defaults(fn=cmd_stats)

    c = sub.add_parser("clean", help="remove build-mode worktrees and branches")
    c.add_argument("run_dir")
    c.add_argument("--keep", default="", help="letters whose branches to keep, e.g. B")
    c.set_defaults(fn=cmd_clean)

    l = sub.add_parser("list", help="recent runs")
    l.add_argument("-n", type=int, default=10)
    l.set_defaults(fn=cmd_list)

    a = ap.parse_args()
    if getattr(a, "rounds", 1) < 1:
        raise SystemExit("--rounds must be >= 1")
    a.fn(a)


if __name__ == "__main__":
    main()
