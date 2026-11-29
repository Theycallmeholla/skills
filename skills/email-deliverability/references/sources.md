# Email deliverability: primary-source reference

## How to use this file

- Every fact below is quoted from a primary source: the provider's own help page, or the RFC text at rfc-editor.org. Each entry gives the URL, the fetch date, and any "last updated" or "modified" date the page shows.
- All fetches were made on **2026-09-27**. Pages were fetched directly (HTTP GET of the URL listed, HTML converted to plain text) so the quotes are verbatim. Where a URL redirected, both the requested URL and the final URL are listed.
- **Re-verify anything older than 6 months before relying on it for a client.** Mailbox-provider rules change without version numbers. Two changes during 2025-2026 are recorded here: Microsoft's May 2025 enforcement, and the DMARC RFC being replaced in May 2026.
- "NOT VERIFIED" means no primary source was retrieved for that point. Do not fill those gaps from memory.
- Quotes are exact. Text in [square brackets] is an editor's note, not a quote.

Status legend: **VERIFIED** (every point quoted from a primary source), **PARTIAL** (some points could not be found in the primary source), **NOT VERIFIED**.

---

## 1. Google (Gmail): email sender guidelines — VERIFIED

**Source A:** Email sender guidelines
- Requested: https://support.google.com/a/answer/81126?hl=en
- Final URL after redirect: https://support.google.com/mail/answer/81126?hl=en
- Fetched: 2026-09-27. The page shows no "last updated" date. Its "Sender requirements updates" table lists "Use a TLS connection for transmitting email | Dec. 2023".

**Source B:** Email sender guidelines FAQ
- Requested: https://support.google.com/a/answer/14229414?hl=en
- Final URL after redirect: https://support.google.com/mail/answer/14229414?hl=en
- Fetched: 2026-09-27. The page shows no "last updated" date.

### Scope
> "Starting in 2024, email senders must meet the requirements described here to send email to Gmail personal accounts. A personal Gmail account is an account that ends in @gmail.com or @googlemail.com." (A)

> "The Email sender guidelines don't apply to messages sent to Google Workspace accounts. Sender requirements and Google enforcement apply only when sending email to personal Gmail accounts." (B)

> "All senders, including Google Workspace users, must meet the requirements in our Email sender guidelines when sending messages to personal Gmail accounts. The requirements don't apply to Google Workspace inbound and intra-domain messages." (B)

### Bulk threshold (5,000 per day)
> "Important: If you send more than 5,000 messages per day to Gmail accounts, follow the Requirements for sending 5,000 or more messages per day." (A)

> "A bulk sender is any email sender that sends close to 5,000 messages or more to personal Gmail accounts within a 24-hour period. Messages sent from the same primary domain count toward the 5,000 limit." (B)

> "Sending domains: When we calculate the 5,000-message limit, we count all messages sent from the same primary domain. For example, every day you send 2,500 messages from solarmora.com and 2,500 messages from promotions.solarmora.com to personal Gmail accounts. You're considered a bulk sender because all 5,000 messages were sent from the same primary domain: solarmora.com." (B)

> "Senders who meet the above criteria at least once are permanently considered bulk senders." (B)

> "Bulk sender status doesn't have an expiration date. Email senders that have been classified as bulk senders are permanently classified as such." (B)

