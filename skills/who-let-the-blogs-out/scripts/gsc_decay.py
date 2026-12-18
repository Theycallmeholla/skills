#!/usr/bin/env python3
"""Search-performance decay signal for `refresh` survey mode.

Deterministic: the numbers and the diagnosis come from this script, never from
model arithmetic. Nothing is written; output goes to stdout only.

Two steps, run from the skill root:

  1. python3 scripts/gsc_decay.py windows [--today YYYY-MM-DD]
     Prints the three 28-day windows to pull: current, prior, and the same
     weekday-aligned window one year earlier.

  2. Pull each window from Search Console with dimensions ["page"]
     (gsc_search_analytics, rowLimit 25000), save each raw JSON response,
     then:

     python3 scripts/gsc_decay.py diagnose --registry .blog/registry.json \
         --current cur.json --prior prior.json [--yoy yoy.json] [--client SLUG]

Input files are the raw tool response: {"startDate", "endDate", "rows":
[{"keys":[url], "clicks", "impressions", "position"}]}. Any source with that
shape works. The dates are required: they label every number.

Thresholds (see references/refresh.md, "Signal four"): calibration defaults,
named here so a change is one edit.
"""
import argparse
import datetime as dt
import json
import statistics
import sys
from urllib.parse import urlsplit

WINDOW = 28
LAG_DAYS = 3             # Search Console final data trails by 2-3 days
IMPRESSION_FLOOR = 100   # prior-window impressions below this: insufficient volume
CLICK_FLOOR = 20         # prior-window clicks below this: click changes are noise
DECLINE = -30.0          # condition 1: down more than 30%
MEDIAN_MARGIN = 15.0     # condition 2: at least 15 points worse than the median post
MIN_PORTFOLIO = 5        # below this many comparable posts, condition 1 alone
POSITION_SHIFT = 1.0     # average position moved by a full place or more
SEASONAL_YOY = -10.0     # down 28d-over-28d but YoY at or above this: seasonal
LIVE_EXCLUDED = {"archived"}
KNOWN_STATUS = {"idea", "interviewed", "briefed", "drafted", "reviewed",
                "published", "stale", "archived"}


def windows(today):
    end = today - dt.timedelta(days=LAG_DAYS)
    cur = (end - dt.timedelta(days=WINDOW - 1), end)
    prior = (cur[0] - dt.timedelta(days=WINDOW), cur[0] - dt.timedelta(days=1))
    yoy = (cur[0] - dt.timedelta(days=364), cur[1] - dt.timedelta(days=364))
    return {"current": cur, "prior": prior, "yoy": yoy}


def norm(url):
    p = urlsplit(url.strip())
    host = (p.hostname or "").lower().removeprefix("www.")
    path = p.path.rstrip("/") or "/"
    return host + path


def load_rows(path):
    data = json.load(open(path))
    if not isinstance(data, dict) or not data.get("startDate") or not data.get("endDate"):
        sys.exit(f"{path}: needs startDate, endDate and rows (the raw gsc_search_analytics response)")
    rows = data.get("rows", [])
    out = {}
    for r in rows:
        key = norm(r["keys"][0])
        m = out.setdefault(key, {"clicks": 0, "impressions": 0, "_pos": 0.0})
        m["clicks"] += r.get("clicks", 0)
        m["impressions"] += r.get("impressions", 0)
        m["_pos"] += r.get("position", 0) * r.get("impressions", 0)
    for m in out.values():
        m["position"] = round(m.pop("_pos") / m["impressions"], 1) if m["impressions"] else None
    return out, (data["startDate"], data["endDate"]), len(rows)


def pct(new, old):
    return None if not old else round(100.0 * (new - old) / old, 1)


