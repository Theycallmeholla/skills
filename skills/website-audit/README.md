# Website Audit

<p align="center">
  <img src="../../docs/media/website-audit/front.svg" alt="Website Audit card front: crawl a whole site, score it, prove each finding" width="48%">
  <img src="../../docs/media/website-audit/back.svg" alt="Website Audit card back: crawls a site, reads every screenshot including mobile, and scores it out of 100, with evidence you can use in outreach" width="48%">
</p>

> **TL;DR:** Give it a website and it crawls the pages, looks at every screenshot (phone size too), and scores the site out of 100. You get proof of what's broken, worst first, plus what's genuinely fine.

## Say this

`audit this site` · `run a website audit` · `what's broken on this site` · `check this prospect's website`

## What it's for

| | |
|---|---|
| **Whose site** | Someone else's, such as a lead's |
| **Goal** | Evidence you can show them |
| **Depth** | Up to ~10 pages, top 5 problems |
| **Output** | `audit_packet.json` + a short summary |

It isn't a launch check for a site you built. A sample of pages can't prove that forms arrive or tracking counts.

## How it runs

```mermaid
flowchart LR
    M["0 · Scope<br/>top ~10 pages"] --> A["1 · Crawl<br/><i>audit.mjs, Playwright</i>"]
    A --> B["2 · Read every screenshot<br/><i>mobile included</i>"]
    B --> S["3 · Score<br/>100 minus weights"]
    S --> O["4 · Packet and<br/>summary"]
    O --> V["5 · Re-check<br/>the top 3 findings"]
    V --> U["Report to you"]

    classDef gate fill:#0F7C8C,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#DCEFF1,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class M,V gate
    class A,B,S,O step
    class U out
```

The script measures what a script can (status codes, links, SEO tags, console errors, HTTPS, screenshots). Claude judges what it can't: design era, copy clarity, duplicated info, CTA strength, trust signals, mobile breakage. If the crawler is blocked, it falls back to fetching content and marks technical items "not verifiable".

## How the score works

| Severity | Weight | Meaning |
|---|---|---|
| **CRITICAL** | 15 | Actively losing customers or broken function: site down, broken forms, no mobile usability, SSL errors |
| **MAJOR** | 8 | Meaningfully hurting results: no HTTPS redirect, broken links on key pages, missing titles, dead CTA |
| **MINOR** | 3 | Polish: missing alt text, thin meta descriptions, no favicon |

**Score** = 100 minus the weights, floored at 0. **Grades:** A ≥ 90 · B ≥ 80 · C ≥ 65 · D ≥ 50 · F below 50.

## What you get

A portable packet that an outreach step can read directly:

```json
{
  "packet_type": "audit_packet",
  "domain": "example.com",
  "audited_at": "<ISO date>",
  "mode": "prospect",
  "score": 47,
  "grade": "F",
  "pages_crawled": 9,
  "top_findings": [
    {
      "severity": "CRITICAL",
      "category": "mobile",
      "finding": "Homepage nav unusable on mobile — links overlap the logo",
      "evidence": "screenshots/home-mobile.png",
      "sales_angle": "60%+ of local searches are mobile; their front door is broken for most visitors"
    }
  ],
  "all_findings": [ "...same shape, every finding..." ],
  "works_well": [ "things that are fine — keeps the audit honest and outreach credible" ],
  "screenshots_dir": "audit-example.com/screenshots"
}
```

<sub>Copied from the packet shape in <a href="SKILL.md">the SKILL.md</a>. The domain and numbers are placeholders.</sub>

Then a short summary: the grade, the top 3 to 5 findings each with its sales angle, and one sentence on what's genuinely fine.

## Stat sheet

| | |
|---|---|
| **Input** | A URL. Node with Playwright installable |
| **Output** | `audit_packet.json` + summary, plus `audit.json` and a `screenshots/` folder |
| **Checklist** | Availability and security, crawl health, SEO basics, mobile, performance, design and content |
| **Rule it lives by** | Never hand-guess what the script can measure; re-check the top 3 findings before reporting |
| **Won't** | Write outreach copy. That's a later step |
| **Repeat runs** | Can be set up weekly against a list of sites, reporting only regressions |
| **Ships with** | `scripts/audit.mjs` (Playwright crawler), `references/checklist.md` (every item with its severity, split into script-checked and judged) |

## Plays well with

- **[ui-oddity-scan](../ui-oddity-scan/)**: per-page oddities, in more depth
- **[ux-audit](../ux-audit/)**: friction across a whole flow
- **[fresh-eyes](../fresh-eyes/)**: where a first-time visitor gets confused
- **[conversion-audit](../conversion-audit/)**: whether a page serves its one action
- **[secret-shopper](../secret-shopper/)**: a regular customer tries the real tasks

## Not for

Signing off a site you built before launch, writing the outreach copy, per-page duplication detail ([ui-oddity-scan](../ui-oddity-scan/)), or flow-level usability ([ux-audit](../ux-audit/)). It calls those instead.

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