[Note: the wording varies across Google's own pages: "more than 5,000", "5,000 or more", and "close to 5,000 messages or more".]

### Requirements for ALL senders (verbatim list, A)
> "Starting February 1, 2024, all email senders who send email to Gmail accounts must meet the requirements in this section.
> - Set up SPF or DKIM email authentication for your sending domains.
> - Ensure that sending domains or IPs have valid forward and reverse DNS records, also referred to as PTR records.
> - Use a TLS connection for transmitting email.
> - Keep spam rates reported in Postmaster Tools below 0.3%.
> - Format messages according to the Internet Message Format standard, RFC 5322.
> - Don't impersonate Gmail From: headers. Gmail will begin using a DMARC quarantine enforcement policy, and impersonating Gmail From: headers might impact your email delivery."

### Requirements for senders of 5,000+ per day (verbatim list, A)
> "Starting February 1, 2024, email senders who send more than 5,000 messages per day to Gmail accounts must meet the requirements in this section.
> - Set up SPF and DKIM email authentication for your domain.
> - Set up DMARC email authentication for your sending domain. Your DMARC enforcement policy can be set to none.
> - Ensure that sending domains or IPs have valid forward and reverse DNS records, also referred to as PTR records.
> - Use a TLS connection for transmitting email.
> - Keep spam rates reported in Postmaster Tools below 0.30%.
> - Format messages according to the Internet Message Format standard, RFC 5322.
> - Don't impersonate Gmail From: headers. [...]
> - For direct email, the domain in the sender's From: header must be aligned with either the SPF domain or the DKIM domain. This is required to pass DMARC alignment.
> - Marketing messages and subscribed messages must support one-click unsubscribe, and include a clearly visible unsubscribe link in the message body."

> "We require that you set up these email authentication methods for your domain:
> - All senders: SPF or DKIM
> - Bulk senders: SPF, DKIM, and DMARC" (A)

> "Messages that aren't authenticated with these methods might be marked as spam or rejected with a 5.7.26 error." (A)

### DKIM key length (Gmail)
> "Important: Sending to personal Gmail accounts requires a DKIM key of 1024 bits or longer. For security reasons, we recommend using a 2048-bit key if your domain provider supports this." (A)

### DMARC alignment
> "For messages sent directly to personal Gmail accounts, the organizational domain in the sender From: header must be aligned with either the SPF organizational domain or the DKIM organizational domain. Although we require bulk senders to set up both SPF and DKIM authentication, only one of these needs to be aligned to meet the sender alignment requirements." (B)

> "DMARC alignment isn't required for forwarded or mailing list messages, which are sometimes referred to as indirect messages." (B)

> "To ensure reliable authentication, we recommend all senders fully align DMARC to both SPF and DKIM. It's likely that DMARC alignment with both SPF and DKIM will eventually be a sender requirement." (B)

### Spam rate thresholds
> "Keep spam rates reported in Postmaster Tools below 0.10% and avoid ever reaching a spam rate of 0.30% or higher." (A)

> "Spam rate is calculated daily. To help ensure messages are delivered as expected, senders should keep their spam rate below 0.1% and should prevent spam rates from ever reaching 0.3% or higher" (B)

> "The user-reported spam rate's impact on delivery is graduated, and rates of 0.3% or higher have an even greater negative impact on email inbox delivery. Even today, user-reported spam rates greater than 0.1% have a negative impact on email inbox delivery for bulk senders." (B)

> "Beginning June 2024, bulk senders with a user-reported spam rate greater than 0.3% will be ineligible for mitigation. [...] Bulk senders will be eligible for mitigation when their spam rates remain below 0.3% for 7 consecutive days." (B)

### One-click unsubscribe
> "To set up one-click unsubscribe for Gmail messages, include both of these headers in outgoing messages:
> List-Unsubscribe-Post: List-Unsubscribe=One-Click
> List-Unsubscribe: <https://solarmora.com/unsubscribe/example>" (A)

> "No. One-click unsubscribe is required only for marketing and promotional messages. Transactional messages are excluded from this requirement. Some examples of transactional messages are password reset messages, reservation confirmations, and form submission confirmations." (B)

> "List-Unsubscribe headers unsubscribe users directly by removing them from the mailing list. Other types of one-click unsubscribe, such as mailto and URL unsubscribe links, don't meet our one-click unsubscribe requirement." (B)

> "To meet our one-click unsubscribe requirement, you must use List-Unsubscribe email headers in all commercial, promotional messages, as described in RFC 8058 and in our Email sender guidelines, and include one HTTPS URL in the List-unsubscribe: header." (B)

> "we recommend that you fulfill unsubscribe requests within 48 hours" (B)

> "We don't automatically reject messages or mark messages as spam when they don't meet the one-click unsubscribe requirements [...] only bulk senders that meet all the requirements in our Email sender guidelines, including one-click unsubscribe, are eligible for mitigation." (B)

### PTR / forward-confirmed reverse DNS
> "Important: The sending IP address must match the IP address of the hostname specified in the Pointer (PTR) record." (A)

> "The public IP address of a sending SMTP server must have a corresponding PTR record that resolves to a hostname. This is called a reverse DNS lookup. The same hostname must also have an A (for IPv4) or AAAA (for IPv6) record that resolves to the same public IP address used by the sending server. This is called a forward DNS lookup." (A)

### TLS
> "Use a TLS connection for transmitting email." (A, listed for all senders and for bulk senders)

> "4.7.29 — Your email has been rate limited because you're not using a TLS connection. Gmail requires all bulk email senders to use TLS/SSL for SMTP connections." (B)

### Enforcement (FAQ)
> "Starting November 2025, Gmail is ramping up its enforcement on non-compliant traffic. Messages that fail to meet the email sender requirements will experience disruptions, including temporary and permanent rejections." (B)

The FAQ's enforcement table (B), verbatim rows:

| Sender requirement issue | Enforcement |
|---|---|
| From: header and authentication don't align | Temporary or Permanent Failure codes, or spam foldering |
| Messages aren't authenticated with both SPF and DKIM | Temporary or Permanent Failure codes, or spam foldering |
| Domain doesn't have valid forward and reverse DNS records | Temporary or Permanent Failure codes, or spam foldering |
| Messages aren't sent with TLS | Temporary or Permanent Failure codes, or spam foldering |
| Messages don't follow RFC 5322 format | Temporary or Permanent Failure codes, or spam foldering |
| Spam rate is greater than 0.3% | Delivery support or mitigations unavailable |
| DMARC record is missing (Minimum policy of none, p=none) | Delivery support or mitigations unavailable |
| Marketing and promotional messages are missing one-click unsubscribe | Delivery support or mitigations unavailable |
| Unsubscribe requests aren't honored within 48 hours | Delivery support or mitigations unavailable |

Error codes (B): 4.7.23 / 5.7.25 (PTR), 4.7.27 / 5.7.27 (SPF), 4.7.29 / 5.7.29 (TLS), 4.7.30 / 5.7.30 (DKIM), 4.7.31 (no DMARC record or no policy), 4.7.32 (From: not aligned with SPF or DKIM organizational domain).

> "A new domain is defined as any domain that hasn't sent more than 5,000 emails a day to personal Gmail accounts since January 1, 2024. While all bulk sending domains must comply with the requirements, the enforcement progression for new domains will be on an accelerated timetable." (B)

---

## 2. Google Postmaster Tools — VERIFIED (no numeric volume minimum is published)

**Sources:**
- A: "Set up Postmaster Tools" — https://support.google.com/mail/answer/9981691?hl=en (fetched 2026-09-27; https://support.google.com/mail/answer/6227174 redirects here)
- B: "Postmaster Tools dashboards" — requested https://support.google.com/a/answer/14668346?hl=en, final https://support.google.com/mail/answer/14668346?hl=en (fetched 2026-09-27)
- C: "Sender requirements & Postmaster Tools FAQ" — https://support.google.com/mail/answer/14289100?hl=en (fetched 2026-09-27)
- None of these pages shows a "last updated" date.

### What it shows
> "Postmaster Tools dashboards have detailed information about spam rate, reputation, message authentication, and delivery errors." (A)

> "Data in Postmaster Tools only applies to messages sent to personal Gmail accounts. A personal Gmail account is an account that ends in @gmail.com or @googlemail.com." (A)

Dashboards listed in (B), verbatim:
> "Compliance status — The Compliance status dashboard displays your compliance with the email sender requirements described in our Email sender guidelines.
> Spam rate — The Spam Rate dashboard displays the percent of your messages that recipients manually mark as spam in Gmail.
> IP Reputation — The IP Reputation dashboard displays the quality rating for the IP addresses you use to send email.
> Domain Reputation — The Domain Reputation dashboard displays the quality rating for the domains you use to send email.
> Feedback loop — The Feedback Loop dashboard displays email campaign messages that recipients have marked as spam.
> Authentication — The Authentication dashboard shows the percent of your email that passes SPF, DKIM, and DMARC authentication.
> Encryption — The Encryption dashboard shows the percent of your email that's sent over an encrypted SSL or TLS connection.
> Delivery errors — The Delivery Errors dashboard displays the percent of all authenticated messages (SPF or DKIM) that were rejected or that temporarily failed, compared to all authenticated messages."

> "The Compliance status dashboard data applies to primary domains only, not to subdomains. The dashboard uses data from subdomains to determine compliance, but provides status for primary domains only." (B)

Compliance items (B): "Compliance status for all senders — SPF and DKIM authentication; DNS records; Message formatting; Encryption; User-reported spam rate". "Compliance status only for bulk senders — DMARC authentication; One-click unsubscribe; Honor-unsubscribe".

> "To check the details of your DMARC authentication, use a third-party DMARC authentication tool from the internet." (C)

### Setup notes
> "Important: Add either the DKIM (d=) domain or the SPF (Return-Path) domain." (A)

> "To see dashboards for subdomains independently from the primary domain, add the subdomains to Postmaster Tools in the same way you add a primary domain. [...] If the primary domain is verified, you don't need to verify its subdomains." (A)

> "Postmaster Tools won't display information about your email until your domain is verified." (A)

### Volume minimum
**No numeric minimum is published** on pages A, B, or C. What the pages say:
> "Data might be missing if the total number of messages for a given day is too low. This is to protect users' privacy." (A)

> "To protect the privacy of Gmail users, dashboards might not include all data on days when your outgoing email volume is low." (B)

> "Typically, the data is updated within 24 hours but can take longer." (B)

> "To show in this dashboard, a minimum number of spam reports for the Feedback Loop ID is required." (B; the number is not given)

---

## 3. Yahoo sender requirements — VERIFIED

**Sources:**
- A: "Sender Requirements & Recommendations" — https://senders.yahooinc.com/best-practices/ (fetched 2026-09-27; no date shown)
- B: FAQs — https://senders.yahooinc.com/faqs/ (fetched 2026-09-27; no date shown)

### Bulk threshold
> "A "bulk" sender is classified as an email sender sending a significant volume of mail. We will not specify a volume threshold." (B)

> "For the purposes of enforcement, a "sender" is viewed at the authenticated domain or From header domain level." (B)

### Requirements for all senders (A, verbatim)
> "- Authenticate your mail
>   - Implement SPF or DKIM at a minimum
> - Keep spam complaint rates low
>   - Keep your spam rate below 0.3%
> - Have a valid forward and reverse DNS record for your sending IPs
> - Comply with RFCs 5321 and 5322"

### Requirements for bulk senders (A, verbatim)
> "- Authenticate your mail
>   - Implement both SPF & DKIM
>   - Publish a valid DMARC policy with at least p=none - DMARC must pass
>     - Including a "rua" tag, which is properly set up to receive reports, is strongly recommended to allow monitoring during initial setup
>     - Relaxed alignment is acceptable
>   - Ensure the domain in the From: header is aligned with either the SPF domain or the DKIM domain. This is required for DMARC alignment.
> - Support easy unsubscribe
>   - Implement a functioning list-unsubscribe header, which supports one-click unsubscribe for marketing and subscribed messages
>     - The Post (RFC 8058) method is highly recommended
>     - The mail-to: method is acceptable
>   - Have a clearly visible unsubscribe link in the email body - this may direct to a preference page
>   - Honor unsubscribes within 2 days
> - Keep spam complaint rates low
>   - Keep your spam rate below 0.3%
>   - Spam rate is calculated in our system based on mail delivered to the inbox - keep this in mind when referencing CFL data and calculating the rate in your own system
> - Have a valid forward and reverse DNS record for your sending IPs
> - Comply with RFCs 5321 and 5322"

[Note: Yahoo accepts the `mailto:` unsubscribe method. Gmail says mailto "don't meet our one-click unsubscribe requirement". Build for the stricter rule, which is Gmail's.]

### Other quoted points
> "Authenticate every email with DKIM (Domain Keys Identified Mail) with a minimum 1024-bit key length" (A)

> "These requirements apply for all domains and consumer email brands hosted by Yahoo Mail." (B, answering whether the rules apply to AOL)

> "Enforcement will begin in February 2024 [...] Note: Enforcement of the List-Unsubscribe policy will begin in June 2024." (B)

> "If you have a spoofing problem, you should be implementing a DMARC enforcement policy (p=quarantine or p=reject) regardless." (B)

---

## 4. Microsoft Outlook.com high-volume sender requirements — VERIFIED (the source contradicts itself on enforcement; see note)

**Sources:**
- A: Microsoft Community Hub blog, "Strengthening Email Ecosystem: Outlook's New Requirements for High‐Volume Senders" — https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730 (fetched 2026-09-27). The page shows "Apr 02, 2025", then "April 29th Update", then "Updated Apr 30, 2025 / Version 4.0".
- B: Microsoft Support, "Fix NDR error "550 5.7.515" in Outlook.com" — https://support.microsoft.com/en-us/outlook/fix-ndr-error-550-5-7-515-in-outlook-com (fetched 2026-09-27; no date shown)

### Scope and threshold
> "This applies to Outlook.com - our consumer service, which is supporting hotmail.com live.com and outlook.com consumer domain addresses." (A)

> "Today, we're announcing new requirements and best practices designed to strengthen email authentication for domains sending more than 5,000 emails per day." (A)

> "What defines a high volume (large) sender?
> - You send 5,000 or more email messages to Microsoft consumer email services.
> and
> - All of the messages use the same domain in the 5322.From address." (B)

[Note: B does not say "per day". A says "per day". Quote each as written.]

### Requirements
> "- SPF (Sender Policy Framework)
>   - Must Pass for the sending domain.
>   - Your domain's DNS record should accurately list authorized IP addresses/hosts.
> - DKIM (DomainKeys Identified Mail)
>   - Must Pass to validate email integrity and authenticity.
> - DMARC (Domain-based Message Authentication, Reporting, and Conformance)
>   - At least p=none and align with either SPF or DKIM (preferably both)." (A)

> "After you reach this threshold, we expect all messages from senders in the domain to meet all of the following email authentication requirements:
> - Publish SPF and DKIM records for the domain: Both SPF and DKIM checks must pass.
> - Publish a DMARC record for the domain: For example: Hostname: _dmarc TXT value: v=DMARC1; p=none
> - Messages from senders in the domain must pass DMARC validation: The SPF and/or DKIM record (at least one) must align with (effectively, "include" or "match") the domain in the 5322.From address." (B)

Hygiene recommendations (A): "Compliant P2 (Primary) Sender Addresses: Ensure the "From" or "Reply‐To" address is valid, reflects the true sending domain, and can receive replies." / "Functional Unsubscribe Links" / "List Hygiene & Bounce Management" / "Transparent Mailing Practices".

### Enforcement: the blog contradicts itself
> "After careful consideration [...] we have made a decision to reject messages that don't pass the required authentication requirements detailed above. The rejected messages will be designated as "550; 5.7.515 Access denied, sending domain [SendingDomain] does not meet the required authentication level." This change will state taking effect on May 5th as originally stated." (A, April 29 update)

> "After May 5th, 2025, Outlook will begin routing messages from high volume non‐compliant domains to the Junk folder, giving senders an opportunity to address any outstanding issues. NOTE: that in the future (date to be announced), non-compliant messages will be rejected to further protect users." (A, same page)

> "This error indicates your message was rejected because the domain in your 5322.From email address [...] didn't pass the required email authentication level for senders of large volumes of email to Microsoft consumer email services. [...] we now enforce stricter email authentication requirements for high-volume (large) email senders." (B)

[Note: B, the support article, treats rejection with 550 5.7.515 as current. A still carries both the "reject" and the "Junk first" paragraphs.]

### Other FAQ answers from A
> "If you exceed 10 DNS lookups, your SPF check might fail."
> "We send RUA to the addresses specified in your DMARC record. [...] We don't have plans to send RUF."
> "Will adding to safe senders list bypass the new enforcement? — No. Safe Sender list won't be honored."
> "We advise moving gradually (none → quarantine → reject) to avoid unintended mail loss."

---

## 5. SPF, RFC 7208 — VERIFIED

**Source:** https://www.rfc-editor.org/rfc/rfc7208.txt (fetched 2026-09-27). Dated April 2014, Proposed Standard. The status page https://www.rfc-editor.org/info/rfc7208 (fetched 2026-09-27) says: "This RFC was updated, see RFC 7372, RFC 8553, RFC 8616." It is not obsoleted.

### 10 DNS-lookup limit (Section 4.6.4)
> "The following terms cause DNS queries: the "include", "a", "mx", "ptr", and "exists" mechanisms, and the "redirect" modifier. SPF implementations MUST limit the total number of those terms to 10 during SPF evaluation, to avoid unreasonable load on the DNS. If this limit is exceeded, the implementation MUST return "permerror". The other terms -- the "all", "ip4", and "ip6" mechanisms, and the "exp" modifier -- do not cause DNS queries at the time of SPF evaluation [...] and their use is not subject to this limit."

> "the evaluation of each "MX" record MUST NOT result in querying more than 10 address records -- either "A" or "AAAA" resource records. If this limit is exceeded, the "mx" mechanism MUST produce a "permerror" result."

### Void-lookup limit (Section 4.6.4)
> "there may be cases where it is useful to limit the number of "terms" for which DNS queries return either a positive answer (RCODE 0) with an answer count of 0, or a "Name Error" (RCODE 3) answer. These are sometimes collectively referred to as "void lookups". SPF implementations SHOULD limit "void lookups" to two. An implementation MAY choose to make such a limit configurable. In this case, a default of two is RECOMMENDED. Exceeding the limit produces a "permerror" result."

### Evaluation time (Section 4.6.4)
> "MTAs or other processors SHOULD impose a limit on the maximum amount of elapsed time to evaluate check_host(). Such a limit SHOULD allow at least 20 seconds. If such a limit is exceeded, the result of authorization SHOULD be "temperror"."

### More than one SPF record (Sections 3.2 and 4.5)
> "3.2. Multiple DNS Records — A domain name MUST NOT have multiple records that would cause an authorization check to select more than one record."

> "4.5. Selecting Records — [...] discard records that do not begin with a version section of exactly "v=spf1". [...] If the resultant record set includes no records, check_host() produces the "none" result. If the resultant record set includes more than one record, check_host() produces the "permerror" result."

### Permerror (Sections 2.6.7 and 8.7)
> "A "permerror" result means the domain's published records could not be correctly interpreted. This signals an error condition that definitely requires DNS operator intervention to be resolved. If the message is rejected during the SMTP transaction for this reason, the software SHOULD use an SMTP reply code of 550 and, if supported, the 5.5.2 enhanced status code"

### Record size (Section 3.4)
> "The published SPF record for a given domain name SHOULD remain small enough that the results of a query for it will fit within 512 octets."

[Note: Google's "Set up SPF" page (section 11) says "An SPF record can have up to 10 include: tags." The RFC limit is 10 DNS-querying terms in total, which counts include, a, mx, ptr, exists, and redirect, including those reached through nested includes. The RFC is the authority.]

---

## 6. DMARC, RFC 7489, and its replacement RFC 9989 — VERIFIED

### Headline: RFC 7489 is obsolete
The status page https://www.rfc-editor.org/info/rfc7489 (fetched 2026-09-27) says: "This RFC is now obsolete". The RFCs that replace it:

- **RFC 9989**, "Domain-Based Message Authentication, Reporting, and Conformance (DMARC)", **May 2026, Standards Track**. Header: "Obsoletes: 7489, 9091". https://www.rfc-editor.org/rfc/rfc9989.txt (fetched 2026-09-27)
- **RFC 9990**, "DMARC Aggregate Reporting", May 2026, Standards Track, "Obsoletes: 7489". https://www.rfc-editor.org/rfc/rfc9990.txt (fetched 2026-09-27)
- **RFC 9991**, "DMARC Failure Reporting", May 2026, Standards Track, "Obsoletes: 7489", "Updates: 6591". https://www.rfc-editor.org/rfc/rfc9991.txt (fetched 2026-09-27)

> "[RFC7489] was not the product of any IETF work stream but was instead published into the RFC Series by the Independent Submissions Editor and classified as an Informational RFC. This document, by contrast, is an Internet Standards Track document." (RFC 9989, Appendix C.1)

RFC 7489 is quoted first below, because receivers and vendor documentation still use its wording. RFC 9989 changes follow each point.

### 6a. RFC 7489 (fetched https://www.rfc-editor.org/rfc/rfc7489.txt, 2026-09-27; March 2015, Informational)

**Record location (6.1):**
> "Domain Owner DMARC preferences are stored as DNS TXT records in subdomains named "_dmarc". For example, the Domain Owner of "example.com" would post DMARC preferences in a TXT record at "_dmarc.example.com"."

**Identifier alignment (3.1):**
> "A Domain Owner would normally select strict mode if it wanted Mail Receivers to apply DMARC processing only to messages bearing an RFC5322.From domain exactly matching the domains those mechanisms will verify. Relaxed mode can be used when the operator also wishes to affect message flows bearing subdomains of the verified domains."

DKIM (3.1.1):
> "In relaxed mode, the Organizational Domains of both the [DKIM]-authenticated signing domain (taken from the value of the "d=" tag in the signature) and that of the RFC5322.From domain must be equal if the identifiers are to be considered aligned. In strict mode, only an exact match between both of the Fully Qualified Domain Names (FQDNs) is considered to produce Identifier Alignment."

> "Note that a single email can contain multiple DKIM signatures, and it is considered to be a DMARC "pass" if any DKIM signature is aligned and verifies."

SPF (3.1.2):
> "In relaxed mode, the [SPF]-authenticated domain and RFC5322.From domain must have the same Organizational Domain. In strict mode, only an exact DNS domain match is considered to produce Identifier Alignment."

> "if a message passes an SPF check with an RFC5321.MailFrom domain of "cbg.bounces.example.com", and the address portion of the RFC5322.From field contains "payments@example.com", the Authenticated RFC5321.MailFrom domain identifier and the RFC5322.From domain are considered to be "in alignment" in relaxed mode, but not in strict mode."

**Tags (6.3), verbatim excerpts:**
> "adkim: (plain-text; OPTIONAL; default is "r".) Indicates whether strict or relaxed DKIM Identifier Alignment mode is required by the Domain Owner. [...] r: relaxed mode; s: strict mode"

> "aspf: (plain-text; OPTIONAL; default is "r".) Indicates whether strict or relaxed SPF Identifier Alignment mode is required by the Domain Owner. [...] r: relaxed mode; s: strict mode"

> "p: Requested Mail Receiver policy (plain-text; REQUIRED for policy records). Indicates the policy to be enacted by the Receiver at the request of the Domain Owner. Policy applies to the domain queried and to subdomains, unless subdomain policy is explicitly described using the "sp" tag. [...] none: The Domain Owner requests no specific action be taken regarding delivery of messages. quarantine: The Domain Owner wishes to have email that fails the DMARC mechanism check be treated by Mail Receivers as suspicious. [...] reject: The Domain Owner wishes for Mail Receivers to reject email that fails the DMARC mechanism check. Rejection SHOULD occur during the SMTP transaction."

> "pct: (plain-text integer between 0 and 100, inclusive; OPTIONAL; default is 100). Percentage of messages from the Domain Owner's mail stream to which the DMARC policy is to be applied. [...] The purpose of the "pct" tag is to allow Domain Owners to enact a slow rollout enforcement of the DMARC mechanism."

> "rua: Addresses to which aggregate feedback is to be sent (comma-separated plain-text list of DMARC URIs; OPTIONAL). [...] If not provided, Mail Receivers MUST NOT generate aggregate feedback reports."

> "ruf: Addresses to which message-specific failure information is to be reported (comma-separated plain-text list of DMARC URIs; OPTIONAL). [...] If not provided, Mail Receivers MUST NOT generate failure reports."

> "sp: Requested Mail Receiver policy for all subdomains (plain-text; OPTIONAL). [...] It applies only to subdomains of the domain queried and not to the domain itself. Its syntax is identical to that of the "p" tag defined above. If absent, the policy specified by the "p" tag MUST be applied for subdomains. Note that "sp" will be ignored for DMARC records published on subdomains of Organizational Domains due to the effect of the DMARC policy discovery mechanism described in Section 6.6.3."

> "v: Version (plain-text; REQUIRED). [...] It MUST have the value of "DMARC1". [...] It MUST be the first tag in the list."

> "A DMARC policy record MUST comply with the formal specification found in Section 6.4 in that the "v" and "p" tags MUST be present and MUST appear in that order."

**Multiple DMARC records (6.6.3, step 5):**
> "5. If the remaining set contains multiple records or no records, policy discovery terminates and DMARC processing is not applied to this message."

### 6b. What RFC 9989 changes (fetched https://www.rfc-editor.org/rfc/rfc9989.txt, 2026-09-27)

**Alignment definitions (3.2.10). Same meaning, new wording:**
> "3.2.10.1. Relaxed Alignment — When the Author Domain (Section 3.2.2) has the same Organizational Domain (Section 3.2.14) as an Authenticated Identifier (Section 3.2.1), the two are said to be in relaxed alignment."
> "3.2.10.2. Strict Alignment — When the Author Domain (Section 3.2.2) is identical to an Authenticated Identifier (Section 3.2.1), the two are said to be in strict alignment."

**adkim / aspf (4.7):** unchanged. Both are still "OPTIONAL; default is "r"".

**p (4.7). Now RECOMMENDED instead of REQUIRED; a missing p is read as none:**
> "p: Domain Owner Assessment Policy (Section 3.2.8) (plain-text; RECOMMENDED for DMARC Policy Records). [...] If this tag is not present in an otherwise syntactically valid DMARC Policy Record, then the record is treated as if it included "p=none""

**sp (4.7). Now applies to existing subdomains only, with a new np tag for non-existent ones:**
> "sp: Domain Owner Assessment Policy for all subdomains of the given Organizational Domain (plain-text; OPTIONAL). [...] It applies only to existing subdomains of the message's Organizational Domain in the DNS hierarchy and not to the Organizational Domain itself. [...] If both the "sp" tag is absent and the "np" tag is either absent or not applicable, the policy specified by the "p" tag MUST be applied for subdomains."

> "np: Domain Owner Assessment Policy (Section 3.2.8) for non-existent subdomains of the given Organizational Domain (plain-text; OPTIONAL). [...] If the "np" tag is absent, the policy specified by the "sp" tag (if the "sp" tag is present) or the policy specified by the "p" tag (if the "sp" tag is not present) MUST be applied for non-existent subdomains."

**pct: REMOVED and replaced by t:**
> "C.5.2. Tags Removed — pct: Tag requesting application of the DMARC policy to only a percentage of messages. [...] rf: Tag specifying requested format of failure reports. ri Tag specifying requested interval between aggregate reports."

> "C.5.1. Tags Added — np: Policy for non-existent domains (imported from [RFC9091]). psd: Flag indicating whether a domain is a PSD. t: Replacement for some "pct" tag functionality."

> "Operational experience showed that the "pct" tag was usually not accurately applied, unless the value specified was either 0 or 100 (the default) [...] This version of the DMARC mechanism, therefore, introduces the "t" tag as shorthand for "testing", with the valid values of "y" and "n", which are meant to be analogous in their application by mailbox providers and intermediaries to the "pct" tag values "0" and "100", respectively." (Appendix A.6)

> "t: DMARC policy test mode (plain-text; OPTIONAL; default is "n"). [...] if the policy is "quarantine" and the value of the "t" tag is "y", a policy of "none" will be applied to failing messages; if the policy is "reject" and the value of the "t" tag is "y", a policy of "quarantine" will be applied to failing messages" (4.7)

**rua / ruf (4.7):** kept. Report formats moved to RFC 9990 (aggregate) and RFC 9991 (failure). "If the tag is not provided, Mail Receivers MUST NOT generate aggregate feedback reports for the domain." A related removal: "the ability to specify a maximum report size in the DMARC URI has been removed." (C.4)

**Multiple DMARC records (4.10, DNS Tree Walk):** still discarded.
> "Records that do not start with a "v" tag that identifies the current version of DMARC are discarded. If multiple DMARC Policy Records are returned for a single target, they are all discarded."

**Policy discovery: the Public Suffix List is replaced by a DNS Tree Walk:**
> "reliance on a PSL has been replaced by a technique called a "DNS Tree Walk"" (C.3)
> "a shortcut is built into the process so that Author Domains with more than eight labels do not result in more than eight DNS queries." (4.10)
> "These algorithm changes introduce the possibility of interoperability issues where a Domain Owner expects a DMARC Policy Record or an Organizational Domain to be identified by the Tree Walk process, but a Mail Receiver using an implementation of DMARC based on [RFC7489] and relying on a PSL might arrive at a different answer. This issue is entirely avoided by the use of strict alignment and publishing explicit DMARC Policy Records for all Author Domains used in an organization's email." (C.3)

**p=reject guidance (7.4, new):**
> "It is therefore critical that domains that publish "p=reject" MUST NOT rely solely on SPF to secure a DMARC pass and MUST apply valid DKIM signatures to their messages."
> "It is therefore critical that domains that host users who might post messages to mailing lists SHOULD NOT publish Domain Owner Assessment Policies of "p=reject". Any such domains wishing to publish "p=reject" SHOULD first take advantage of DMARC aggregate report data for their domain to determine the possible impact to their users, first by publishing "p=none" for at least a month, followed by publishing "p=quarantine" for an equally long period of time, and comparing the message disposition results."
> "this document makes explicit that domains for general-purpose email SHOULD NOT deploy a DMARC policy of "p=reject"." (C.6)

[Practical note, sourced from section 10: Google's BIMI page still requires `pct=100`, and Microsoft's DMARC configuration page (https://learn.microsoft.com/en-us/defender-office-365/email-authentication-dmarc-configure, ms.date 2026-07-03) still shows `pct=100` in its examples. Under RFC 9989, receivers ignore unknown or removed tags ("unknown tags MUST be ignored", 4.7), so leaving pct=100 in a record is harmless. pct=100 was also the RFC 7489 default. This file contains no primary source saying whether Gmail, Yahoo, or Outlook.com have implemented RFC 9989 yet.]

---

## 7. DKIM, RFC 6376 and RFC 8301 — VERIFIED

**Sources:**
- https://www.rfc-editor.org/rfc/rfc6376.txt (fetched 2026-09-27). September 2011, Internet Standard (STD 76). The status page https://www.rfc-editor.org/info/rfc6376 says: "This RFC was updated, see RFC 8301, RFC 8463, RFC 8553, RFC 8616."
- https://www.rfc-editor.org/rfc/rfc8301.txt (fetched 2026-09-27). January 2018, Standards Track, "Updates: 6376".

### Selector / _domainkey location (RFC 6376, 3.6.2.1)
> "All DKIM keys are stored in a subdomain named "_domainkey". Given a DKIM-Signature field with a "d=" tag of "example.com" and an "s=" tag of "foo.bar", the DNS query will be for "foo.bar._domainkey.example.com"."

### Key length (RFC 6376, 3.3.3; superseded by RFC 8301 below)
> "Signers MUST use RSA keys of at least 1024 bits for long-lived keys. Verifiers MUST be able to validate signatures with keys ranging from 512 bits to 2048 bits"
> "The practical constraint that large (e.g., 4096-bit) keys might not fit within a 512-byte DNS UDP response packet"

### Minimum key size (RFC 8301, 3.2, which updates RFC 6376 section 3.3.3)
> "Signers MUST use RSA keys of at least 1024 bits for all keys. Signers SHOULD use RSA keys of at least 2048 bits. Verifiers MUST be able to validate signatures with keys ranging from 1024 bits to 4096 bits, and they MAY be able to validate signatures with larger keys. [...] Verifiers MUST NOT consider signatures using RSA keys of less than 1024 bits as valid signatures."
> "DKIM signatures with insufficient key sizes (currently, rsa-sha256 with less than 1024 bits) have permanently failed evaluation"

### Algorithm (RFC 8301, 3.1)
> "Signers MUST sign using rsa-sha256. Verifiers MUST be able to verify using rsa-sha256. rsa-sha1 MUST NOT be used for signing or verifying."

---

## 8. MTA-STS, RFC 8461 — VERIFIED

**Source:** https://www.rfc-editor.org/rfc/rfc8461.txt (fetched 2026-09-27). September 2018, Proposed Standard. The status page https://www.rfc-editor.org/info/rfc8461 lists no updates and does not mark it obsolete.

### _mta-sts TXT record (3.1)
> "The MTA-STS TXT record is a TXT record with the name "_mta-sts" at the Policy Domain. For the domain "example.com", this record would be "_mta-sts.example.com". MTA-STS TXT records MUST be US-ASCII, semicolon-separated key/value pairs containing the following fields:
> o "v" (plaintext, required): Currently, only "STSv1" is supported.
> o "id" (plaintext, required): A short string used to track policy updates. This string MUST uniquely identify a given instance of a policy"

> "_mta-sts.example.com. IN TXT "v=STSv1; id=20160831085700Z;""

> ABNF: `sts-id = %s"id=" 1*32(ALPHA / DIGIT)` [so the id is 1 to 32 alphanumeric characters]

> "If the number of resulting records is not one, or if the resulting record is syntactically invalid, senders MUST assume the recipient domain does not have an available MTA-STS Policy"

### Policy file location (3.2)
> "the fixed "well-known" [RFC5785] path of ".well-known/mta-sts.txt" served by the Policy Host. The Policy Host DNS name is constructed by prepending "mta-sts" to the Policy Domain. Thus, for a Policy Domain of "example.com", the full URL is "https://mta-sts.example.com/.well-known/mta-sts.txt"."

> "When fetching a policy, senders SHOULD validate that the media type is "text/plain""

> "the Policy Host HTTPS server MUST present an X.509 certificate that is valid for the "mta-sts" DNS-ID [RFC6125] (e.g., "mta-sts.example.com")" (3.3)

### Policy fields (3.2)
> ""mode": One of "enforce", "testing", or "none""
> ""max_age": Max lifetime of the policy (plaintext non-negative integer seconds, maximum value of 31557600)."
> ""mx": Allowed MX patterns. [...] If a policy specifies more than one MX, each MX MUST have its own "mx:" key"

Example policy (verbatim):
```
version: STSv1
mode: enforce
mx: mail.example.com
mx: *.example.net
mx: backupmx.example.com
max_age: 604800
```

### Modes (5)
> "1. "enforce": In this mode, Sending MTAs MUST NOT deliver the message to hosts that fail MX matching or certificate validation or that do not support STARTTLS.
> 2. "testing": In this mode, Sending MTAs that also implement the TLSRPT (TLS Reporting) specification [RFC8460] send a report indicating policy application failures (as long as TLSRPT is also implemented by the recipient domain); in any case, messages may be delivered as though there were no MTA-STS validation failure.
> 3. "none": In this mode, Sending MTAs should treat the Policy Domain as though it does not have any active policy; see Section 8.3, "Removing MTA-STS", for use of this mode value."

---

## 9. TLS-RPT, RFC 8460 — VERIFIED

**Source:** https://www.rfc-editor.org/rfc/rfc8460.txt (fetched 2026-09-27). September 2018, Proposed Standard. The status page https://www.rfc-editor.org/info/rfc8460 lists no updates and does not mark it obsolete.

> "These SMTP TLSRPT policies are distributed via DNS from the Policy Domain's zone as TXT records (similar to Domain-based Message Authentication, Reporting, and Conformance (DMARC) policies) under the name "_smtp._tls". For example, for the Policy Domain "example.com", the recipient's TLSRPT policy can be retrieved from "_smtp._tls.example.com"." (3)

> ""v": This document defines version 1 of TLSRPT, for which this value MUST be equal to "TLSRPTv1"."
> ""rua": A URI specifying the endpoint to which aggregate information about policy validation results should be sent [...] Two URI schemes are supported: "mailto" and "https". As with DMARC [RFC7489], the Policy Domain can specify a comma-separated list of URIs."

ABNF (verbatim):
```
tlsrpt-record     = tlsrpt-version 1*(field-delim tlsrpt-field)
                    [field-delim]
field-delim       = *WSP ";" *WSP
tlsrpt-field      = tlsrpt-rua /        ; Note that the
                    tlsrpt-extension    ; tlsrpt-rua record is
                                        ; required.
tlsrpt-version    = %s"v=TLSRPTv1"
tlsrpt-rua        = %s"rua="
                    tlsrpt-uri *(*WSP "," *WSP tlsrpt-uri)
```

> "If multiple TXT records for "_smtp._tls" are returned by the resolver, records that do not begin with "v=TLSRPTv1;" are discarded. If the number of resulting records is not one, senders MUST assume the recipient domain does not implement TLSRPT."

Examples (3.1, verbatim):
```
_smtp._tls.example.com. IN TXT \
        "v=TLSRPTv1;rua=mailto:reports@example.com"

_smtp._tls.example.com. IN TXT \
        "v=TLSRPTv1; \
        rua=https://reporting.example.com/v1/tlsrpt"
```

---

## 10. BIMI in Gmail — VERIFIED

**Sources:**
- A: "Set up BIMI" — requested https://support.google.com/a/answer/10911320?hl=en, final https://knowledge.workspace.google.com/admin/security/set-up-bimi?hl=en (fetched 2026-09-27; page says "Last updated 2026-09-24 UTC.")
- B: "Add a BIMI TXT record to your domain (detailed steps)" — requested https://support.google.com/a/answer/10911321?hl=en, final https://knowledge.workspace.google.com/admin/security/add-a-bimi-txt-record-to-your-domain-detailed-steps?hl=en (fetched 2026-09-27; "Last updated 2026-09-24 UTC.")

### Certificate type
> "BIMI requires third-party certification for your domain and logo. The third-party certification must be a Verified Mark Certificate (VMC) or a Common Mark Certificate (CMC)." (A)

> "In Gmail, you'll see a checkmark next to senders verified with a VMC. Non-Gmail web apps do not support this feature." (A)

> "To be eligible for a VMC, your logo must be trademarked with an intellectual property office that's recognized by VMC issuers. [...] The trademark process can take 6 to 12 months. For the most secure BIMI setup, we recommend getting a VMC whenever possible. If your logo isn't trademarked, you can set up BIMI using a logo that has a CMC." (A)

> "Gmail and other email clients support BIMI only with PEM files." (A)

### DMARC level required
> "To support BIMI, your domain's DMARC policy must use these DMARC record values:
> - The policy option (p) must be set to quarantine or reject. BIMI doesn't support DMARC policies that have the p option set to none.
> - The percent option (pct) must be set to 100. This value applies the DMARC policy to all outgoing mail (100 percent) from your domain." (A)

[Note: RFC 9989 removed `pct`; see 6b. Google's page, updated 2026-09-24, still states the pct=100 requirement.]

### Logo / SVG (Gmail-specific)
> "The image size must be a minimum height and width of 96 pixels." / "The image size must be specified in absolute pixels." (A)
> Recommendation: "The SVG file size should be 32 KB or smaller." (A)
> "SVG Tiny Portable/Secure (SVG Tiny PS) [...] baseProfile attribute: tiny-ps; version attribute: 1.2" (A)

### Record
> "Host: default._bimi.solarmora.com — Use default._bimi. followed by your own domain name." (B)
> "v=BIMI1;l=;a=https://images.solarmora.com/brand/certificate.pem" (A, PEM example)
> "After you add the record, it can take up to 48 hours for your logo to show in recipients' mailboxes." (A)
> "The web server that hosts your BIMI files must use the HTTPS protocol." (A)

---

## 11. Google Workspace: DKIM setup, default selector, SPF include — VERIFIED

**Sources:**
- A: "Set up DKIM" — requested https://support.google.com/a/answer/174124?hl=en, final https://knowledge.workspace.google.com/admin/security/set-up-dkim?hl=en (fetched 2026-09-27; "Last updated 2026-09-24 UTC.")
- B: "Set up SPF" — requested https://support.google.com/a/answer/10684623?hl=en, final https://knowledge.workspace.google.com/admin/security/set-up-spf?hl=en (fetched 2026-09-27; "Last updated 2026-09-24 UTC.")

[Note: Workspace admin help has moved from support.google.com/a to knowledge.workspace.google.com. The old answer IDs still redirect.]

### DKIM steps (A)
> "Important: In Google Workspace, after you turn on Gmail for your organization, you must wait 24–72 hours before you can get your DKIM key in the Admin console."
> "In the Google Admin console, go to Menu [>] Apps [>] Google Workspace [>] Gmail. [...] Click Authenticate email. [...] Click the Generate New Record button." [The ">" separators are editorial. The page shows the menu path as an icon trail.]
> "DKIM key bit length options: 2048—If your domain provider supports 2048-bit keys, select this option. [...] 1024—If your domain host doesn't support 2048-bit keys, select this option."
> "Important: Do not click Start Authentication yet. You'll do that later." (Step 1; the key is published in DNS in Step 2, then "Click Start authentication" in Step 3)
> "After adding a DKIM key, it can take up to 48 hours for DKIM authentication to start working."
> "You must get a unique DKIM key from the Admin Console for each domain."

### Default selector (A)
> "The default prefix selector is google. If you are using Google Workspace, this is the recommended option."
> "Host (Name, Hostname, Alias) — The string that makes up the TXT record name. For example: google._domainkey"

### SPF include (B)
> "If you use only Google Workspace to send email, copy this line of text: v=spf1 include:_spf.google.com ~all"
> "The ~all tag tells receiving servers to mark messages as spam if they're from servers that aren't listed in the SPF record. Google recommends you use ~all in your SPF record."
> "An SPF record can have up to 10 include: tags." [The RFC limit counts all DNS-querying terms; see section 5.]
> "If you use subdomains, you must add an SPF record for each subdomain."
> "It can take up to 48 hours for SPF authentication to start working."

---

## 12. HighLevel (LC Email) dedicated sending domain — PARTIAL

**Sources (all fetched 2026-09-27):**
- A: "Dedicated Email Sending Domains Overview & Setup" — https://help.gohighlevel.com/support/solutions/articles/48001226115-dedicated-email-sending-domains-overview-setup ("Modified on: Fri, 17 Apr, 2026 at 7:19 AM")
- B: "GoDaddy Dedicated Sending Domain Setu (LC Email)" [sic] — https://help.gohighlevel.com/support/solutions/articles/48001237513-godaddy-dedicated-sending-domain-setu-lc-email- ("Modified on: Tue, 30 Jun, 2026 at 4:23 AM")
- C: "Google Dedicated Sending Domain Setup (LC Email)" — https://help.gohighlevel.com/support/solutions/articles/48001240481-google-dedicated-sending-domain-setup-lc-email- ("Modified on: Tue, 30 Jun, 2026 at 3:59 AM")
- D: "Email Sending Guide: Email Best Practices & Email Warm Up" — https://help.gohighlevel.com/support/solutions/articles/155000001021-email-sending-guide-email-best-practices-email-warm-up ("Modified on: Tue, 30 Jun, 2026 at 6:47 PM")
- E: "Default Headers for Dedicated Sending Domains" — https://help.gohighlevel.com/support/solutions/articles/155000004428-default-headers-for-dedicated-sending-domains ("Modified on: Tue, 8 Sep, 2026 at 7:06 AM")
- F: "How Sender Domains Work in LC Email Campaigns" — https://help.gohighlevel.com/support/solutions/articles/155000007249-how-sender-domains-work-in-lc-email-campaigns ("Modified on: Tue, 30 Jun, 2026 at 11:02 PM")

### Setup path
> "Go to Settings → Email Services. Click the "Dedicated Domain and IP" tab. Click "Add Domain" to begin configuring. Enter the sub-domain you want to use for sending." (A)
> "You can create multiple sending domains and assign different ones for 1-to-1 emails, workflow emails, marketing campaigns, and payment/invoice emails." (A)
> "Propagation can take up to 24 hours. [...] Note: Multiple DKIM records for the same domain are not supported." (A)
> "Dedicated sending domains apply only to accounts on the LC Email system. Warm up any brand-new domain before emailing large lists to avoid poor deliverability." (A)

### DNS records requested: 5 records (SPF TXT, DKIM TXT, 2 MX, 1 CNAME)
> "You will add 5 DNS records in total: 2 TXT records, 2 MX records, and 1 CNAME record." (B; C says the same)

From B, verbatim values:
- SPF: "Paste the following SPF record value exactly as shown: v=spf1 include:mailgun.org ~all"
- DKIM: "Everyone's 2nd TXT record hostname and value is unique to their domain." Example hostnames: "Using a subdomain: mx._domainkey.helpdesk / Using the root domain: mailo._domainkey"
- MX: "mxa.mailgun.org" and "mxb.mailgun.org", "Set Priority to 10."
- CNAME: "The CNAME hostname is prefixed with email. followed by your subdomain prefix. [...] lc.companyname.com → enter email.lc [...] Points To — same for everyone: mailgun.org"

> "If you use Google Workspace or another email provider on your root domain, adding the root domain here will conflict with your existing MX records. Use a subdomain instead." (B)

### DMARC
The dedicated-domain setup screen does not list a DMARC record. It lists 5 records, none of them DMARC (B, C). DMARC appears separately as a best practice in D:
> "Best Practice 4 — Add Your DMARC Record [...] Type: TXT; Name: _dmarc; Content: v=DMARC1; p=reject" (D)
> "Use a From Email on the same organizational domain as your dedicated sending domain. If your sending domain is a subdomain (e.g., mail.company.com), you can use either name@company.com or name@mail.company.com" (D)

[Note: HighLevel's sample record is p=reject from the start. That conflicts with RFC 9989 7.4 (p=none for at least a month, then quarantine, before reject) and with Microsoft's "none → quarantine → reject" advice. Do not copy HighLevel's sample as-is.]

### Does it sign DKIM as the customer's domain? — NOT VERIFIED as an explicit statement
- What the pages show: the DKIM key's TXT record is published under the customer's own domain (hostname `mx._domainkey.<subdomain>`, B). E says: "Because the address comes from your authenticated sending domain, the email stays DMARC-compliant and is less likely to be rejected or flagged as spam."
- What they do not show: no page read says that the DKIM `d=` value equals the customer's domain. Confirm it from a real message header (`DKIM-Signature: d=`) before stating it to a client.
- On a shared (non-dedicated) domain the From is rewritten: "HighLevel keeps the From address you configured, but rewrites the sending address behind the scenes using a "plus" format: [...] test+gohighlevel.com@mg.msgsndr.com" (A). "Yes — recipients will see the refactored sending address (e.g., support+yourbusiness.com@mg.msgsndr.com) in their email client." (A)

### Warm-up numbers (D)
> "Stage 1 allows up to 100 per hour and 1,000 per day. Stage 2 increases to 300 per hour and 2,500 per day."
> "A domain can take up to 4 weeks to warm up."

---

## 13. Mailgun sending-domain DNS records — VERIFIED

**Sources:**
- A: "Domain Verification" — https://documentation.mailgun.com/docs/mailgun/user-manual/domains/domains-verify (fetched 2026-09-27; the page shows only the relative date "Last updated 6 months ago")
- B: "DKIM Security" — https://documentation.mailgun.com/docs/mailgun/user-manual/domains/dkim_security (fetched 2026-09-27; "Last updated 8 months ago")
- Tried and failed: https://help.mailgun.com/hc/en-us/articles/32884700912923-Domain-Verification-Setup-Guide returned HTTP 403. Nothing from it is used.

### Records table (A, verbatim)
| Type | Required | Purpose | Value |
|---|---|---|---|
| TXT | ✅ | "SPF (Sender Policy Framework): Sending server IP validation. This is used by most email providers." | `v=spf1 include:mailgun.org ~all` |
| TXT | ✅ | "DKIM (DomainKeys Identified Email): Like SPF, but uses cryptographic validation." | "Find this record in the "Domain Verification & DNS" section of the Mailgun control panel for your domain." |
| CNAME | ✅ | "Required for Mailgun to track clicks, opens, and unsubscribes." | `mailgun.org` |
| MX | ✅ | "Required for Mailgun to receive and route/store messages addressed to the domain." | `10 mxa.mailgun.org` / `10 mxb.mailgun.org` |

> "Verified domains are not subject to a sending limit of 300 emails per day" (A)
> "No more "sent via Mailgun.org" message in your emails" (A)
> "can take 24-48 hours for DNS changes to fully propagate" (A)

### DKIM options (B)
> "The feature works by adding two CNAME records to your domain's DNS settings. [...] Instead of storing the actual DKIM public key directly in your DNS as a TXT record, the CNAME records point to Mailgun's infrastructure where the keys are hosted." (Automatic Sender Security)
> "The host or name you provide to your DNS provider will look similar to pdk1._domainkey.my.domain.com and pdk2._domainkey.my.domain.com, while the target pointing back to Mailgun will resemble pdk1._domainkey.9d876.dkim1.mailgun.com and pdk2._domainkey.9d876.dkim1.mailgun.com."
> "Automatic Sender Security generates two 2048 bit DKIM selector records via TXT records, which are automatically rotated every 120 days by default. [...] The minimum interval for rotation is 5 days." [sic: the same page says CNAME above]
> "Mailgun supports signing messages with up to 3 DKIM keys."
> "You can choose the DKIM key length: either 1024 bit or 2048 bit." (manual keys)

---

## 14. Separate domains or subdomains per mail stream (marketing vs transactional) — PARTIAL

### Microsoft: YES, explicitly recommends a subdomain for bulk or third-party mail
**Source:** "Set up DMARC to validate email in Microsoft 365" — https://learn.microsoft.com/en-us/defender-office-365/email-authentication-dmarc-configure (fetched 2026-09-27; page metadata ms.date 2026-07-03)
> "For email services that aren't under your direct control (for example, bulk email services), use a subdomain (for example, marketing.contoso.com) instead of your main email domain (for example, contoso.com). You don't want issues with mail sent from those email services to affect the reputation of mail sent by users in your main email domain."
> "Unlike SPF and DKIM, the DMARC TXT record for a domain automatically covers all subdomains (including nonexistent subdomains) that don't have their own DMARC TXT record. [...] But, each subdomain requires an SPF and DKIM record for DMARC."
> "Can the service sign with your domain (d=contoso.com)? [...] No: Consider a subdomain strategy: Send from a subdomain (for example, sub.contoso.com). Publish a separate DMARC record for that subdomain."

Also from the Outlook.com blog (section 4, source A):
> "Can separate mail systems have unique DKIM selectors? — Yes. Managing multiple selectors (e.g., selector1, selector2) helps maintain clarity and isolate reputation concerns across various business units or campaigns."

### Google: separates by IP address and From address, not by domain. No "use a separate domain" statement was found.
From the Email sender guidelines (section 1, source A):
> "Ideally, send all messages from the same IP address. If you must send from multiple IP addresses, use a different IP address for each message type. For example, use one IP address for sending account notifications and a different IP address for sending promotional messages."
> "Messages of the same category should have the same From: email address. For example, messages from a domain called example.com might have From: addresses like: Sales receipt messages: sales@example.com; Promotional messages: deals@example.com; Account notification messages: alert@example.com"
> "Don't mix different types of content in the same message. For example, don't include promotions in sales receipt messages."

Relevant limits from Google's own pages:
- Subdomains do not escape bulk-sender counting: "every day you send 2,500 messages from solarmora.com and 2,500 messages from promotions.solarmora.com [...] You're considered a bulk sender because all 5,000 messages were sent from the same primary domain" (section 1, source B).
- Postmaster Tools can show subdomain dashboards separately (section 2, A), but "The Compliance status dashboard data applies to primary domains only, not to subdomains" (section 2, B).

Google pages read without finding a separate-domain recommendation: 81126, 14229414, 9981691, 14668346, 14289100, set-up-dkim, set-up-spf, set-up-dmarc (https://knowledge.workspace.google.com/admin/security/set-up-dmarc, fetched 2026-09-27).

### Yahoo (not asked for, recorded for completeness)
**Source:** https://senders.yahooinc.com/best-practices/ (fetched 2026-09-27)
> "Segregate Email types by IP or DKIM domain — Don't send bulk/marketing email from the same IPs you use to send user mail, transactional mail, alerts, etc. Each IP and DKIM domain has a reputation, which can impact the delivery of your email. [...] By segregating your email according to function, you help ensure that your mail receives the best delivery possible."

### Cold email specifically
None of the Google or Microsoft pages above mention cold, unsolicited, or outbound prospecting email, or separate domains for it. What they do say about unsolicited mail:
> "Don't send messages to people who didn't sign up to get messages from you." (Google, section 1 source A)
> "Don't purchase email addresses from other companies." (Google, section 1 source A)
> "Transparent Mailing Practices: Use accurate subject lines, avoid deceptive headers, and ensure your recipients have consented to receive your messages." (Microsoft, section 4 source A)

---

## 15. CAN-SPAM (US commercial email law), FTC compliance guide — VERIFIED (fetch-quote)

**Source:** "CAN-SPAM Act: A Compliance Guide for Business" — https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business (fetched 2026-09-27 via WebFetch; direct curl returned HTTP 403. Page date: "August 2023 (Edited January 2024)". Quotes came back through WebFetch's model, so re-read the page before quoting them to a client word for word.)

> "The law makes no exception for business-to-business email."
> "Your message must include your valid physical postal address. This can be your current street address, a post office box you've registered with the U.S. Postal Service, or a private mailbox you've registered with a commercial mail receiving agency..."
> "You must honor a recipient's opt-out request within 10 business days."
> "Each separate email in violation of the CAN-SPAM Act is subject to penalties of up to $53,088..."

[Scope: US law for commercial email. For recipients in other countries, other laws apply; not covered here. This is what the law says, not legal advice; for anything borderline, tell the user to ask their lawyer.]