def diagnose(c, p):
    """The four-pattern table from the spec. Returns (pattern, refresh_fixes)."""
    imp, clk = pct(c["impressions"], p["impressions"]), pct(c["clicks"], p["clicks"])
    dpos = None if c["position"] is None or p["position"] is None else round(c["position"] - p["position"], 1)
    imp_down = imp is not None and imp <= DECLINE
    clk_down = clk is not None and clk <= DECLINE and p["clicks"] >= CLICK_FLOOR
    pos_worse = dpos is not None and dpos >= POSITION_SHIFT
    pos_flat = dpos is not None and abs(dpos) < POSITION_SHIFT
    if c["impressions"] == 0:
        return "dropped out of search: no impressions now", "not yet: check indexing first (URL Inspection)"
    if imp_down and pos_worse:
        return "losing rankings", "yes"
    if imp_down and pos_flat:
        return "search demand fell", "no: a plan conversation"
    if clk_down and not imp_down and pos_flat:
        return "something absorbed the click (often an AI Overview)", "no: title/meta, or accept it"
    if clk is not None and clk <= DECLINE and p["clicks"] < CLICK_FLOOR:
        return "noise: too few clicks to read", "no"
    return "mixed: read the page rows", "unclear"


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("windows")
    w.add_argument("--today")
    d = sub.add_parser("diagnose")
    d.add_argument("--registry", required=True)
    d.add_argument("--current", required=True)
    d.add_argument("--prior", required=True)
    d.add_argument("--yoy")
    d.add_argument("--client")
    a = ap.parse_args()

    if a.cmd == "windows":
        today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
        for k, (s, e) in windows(today).items():
            print(f"{k:8} {s} {e}")
        return

    reg = json.load(open(a.registry))
    cur, cur_span, cur_n = load_rows(a.current)
    pri, pri_span, pri_n = load_rows(a.prior)
    yoy, yoy_span, yoy_n = load_rows(a.yoy) if a.yoy else ({}, (None, None), 0)
    for n, label in ((cur_n, "current"), (pri_n, "prior")):
        if n >= 25000:
            print(f"WARN {label} window hit the 25,000-row cap; some pages may be missing.")

    live, drift = [], []
    for post in reg.get("posts", []):
        if a.client and post.get("client") != a.client:
            continue
        if not (post.get("url") and post.get("publishedAt")):
            continue
        st = post.get("status")
        if st not in KNOWN_STATUS:
            drift.append(f"{post.get('slug')} (status '{st}')")
            continue
        if st in LIVE_EXCLUDED:
            continue
        live.append(post)

    print(f"Windows: current {cur_span[0]}..{cur_span[1]} · prior {pri_span[0]}..{pri_span[1]}"
          + (f" · year earlier {yoy_span[0]}..{yoy_span[1]}" if a.yoy else " · year earlier not pulled"))
    if a.yoy and not yoy_n:
        print("WARN year-earlier window returned no rows: seasonality is not checked for any post.")
    elif not a.yoy:
        print("WARN year-earlier window not pulled: seasonality is not checked for any post.")
    print(f"Live posts (url + publishedAt): {len(live)}")

    results, comparable = [], []
    for post in live:
        key = norm(post["url"])
        c, p = cur.get(key), pri.get(key)
        r = {"slug": post["slug"], "published": post["publishedAt"], "c": c, "p": p}
        if not c and not p:
            r["verdict"] = ("no Search Console rows in either window: not showing in search, or the URL"
                            " differs from the registry. Check it with URL Inspection")
        else:
            # A missing page row means no impressions recorded for that URL in the window.
            # It is counted as 0 so a page that vanished from search shows up, and labelled.
            r["missing"] = [w for w, m in (("current", c), ("prior", p)) if not m]
            c = c or {"clicks": 0, "impressions": 0, "position": None}
            p = p or {"clicks": 0, "impressions": 0, "position": None}
            r.update(c=c, p=p, imp=pct(c["impressions"], p["impressions"]), clk=pct(c["clicks"], p["clicks"]))
            if p["impressions"] < IMPRESSION_FLOOR:
                r["verdict"] = "insufficient volume to judge"
            else:
                comparable.append(r)
        results.append(r)

    portfolio = len(comparable) >= MIN_PORTFOLIO
    med_imp = statistics.median(r["imp"] for r in comparable) if comparable else None
    clk_rows = [r["clk"] for r in comparable if r["p"]["clicks"] >= CLICK_FLOOR and r["clk"] is not None]
    med_clk = statistics.median(clk_rows) if clk_rows else None
    mode = (f"two-condition (median impressions {med_imp:+.1f}%" + (f", median clicks {med_clk:+.1f}%" if med_clk is not None else "") + ")"
            if portfolio else f"condition 1 only ({len(comparable)} comparable posts, under {MIN_PORTFOLIO})")
    print(f"Trigger mode: {mode}")

    for r in comparable:
        c, p = r["c"], r["p"]
        hits = []
        if r["imp"] is not None and r["imp"] <= DECLINE:
            hits.append(("impressions", r["imp"], med_imp))
        if p["clicks"] >= CLICK_FLOOR and r["clk"] is not None and r["clk"] <= DECLINE:
            hits.append(("clicks", r["clk"], med_clk))
        if portfolio:
            hits = [h for h in hits if h[2] is None or h[1] <= h[2] - MEDIAN_MARGIN]
        if not hits:
            r["verdict"] = "no decay"
            continue
        y = yoy.get(norm(next(x["url"] for x in live if x["slug"] == r["slug"])))
        yoy_note = None
        if a.yoy:
            if r["published"] > yoy_span[0]:
                yoy_note = "published after the year-earlier window; seasonality can't be checked"
            elif not y:
                yoy_note = "no rows a year earlier; seasonality not checked"
            else:
                metric = hits[0][0]
                yc = pct(c[metric], y[metric])
                if yc is not None and yc >= SEASONAL_YOY:
                    r["verdict"] = f"seasonal: {metric} down vs prior 28 days but {yc:+.1f}% vs a year earlier"
                    continue
                yoy_note = f"{metric} {yc:+.1f}% vs a year earlier" if yc is not None else None
        pattern, fixes = diagnose(c, p)
        r["verdict"] = f"DECAY · {pattern} · refresh fixes it: {fixes}"
        r["yoy_note"] = yoy_note

    def fmt(m, window, r):
        if window in r.get("missing", []):
            return "no rows (counted as 0)"
        return f"{m['clicks']} clicks, {m['impressions']} impr, pos {m['position']}"

    order = {"DECAY": 0, "seasonal": 1}
    for r in sorted(results, key=lambda r: (order.get(r["verdict"].split(" ")[0].rstrip(":"), 2), r["slug"])):
        print(f"\n{r['slug']}  (published {r['published']})\n  {r['verdict']}")
        if r.get("c") or r.get("p"):
            print(f"  current: {fmt(r['c'], 'current', r)}\n  prior:   {fmt(r['p'], 'prior', r)}")
        if r.get("yoy_note"):
            print(f"  {r['yoy_note']}")
    if drift:
        print("\nSkipped, status outside the state contract: " + ", ".join(drift))


if __name__ == "__main__":
    sys.exit(main())
