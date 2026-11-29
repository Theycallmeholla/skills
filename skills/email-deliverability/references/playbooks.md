# Fix playbooks

Each recipe: when it applies, the fix, and why it's ordered the way it is. Citations point to `sources.md` sections (quoted primary sources). Where something is judgment rather than a published rule, it says so.

Contents:
1. Duplicate SPF records
2. SPF over 10 lookups
3. Duplicate DMARC records
4. A sender doesn't align
5. Publishing DMARC for the first time
6. Moving DMARC to enforcement
7. Subdomains and parked domains
8. MTA-STS and TLS-RPT
9. BIMI
10. Reverse DNS (PTR) on your own mail server
11. Marketing mail: one-click unsubscribe
12. Separating mail streams, and cold outreach
13. A new sending domain: warm-up
14. Blocklisted
15. Rollback

---

## 1. Duplicate SPF records

**When:** `check_domain.py` reports 2+ `v=spf1` records at the same name.

**Why it's urgent:** more than one record is a permerror for every message (RFC 7208 §3.2, §4.5, `sources.md` §5), so SPF fails for all senders, not just the newest one.

**Fix:** merge into one record. Keep every mechanism a live sender still needs, drop duplicates, keep a single `all` at the end.

```
before:  v=spf1 include:_spf.google.com ~all
         v=spf1 include:sendgrid.net ~all
after:   v=spf1 include:_spf.google.com include:sendgrid.net ~all
```

Ask before dropping any include: "Is SendGrid still in use?" A dead include costs a lookup; a wrongly removed one breaks a sender.

## 2. SPF over 10 lookups

**When:** lookup count > 10 (permerror, RFC 7208 §4.6.4). At 8 to 10 there's no room for the next tool.

**Fixes, in order of preference:**

1. **Remove includes for services no longer used.** Confirm each with the user.
2. **Move a sender's bounce domain off the root.** Most ESPs offer a custom return-path/bounce subdomain (for example `bounce.example.com` or `mail.example.com`). SPF is then checked against that subdomain's own record, not the root's, so its include leaves the root record. DMARC still aligns under relaxed alignment (same organizational domain; `sources.md` §6a, SPF 3.1.2 example).
3. **Rely on DKIM for that sender.** Gmail only needs SPF or DKIM to align (`sources.md` §1, DMARC alignment). A sender that signs DKIM as your domain doesn't strictly need to be in the root SPF. But Gmail bulk senders need both SPF and DKIM to pass, and Microsoft's high-volume rule says both must pass (`sources.md` §1, §4). A custom return-path (fix 2) keeps SPF passing on the sender's own subdomain, so fix 2 is usually better.
4. **Flattening** (replacing includes with the IPs they resolve to). Last resort. Vendors change their IP ranges without telling you; a flattened record goes stale silently. If you use it, schedule re-checks.

Never replace `~all` with `+all` or drop the `all` to "fix" SPF.

## 3. Duplicate DMARC records

**When:** 2+ `v=DMARC1` records at `_dmarc.<domain>`.

**What it does:** all of them are discarded, so the domain has no DMARC: no policy, no reports (RFC 9989 §4.10; RFC 7489 §6.6.3 said the same; `sources.md` §6). Headers show no `dmarc=` result, or `dmarc=none`.

**The trap:** if one of the duplicates says `p=reject`, collapsing to that one switches enforcement on overnight for a domain that has effectively had none. Any unaligned sender starts bouncing.

**Fix:**
1. Map every sender first (SKILL.md step 3).
2. Replace both with one record at `p=none` with `rua=` reporting.
3. Then follow recipe 6 to reach enforcement.

If every sender is already confirmed aligned from real headers, collapsing straight to `quarantine` is defensible; say that it's a judgment call and let the user choose.

## 4. A sender doesn't align

**When:** `check_headers.py` says NOT aligned; typically DKIM `d=` is the vendor's domain and SPF checked the vendor's bounce domain.

**Fix:** turn on the vendor's own-domain authentication (names vary: "domain authentication", "authenticated domain", "custom sending domain", "dedicated sending domain", "branded sending domain"). The vendor's screen gives the account-specific records; `senders.md` says where the screen is for each vendor. Add the records, click verify in the vendor, then send a new test and re-run `check_headers.py`.

**If the vendor can't sign as your domain:** send that stream from a subdomain with its own SPF, DKIM and DMARC, or from the vendor's domain. Microsoft's guidance for that case: "Consider a subdomain strategy" (`sources.md` §14).

**Common miss:** the domain shows "verified" in the vendor, but the From address or sender profile in use isn't attached to it. Check per-sender settings.

## 5. Publishing DMARC for the first time

```
_dmarc.example.com  TXT  "v=DMARC1; p=none; rua=mailto:dmarc-reports@example.com"
```

