#!/usr/bin/env python3
"""Validate every skill in skills/ against the Agent Skills spec.

Exits 1 on any error. Warnings never fail the build.
Usage: python3 scripts/validate_skills.py [repo_root]
"""
import fnmatch
import os
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("pyyaml required: pip install pyyaml")

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ALLOWED_KEYS = {"name", "description", "license", "compatibility",
                "metadata", "allowed-tools"}
RESERVED = ("anthropic", "claude")
PATH_RE = re.compile(r"`((?:scripts|references|assets)/[A-Za-z0-9_./-]+)`")
BULLET_RE = re.compile(r"^- \[?\*\*([a-z0-9-]+)\*\*", re.M)

MAX_DESC = 1024
WARN_DESC = 950
MAX_BODY = 500
WARN_BODY = 400

errors, warnings = [], []


def err(skill, msg):
    errors.append(f"{skill}: {msg}")


def warn(skill, msg):
    warnings.append(f"{skill}: {msg}")


def check_skill(root, name):
    path = os.path.join(root, "skills", name, "SKILL.md")
    rel = f"skills/{name}/SKILL.md"

    if not os.path.isfile(path):
        return err(name, "missing SKILL.md")

    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return err(name, f"{rel}: no frontmatter block")

    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        return err(name, f"{rel}: frontmatter is not valid YAML — {e}")
    if not isinstance(fm, dict):
        return err(name, f"{rel}: frontmatter did not parse to a mapping")

    extra = set(fm) - ALLOWED_KEYS
    if extra:
        err(name, f"{rel}: unexpected frontmatter keys: {', '.join(sorted(extra))}")

    # --- name ---
    fmname = str(fm.get("name", ""))
    if not fmname:
        err(name, f"{rel}: missing name")
    else:
        if fmname != name:
            err(name, f"{rel}: name '{fmname}' does not match folder '{name}'")
        if len(fmname) > 64:
            err(name, f"{rel}: name is {len(fmname)} chars (max 64)")
        if not NAME_RE.match(fmname):
            err(name, f"{rel}: name must be lowercase alphanumeric with single hyphens")
        for word in RESERVED:
            if word in fmname:
                err(name, f"{rel}: name contains reserved word '{word}'")

    # --- description ---
    desc = (fm.get("description") or "").strip()
    if not desc:
        err(name, f"{rel}: missing or empty description")
    else:
        n = len(desc)
        if n > MAX_DESC:
            err(name, f"{rel}: description is {n} chars (max {MAX_DESC}) — skill will not load")
        elif n > WARN_DESC:
            warn(name, f"{rel}: description is {n} chars, close to the {MAX_DESC} limit")
    if re.search(r"<[a-zA-Z/][^>]*>", str(fm.get("description", ""))):
        err(name, f"{rel}: description contains an XML-style tag")

    # --- body size ---
    body = text[m.end():]
    lines = len(body.splitlines())
    if lines > MAX_BODY:
        err(name, f"{rel}: body is {lines} lines (max {MAX_BODY})")
    elif lines > WARN_BODY:
        warn(name, f"{rel}: body is {lines} lines, approaching the {MAX_BODY} limit")

    # --- referenced bundle files exist ---
    base = os.path.join(root, "skills", name)
    for ref in sorted(set(PATH_RE.findall(body))):
        if not os.path.exists(os.path.join(base, ref)):
            err(name, f"{rel}: references `{ref}` which does not exist")


def check_denylist(root, skills):
    """Hard block: named skills must never appear in this repo."""
    path = os.path.join(root, ".publish-denylist")
    if not os.path.isfile(path):
        return
    banned = set()
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if line:
            banned.add(line)
    # Skill folders, plus every other place a skill's files can land (card media,
    # built packages, platform copies): a merge once brought private card media back.
    found = {f"skills/{n}": n for n in skills}
    for sub in ("docs/media", "dist/claude", "dist/chatgpt", "platforms"):
        base = os.path.join(root, sub)
        if os.path.isdir(base):
            for n in os.listdir(base):
                if os.path.isdir(os.path.join(base, n)):
                    found[f"{sub}/{n}"] = n
    for where, name in sorted(found.items()):
        for pattern in sorted(banned):
            if fnmatch.fnmatch(name, pattern):
                err(where, f"matches .publish-denylist entry '{pattern}' and must NEVER "
                           "be published to this repo")
                break


