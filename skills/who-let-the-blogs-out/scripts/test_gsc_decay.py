#!/usr/bin/env python3
"""Offline regression checks for gsc_decay.py. Run from the skill root:
    python3 scripts/test_gsc_decay.py
Synthetic numbers only. A healthy majority keeps the portfolio median near zero,
so the real drops clear the median test. Exits 1 on any wrong verdict."""
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SITE = "https://example.com/blog/"

# slug: (published, prior (clicks, impr, pos), current or None, year-earlier or None, expected verdict fragment)
CASES = {
    "losing":   ("2024-01-10", (50, 1000, 5.0), (20, 500, 8.0), None, "DECAY · losing rankings"),
    "demand":   ("2024-01-10", (50, 1000, 5.0), (30, 600, 5.2), None, "DECAY · search demand fell"),
    "absorbed": ("2024-01-10", (50, 1000, 5.0), (15, 1000, 5.1), None, "DECAY · something absorbed the click"),
    "healthy1": ("2024-01-10", (50, 1000, 5.0), (48, 980, 5.0), None, "no decay"),
    "healthy2": ("2024-01-10", (50, 1000, 5.0), (52, 1010, 5.0), None, "no decay"),
    "healthy3": ("2024-01-10", (50, 1000, 5.0), (47, 950, 5.0), None, "no decay"),
    "healthy4": ("2024-01-10", (50, 1000, 5.0), (50, 1000, 5.0), None, "no decay"),
    "healthy5": ("2024-01-10", (50, 1000, 5.0), (49, 990, 5.0), None, "no decay"),
    "seasonal": ("2024-01-10", (50, 1000, 5.0), (25, 500, 7.0), (26, 520, 7.0), "seasonal"),
    "vanished": ("2024-01-10", (30, 800, 6.0), None, None, "DECAY · dropped out of search"),
    "no-yoy":   ("2024-01-10", (40, 900, 6.0), (12, 400, 9.5), None, "seasonality not checked"),
    "tiny":     ("2024-01-10", (2, 50, 9.0), (0, 10, 12.0), None, "insufficient volume"),
    "unseen":   ("2024-01-10", None, None, None, "no Search Console rows"),
}


def rows(idx):
    out = []
    for slug, case in CASES.items():
        m = case[idx]
        if m:
            out.append({"keys": [SITE + slug + ("/" if slug == "losing" else "")],
                        "clicks": m[0], "impressions": m[1], "position": m[2]})
    return out


def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    reg = {"version": 1, "clients": [], "posts": [
        {"slug": s, "client": "x", "status": "published", "url": SITE + s, "publishedAt": c[0]}
        for s, c in CASES.items()]
        + [{"slug": "merged", "client": "x", "status": "absorbed", "url": SITE + "healthy1", "publishedAt": "2024-01-10"}]}
    (tmp / "reg.json").write_text(json.dumps(reg))
    for name, idx, span in (("prior", 1, ("2026-10-21", "2026-11-17")), ("cur", 2, ("2026-11-18", "2026-12-15")),
                            ("yoy", 3, ("2025-11-19", "2025-12-16"))):
        (tmp / f"{name}.json").write_text(json.dumps({"startDate": span[0], "endDate": span[1], "rows": rows(idx)}))
    out = subprocess.run([sys.executable, str(HERE / "gsc_decay.py"), "diagnose", "--registry", str(tmp / "reg.json"),
                          "--current", str(tmp / "cur.json"), "--prior", str(tmp / "prior.json"),
                          "--yoy", str(tmp / "yoy.json")], capture_output=True, text=True, check=True).stdout
    blocks = {b.split("  (")[0]: b for b in out.split("\n\n")[1:]}
    fails = [f"{s}: expected '{c[4]}', got: {blocks.get(s, 'missing').splitlines()[1:2]}"
             for s, c in CASES.items() if c[4] not in blocks.get(s, "")]
    if "two-condition" not in out:
        fails.append("portfolio of 8 comparable posts should use the two-condition trigger")
    if "merged (status 'absorbed')" not in out:
        fails.append("a status outside the state contract should be reported as skipped")
    if fails:
        print("FAIL"), [print(" -", f) for f in fails], print(out)
        return 1
    print(f"OK — {len(CASES)} decay cases, portfolio mode, drift report")


if __name__ == "__main__":
    sys.exit(main())