- `v=DMARC1` must be first (RFC 9989 §4.7).
- `rua=` is what makes reports arrive. Without it, receivers "MUST NOT generate aggregate feedback reports" (`sources.md` §6b).
- If `rua` points at a different domain (a reporting service), that domain must publish `example.com._report._dmarc.<their domain>`. Reporting services normally do this when you add the domain in their dashboard. `check_domain.py` checks it.
- `p=none` meets Gmail's, Yahoo's and Microsoft's bulk-sender minimum (`sources.md` §1, §3, §4).
- Leave `adkim`/`aspf` at their default of relaxed unless there's a reason for strict.
- `pct` was removed in RFC 9989 (replaced by `t=`). Receivers ignore unknown tags, and some vendor docs (Google's BIMI page) still ask for `pct=100`, so including `pct=100` is harmless (`sources.md` §6b, §10).

## 6. Moving DMARC to enforcement

**Precondition:** every legitimate source passes in the aggregate reports (`parse_dmarc_reports.py`). RFC 9989 §5.1.6: unaligned legitimate streams "MUST be addressed prior to" enforcement.

**Sequence** (RFC 9989 §7.4, `sources.md` §6b; Microsoft: "none → quarantine → reject", §4):

1. `p=none` with reports, for **at least a month**.
2. `p=quarantine` for **an equally long period**; compare dispositions in the reports.
3. Decide on `p=reject`.

**Whether to go to reject at all:** RFC 9989 says domains "for general-purpose email SHOULD NOT deploy a DMARC policy of p=reject" and domains whose users might post to mailing lists SHOULD NOT publish it, because forwarding and mailing lists break SPF and can break the message. Domains that do publish reject "MUST NOT rely solely on SPF" and must DKIM-sign. So:

- A domain people send everyday mail from (staff mailboxes): `quarantine` is the defensible stopping point. Reject is the user's call once they understand the mailing-list trade-off.
- A domain used only by machines (receipts, notifications, marketing platforms), or a spoofing problem that quarantine isn't stopping: reject is reasonable once reports are clean.

Put real dates on each step in the report, and set a reminder with the user to re-read reports before each step.

`t=y` (RFC 9989 test mode) asks receivers to apply one level below the published policy. No primary source in `sources.md` says Gmail, Yahoo or Outlook.com have implemented RFC 9989 yet, so don't rely on `t=y` as a safety net; step `p` itself.

## 7. Subdomains and parked domains

- The org domain's DMARC record covers subdomains without their own record (RFC 9989 §4.10.1; Microsoft in `sources.md` §14). `sp=` sets a different policy for existing subdomains and `np=` for non-existent ones (RFC 9989 §4.7).
- Each sending subdomain needs its own SPF and DKIM (Microsoft, `sources.md` §14; Google: "If you use subdomains, you must add an SPF record for each subdomain", §11).
- **Domains that never send mail** (parked, redirect-only, old brands): publish records that say so, which stops spoofers using them:

```
example.net         TXT  "v=spf1 -all"
_dmarc.example.net  TXT  "v=DMARC1; p=reject; rua=mailto:dmarc-reports@example.com"
```

Source: Microsoft, "Scenario: Parked domains" (`v=spf1 -all`, https://learn.microsoft.com/en-us/defender-office-365/email-authentication-spf-configure) and "DMARC TXT records for parked domains" (`v=DMARC1; p=reject;`, https://learn.microsoft.com/en-us/defender-office-365/email-authentication-dmarc-configure), both fetched 2026-09-27. Microsoft notes rua/ruf "are arguably not needed in this scenario"; keeping `rua` shows you who is trying to spoof the domain. The mailing-list concern in recipe 6 doesn't apply to a domain nobody sends from. Remember the `_report._dmarc` authorization if `rua` points at a different domain (recipe 5).

## 8. MTA-STS and TLS-RPT

Protects mail **coming in** to the domain from being delivered over an unencrypted or intercepted connection. It isn't a deliverability fix for outgoing mail. It's worth doing after authentication is clean.

Pieces (RFC 8461, 8460; `sources.md` §8, §9):

1. `_mta-sts.<domain> TXT "v=STSv1; id=<1-32 letters/digits, change it whenever the policy changes>"`
2. A policy file served as `text/plain` at `https://mta-sts.<domain>/.well-known/mta-sts.txt` with a valid certificate for `mta-sts.<domain>`:
   ```
   version: STSv1
   mode: testing
   mx: <each MX host, or a *.suffix pattern>
   max_age: 604800
   ```
3. `_smtp._tls.<domain> TXT "v=TLSRPTv1; rua=mailto:tls-reports@<domain>"` so failures get reported.
4. Start at `mode: testing`, read TLS reports, then `enforce`.

`check_domain.py` checks all three and that every live MX matches an `mx:` line. **The dangerous case is `enforce` with the wrong MX list:** in enforce mode, senders "MUST NOT deliver the message to hosts that fail MX matching or certificate validation" (RFC 8461 §5). That happens after a mailbox-provider move if the policy still lists the old MX hosts, and senders that cached the old policy keep applying it for up to `max_age`. When moving mailbox providers, update the policy's `mx:` lines and change the TXT `id` before switching MX. A TXT record whose policy file doesn't load is treated as no policy by senders without a cached copy, so it's broken but not blocking; fix it or remove the TXT.

Hosting the policy file needs a web host for the `mta-sts` subdomain. Ask the user what they have (their website host, a static host, a Cloudflare Worker) rather than assuming.

## 9. BIMI

Shows the brand logo in supporting inboxes. Requirements for Gmail (`sources.md` §10): DMARC at `quarantine` or `reject` (with `pct=100` per Google's page), a VMC (needs a registered trademark; checkmark) or CMC, an SVG Tiny PS logo on HTTPS, and `default._bimi.<domain>`. The certificate costs money and the trademark route takes months. Mention it as an option once DMARC is at enforcement; don't lead with it.

## 10. Reverse DNS (PTR) on your own mail server

Only matters for servers the business runs itself (a VPS or cPanel box sending mail). ESPs handle their own. Gmail requires the sending IP's PTR to resolve to a hostname that resolves back to the same IP (`sources.md` §1). `check_headers.py` checks it. PTR is set by whoever owns the IP (the VPS/hosting company), usually in their control panel or by support ticket, not in the domain's DNS.

## 11. Marketing mail: one-click unsubscribe

Gmail: marketing and subscribed messages from bulk senders need `List-Unsubscribe` with an HTTPS URL plus `List-Unsubscribe-Post: List-Unsubscribe=One-Click` (RFC 8058), and a visible unsubscribe link; mailto alone doesn't count for Gmail; honor within 48 hours (`sources.md` §1). Yahoo accepts mailto but recommends the POST method (§3). Transactional mail is exempt. Most ESPs add these headers automatically for marketing sends; verify on a real message with `check_headers.py`.

## 12. Separating mail streams, and cold outreach

What the providers actually say (`sources.md` §14):

- **Microsoft:** use a subdomain (e.g. `marketing.example.com`) for mail sent through services you don't directly control, so problems there don't hit the main domain's reputation.
- **Yahoo:** segregate mail types by IP or DKIM domain.
- **Google:** separate by IP and by From address per message type; doesn't recommend separate domains, and **counts subdomains toward the primary domain's bulk total**.

**Cold outreach:** no provider page recommends a separate domain for cold email, and Google's guidelines say "Don't send messages to people who didn't sign up to get messages from you" (§1). Be straight with the user about that: cold email to Gmail users works against Google's stated guidelines, and the spam-rate thresholds (below 0.1%, never 0.3%, §1) are what decide whether it keeps landing.

If the user still runs outreach, isolating it from the main domain is a **judgment call**, not a published rule: a separately registered domain keeps complaints from outreach off the domain their invoices and staff mail depend on, which a subdomain doesn't fully do at Gmail (bulk counting and compliance roll up to the primary domain). If they go that way, set the outreach domain up completely: mailboxes, SPF, DKIM as that domain, DMARC with reports, a website or redirect to the main site, and warm-up (recipe 13). Low daily volume per mailbox, real personalization, easy opt-out, and stopping at the first sign of complaints are what keep it alive; don't invent specific numbers the sources don't give.

## 13. A new sending domain: warm-up

Mailbox providers judge a domain by its history; a new one has none. Start small and grow as the metrics stay clean.

Published figures: HighLevel's LC Email documents its own stages ("Stage 1 allows up to 100 per hour and 1,000 per day. Stage 2 increases to 300 per hour and 2,500 per day." and "A domain can take up to 4 weeks to warm up", `sources.md` §12). Those are that platform's limits, not a universal schedule. For other platforms, use the platform's own documented warm-up guidance, or label your schedule as judgment.

What to watch while ramping: Postmaster Tools spam rate and domain reputation (once there's enough volume for data to show), bounces, and seed placement tests.

## 14. Blocklisted

1. Confirm the listing with the list's own lookup (see `dns-hosts-and-tools.md`; some lists return special codes for queries made through public resolvers, which look like listings but aren't).
2. Identify which IP or domain is listed and who controls it. An ESP's shared IP is the ESP's problem to raise; the user's own server IP or domain is theirs.
3. Fix the cause before requesting removal (compromised account, a form bot sending through the site, a purchased list).
4. Request delisting through the list's own process.

## 15. Rollback

Before any DNS change, save the current value. If mail starts bouncing after a change:

1. Put back the saved value.
2. Look at the bounce text. Gmail's 5.7.26 and the 4.7.27–4.7.32 / 5.7.27–5.7.30 family, or Outlook.com's 550 5.7.515, point at authentication (`sources.md` §1, §4).
3. Re-run `check_domain.py` and `check_headers.py` on a new test message.

DNS caches keep the old value until the record's TTL runs out, so a rollback isn't instant either. For planned changes, lowering the TTL a day beforehand makes both the change and any rollback take effect faster.
