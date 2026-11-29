# Email Deliverability

<p align="center">
  <img src="../../docs/media/email-deliverability/front.svg" alt="Email Deliverability card front: Finds why your email lands in spam, then fixes it." width="48%">
  <img src="../../docs/media/email-deliverability/back.svg" alt="Email Deliverability card back: audits a domain's email records, checks a real message from every sender, tests inbox versus spam, and fixes DNS in a safe order with each change approved" width="48%">
</p>

> **TL;DR:** Give it a domain. It checks SPF, DKIM, DMARC and the rest, finds every service that sends email as you and whether it really authenticates, tests whether your mail lands in the inbox or spam with real sends, and walks you through the fixes at your actual DNS host. If it has access, it makes the changes itself, each one approved by you first.

## Say this

`our emails go to spam` · `are my emails landing` · `check our SPF, DKIM and DMARC` · `set up email for a new domain` · `set up a cold email domain` · `someone is spoofing our domain` · `are we on a blocklist` · `Gmail sender requirements`

## How it runs

```mermaid
flowchart LR
    D["1 · Discover<br/><i>DNS + access, before asking</i>"] --> I["2 · Interview<br/>only what's unknown"]
    I --> M["3 · Map every sender<br/>real delivered headers"]
    M --> R["4 · Report"]
    R --> F["5 · Fix<br/>approved, in safe order"]
    F --> V["6 · Verify<br/>DNS · headers · placement"]
    V --> W["7 · Monitor<br/>DMARC reports · blocklists"]

    classDef gate fill:#3D2410,stroke:#1D1A16,color:#F6F1E7
    classDef step fill:#FBEAD5,stroke:#1D1A16,color:#1D1A16
    classDef out fill:#F6F1E7,stroke:#1D1A16,color:#1D1A16,stroke-width:3px
    class D gate
    class I,M,R,F,V step
    class W out
```

Not every request needs all seven. "Why is this one email in spam?" might be steps 3 and 6.

## What you get

A one-page report: the verdict in one sentence, the top three fixes in order, then a sender table built from real delivered messages. Example for a fictional plumbing company:

```markdown
**Verdict:** Your invoices fail DMARC because the billing tool signs as itself, not as you.

**Fix first**
1. Delete the second DMARC record. With two, DMARC isn't applied at all.
2. Turn on the custom sending domain in the billing tool.
3. Keep DMARC at p=none with reports for a month before tightening.

| Sender | Sends from | SPF domain | DKIM d= | Aligned? | Fix |
|---|---|---|---|---|---|
| Google Workspace | staff@acmeplumbing.example | acmeplumbing.example | acmeplumbing.example | Yes | None |
| Billing tool | billing@acmeplumbing.example | billingtool.example | billingtool.example | **No** | Custom sending domain |
```

<sub>Fictional business and domains. Each problem in the real report carries a line citing the RFC or provider rule it comes from.</sub>

## The fix order

Tightening before every sender aligns is how a business blocks its own invoices, so fixes go in this order:

1. Fix what breaks authentication for everyone now: duplicate SPF or DMARC records, SPF over 10 lookups, SPF ending in `+all`
2. Make every legitimate sender align
3. Publish one DMARC record at `p=none` with reports
4. Watch reports for at least a month
5. Step to `quarantine`, then decide on `reject`, with real calendar dates
6. Optional: MTA-STS, TLS-RPT, BIMI

## Ground rules

| Rule | Why |
|---|---|
| **Read-only until approved** | Every DNS change, test send or platform setting is shown first and waits for a yes |
| **Before and after** | The current record is saved before anything is touched, so it can be restored |
| **Never guess a record value** | Values come from the vendor's setup screen or docs, not memory |
| **Cite the rule** | Google, Yahoo, Microsoft and RFC requirements are quoted with links in `references/sources.md` |
| **Open rates aren't placement** | Only seed tests to real mailboxes show inbox versus spam |
| **Secrets stay secret** | Keys are referred to by variable name, never printed |

## Stat sheet

| | |
|---|---|
| **Input** | A domain you name (never guessed from the project or your email) |
| **Checks** | SPF, DKIM, DMARC, MX, MTA-STS, TLS-RPT, BIMI, sending subdomains, blocklists |
| **Uses** | Whatever access exists: DNS APIs and MCPs, Gmail, browser automation, or click-by-click steps |
| **Cold email** | Honest about what providers actually say; a separate domain is labeled a judgment call |
| **Ships with** | 5 scripts (`check_domain.py`, `check_headers.py`, `parse_dmarc_reports.py`, `check_blocklists.py`, `access_inventory.py`), 4 references, sample inputs, evals |

## Plays well with

- **[website-audit](../website-audit/)**: the site side of the same business

---

<sub><a href="../../README.md#skill-index">← All skills</a> · <a href="SKILL.md">Read the SKILL.md</a></sub>