def check_shared(root, skills):
    """Copies listed in shared-files.yaml must match their owner byte for byte."""
    path = os.path.join(root, "shared-files.yaml")
    if not os.path.isfile(path):
        return
    try:
        data = yaml.safe_load(open(path, encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        return err("shared-files.yaml", f"not valid YAML — {e}")
    for group in data.get("groups") or []:
        owner = group.get("owner")
        if owner not in skills:
            err("shared-files.yaml", f"owner '{owner}' has no skill folder")
            continue
        for rel in group.get("files") or []:
            source = os.path.join(root, "skills", owner, rel)
            if not os.path.isfile(source):
                err(owner, f"shared file `{rel}` is missing from its owner")
                continue
            original = open(source, "rb").read()
            for skill in group.get("copies_in") or []:
                if skill not in skills:
                    err("shared-files.yaml", f"'{skill}' has no skill folder")
                    continue
                copy = os.path.join(root, "skills", skill, rel)
                if not os.path.isfile(copy):
                    err(skill, f"missing shared copy `{rel}` from {owner} — "
                               "run python3 scripts/sync_shared.py")
                elif open(copy, "rb").read() != original:
                    err(skill, f"`{rel}` differs from {owner}'s copy — edit the owner, "
                               "then run python3 scripts/sync_shared.py")


def check_readme(root, skills):
    path = os.path.join(root, "README.md")
    if not os.path.isfile(path):
        return err("README.md", "missing")
    listed = set(BULLET_RE.findall(open(path, encoding="utf-8").read()))
    for missing in sorted(skills - listed):
        err("README.md", f"skill '{missing}' has no entry")
    for stale in sorted(listed - skills):
        err("README.md", f"entry '{stale}' has no matching skill folder")


CARD_KEYS = ("title", "category", "set", "type", "tagline", "ability", "flavor", "stats")


def _card_parent(root, name):
    import json
    try:
        with open(os.path.join(root, "docs", "media", name, "card.json"), encoding="utf-8") as fh:
            return json.load(fh).get("parent")
    except (OSError, ValueError):
        return None


def _card_categories(root):
    """Category keys from the CATEGORIES table in scripts/build_skill_cards.py."""
    try:
        with open(os.path.join(root, "scripts", "build_skill_cards.py"), encoding="utf-8") as fh:
            src = fh.read()
    except OSError:
        return set()
    block = re.search(r"^CATEGORIES = \{(.*?)^\}", src, re.S | re.M)
    return set(re.findall(r'^\s+"(\w+)": \(', block.group(1), re.M)) if block else set()


def check_pages(root, skills):
    """Every skill needs its GitHub page, card text and an artwork prompt (docs/media/README.md)."""
    import json
    prompts_path = os.path.join(root, "docs", "media", "prompts.json")
    try:
        with open(prompts_path, encoding="utf-8") as fh:
            prompted = {e["skill"] for e in json.load(fh)["images"]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return err("docs/media/prompts.json", f"unreadable: {exc}")
    for name in sorted(skills):
        page = os.path.join(root, "skills", name, "README.md")
        if not os.path.isfile(page):
            err(name, "missing skills/<name>/README.md (the skill's GitHub page)")
        else:
            with open(page, encoding="utf-8") as fh:
                text = fh.read()
            if not text.startswith("# "):
                err(name, "skills/<name>/README.md must start with a '# Title' heading")
            for side in ("front", "back"):
                if not re.search(rf'<img\b[^>]*\bsrc="\.\./\.\./docs/media/{re.escape(name)}/{side}\.svg"', text):
                    err(name, f"skills/<name>/README.md must show the card {side}: "
                              f'<img src="../../docs/media/{name}/{side}.svg" ...>')
        card = os.path.join(root, "docs", "media", name, "card.json")
        if not os.path.isfile(card):
            err(name, "missing docs/media/<name>/card.json")
        else:
            try:
                with open(card, encoding="utf-8") as fh:
                    data = json.load(fh)
            except ValueError as exc:
                err(name, f"card.json is not valid JSON: {exc}")
            else:
                missing = [k for k in CARD_KEYS if not data.get(k)]
                if missing:
                    err(name, f"card.json missing: {', '.join(missing)}")
                parent = data.get("parent")
                if parent == name:
                    err(name, "card.json parent points at itself")
                elif parent and parent not in skills:
                    err(name, f"card.json parent '{parent}' is not a skill in this repo")
                elif parent and _card_parent(root, parent):
                    err(name, f"card.json parent '{parent}' is itself a sub-skill; nest one level only")
                cats = _card_categories(root)
                if cats and data.get("category") not in cats:
                    err(name, f"card.json category '{data.get('category')}' is not one of: {', '.join(sorted(cats))}")
                for key in ("illustration", "front"):
                    art = (data.get(key) or {}).get("art") if isinstance(data.get(key), dict) else None
                    if art and not os.path.isfile(os.path.join(root, "docs", "media", name, art)):
                        err(name, f"card.json {key}.art '{art}' does not exist in docs/media/{name}/")
        if name not in prompted:
            err(name, "no entry in docs/media/prompts.json (its card art prompt)")
    for stale in sorted(prompted - skills):
        err("docs/media/prompts.json", f"entry '{stale}' has no matching skill folder")


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    skills_dir = os.path.join(root, "skills")
    if not os.path.isdir(skills_dir):
        sys.exit(f"no skills/ directory under {root}")

    names = sorted(d for d in os.listdir(skills_dir)
                   if os.path.isdir(os.path.join(skills_dir, d)))
    for name in names:
        check_skill(root, name)
    check_denylist(root, set(names))
    check_shared(root, set(names))
    check_readme(root, set(names))
    check_pages(root, set(names))

    for w in warnings:
        print(f"::warning::{w}" if os.environ.get("GITHUB_ACTIONS") else f"WARN  {w}")
    for e in errors:
        print(f"::error::{e}" if os.environ.get("GITHUB_ACTIONS") else f"ERROR {e}")

    print(f"\n{len(names)} skills checked — {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
