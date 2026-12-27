# Changelog

Notable changes to the skills in this repo. Versions are git tags; install a fixed one with
`git clone --branch <version> https://github.com/Theycallmeholla/skills.git`.

A **breaking** change is one that can stop something working the way it did: a renamed skill,
command or trigger phrase, a renamed output file or field, or a removed safety stop. Breaking
changes are marked as such.

## [Unreleased]

### Added
- **who-let-the-blogs-out:** `refresh` survey mode gains its fourth signal, search-performance
  decay. It pulls three 28-day windows from Search Console and `scripts/gsc_decay.py` computes
  the numbers and the diagnosis: dropped out of search, losing rankings, search demand fell,
  click absorbed (often an AI Overview), seasonal, or too little volume to judge. It only
  surfaces posts and never re-ranks them. Nothing is stored. Offline checks are in
  `scripts/test_gsc_decay.py`.
- **team-of-rivals:** `rivals.py stats` shows failures, speed, answer length and best catches per
  model across every run, and `reveal --best <letter>` records the best catch and adds who was who
  to the verdict.

### Changed
- **team-of-rivals:** each rival now gets instructions for its own habits on top of shared house
  rules (mark claims checked or unchecked, never invent numbers, about 1,500 words). A failed rival
  shows its real error instead of a login hint, one that dies asking for a tool nobody can approve
  gets one retry, and the skill stops and asks before dropping a rival. The Claude rival runs
  without the user's personal output style. `opencode` now defaults to a free model whose provider
  states zero retention and no training.

## [1.2.0] - 2026-11-30

### Added
- **Install everything as one plugin.** The repo is now a plugin marketplace (`theycallmeholla`)
  with one plugin, `holla-skills`, holding all 42 skills. Add it once in the Claude app or Claude
  Code and later changes arrive on their own. Individual skill folders work exactly as before.

## [1.1.1] - 2026-11-30

### Added
- **walkthrough-gif:** a route for users with no AI API key. It writes plain Playwright steps
  against the page's real labels instead of Stagehand's AI actions; same recording and GIF output.

### Changed
- **secret-shopper:** the opt-in login now says it applies only where the environment's own rules
  allow it (many allow test logins only on localhost or a staging address).
- **test-suggest:** "just write the tests" now gets one answer: suggestions first, then the code
  for the cases the user picks. It had two conflicting replies.
- **who-let-the-blogs-out** and the two blog skills that share its files: quoted user reactions
  in the examples no longer swear; each example still makes the same point.

## [1.1.0] - 2026-11-30

### Added
- **Test prompts** (`evals/evals.json`) for secret-shopper, cross-exam, whiteboard, hot-seat and
  handoff. Each one checks a specific rule, including the rules added in 1.0.0.
- **genie-proof-prompts:** a check-only mode. Point it at an existing prompt, spec or instruction
  file and ask whether it's clear enough; you get a verdict, the loopholes that matter with the
  exact line and the smallest fix, and what's already solid. Rewriting is still the default.
- **prove-it:** on a FAIL, names the likely fix for each failure and offers to fix and re-run.
  It still never fixes on its own.
- **nick-saban:** when a command wrote files, its closing block offers to commit them. It still
  never commits on its own.

### Changed
- **secret-shopper (breaking: a safety stop is now opt-in):** on your own app or its staging copy,
  it signs in or creates a test account when you give it a test login in the conversation or tell
  it to create one. The login is never written into the report or any file. It still never signs
  in or signs up on anyone else's site, and card numbers, payments and deletes stay with you.
- **elihadhd (breaking: two trigger phrases moved):** "overwhelmed" and "I'm lost" now go to the
  overwhelmed skill when it's installed. Without it, elihadhd still handles them.

### Fixed
- **handoff:** removed a `disable-model-invocation` setting that sat inside `metadata`, where
  Claude Code ignores it. The skill behaves exactly as before (it runs when you ask, by name or in
  plain words); its page no longer claims otherwise. The README's frontmatter table now says
  `metadata` settings have no effect.

## [1.0.0] - 2026-11-30

First release meant for sharing: 42 skills for Claude Code, the Claude app and ChatGPT.

### Added
- Six skills: are-we-there-yet, clipboard, overwhelmed, repo-changelog, team-of-rivals and
  email-deliverability.
- **code-audit:** a vibe-coded-app security checklist (30 items), a read-only live-site probe,
  and a coverage table in every report.
- New card art for twelve skills.

### Changed
- Every skill was read the way a stranger would use it: private names and examples removed,
  requirements and fallbacks stated, hand-offs to other skills made conditional, and each skill's
  page matched to what it does.
- Usage-backed rules in hot-seat, whiteboard, handoff, cross-exam and secret-shopper (plain,
  answerable questions; sign-offs you can act on cold; acting by default on reversible work;
  naming the target before testing), and smaller ones in thirteen more skills.
- whiteboard's ChatGPT version keeps working tickets that need nobody, like the Claude version.

### Fixed
- code-audit's inventory script failed on stock macOS bash; nick-saban's first-run setup command
  was missing two required arguments; website-audit's example output path only existed in a
  cloud sandbox; swipe-deck had leftover rules from its old multi-deck design.

[1.2.0]: https://github.com/Theycallmeholla/skills/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/Theycallmeholla/skills/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/Theycallmeholla/skills/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Theycallmeholla/skills/releases/tag/v1.0.0
