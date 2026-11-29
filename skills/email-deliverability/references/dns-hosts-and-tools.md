# DNS hosts, testing/monitoring tools, and blocklists

**How to use this file:** every fact below is quoted from the vendor's own page with its URL and fetch date (all fetched 2026-09-27). If a vendor page is older than 6 months from the day you use it, re-fetch it before telling a client anything. Account-eligibility rules and prices change often, so re-check those every time.

**Quote fidelity key**
- **(raw)**: the page's text was read directly, so the quote is word for word.
- **(fetch-quote)**: the fetch tool returned this inside quotation marks as page text. It is very likely exact, but it went through a summarizer.
- **(fetch-summary)**: the fetch tool paraphrased this. Re-read the page before relying on the exact wording.

---

## Part A: DNS hosts

### GoDaddy

**UI (TXT; CNAME/MX use the same page):** "Sign in to your GoDaddy Domain Portfolio." → "Select an individual domain to access the Domain Settings page." → "Select DNS to view your DNS records." → "Select Add New Record and then select TXT from the Type menu." → "Select Save to add your new record." (fetch-quote). Domain Protection: extra identity verification (SMS, authenticator app, or one-time password) is required (fetch-summary).
Source: https://www.godaddy.com/help/add-a-txt-record-19232, fetched 2026-09-27.

**API access eligibility (raw, from GoDaddy Help):**
- "All GoDaddy APIs are free to access and use. Domain-related APIs have usage limits to protect against abuse and ensure the availability of our systems."
- "Customers with at least one active domain in their account get access to the Domains API with a monthly usage limit of 20,000 API calls."
- "Customers with 50 or more domains active in their account get access to the Domains API and domain availability checks with a monthly usage limit of 20,000 API calls."
- "Customers who spend a monthly average of at least US$20 (or equivalent in local currency) get access to the Domains API and domain availability checks with a monthly usage limit of 20,000 API calls."
- Higher limits: "Unlock higher usage limits by purchasing a Discount Domain Club or Domain Appraisal plan." Tiers: Domain Pro 20,000 calls/month; Basic 100,000; Professional 250,000.

Source: https://www.godaddy.com/help/how-do-i-access-domain-related-apis-42424, fetched 2026-09-27.
> Note: this differs from the widely repeated 2024 rule ("10+ domains or Discount Domain Club for DNS APIs"). That rule came from a third-party news summary, not a GoDaddy page, and it is not what GoDaddy's help page says today. Trust the page above, dated at fetch.

**API technical:**
- Auth: "a **Personal Access Token (PAT)** passed as a Bearer token in the `Authorization` header". "Not all GoDaddy APIs accept PAT credentials. Some require a Classic Developer Key instead." Base: "Use `https://api.godaddy.com` only" (fetch-quote/summary). Source: https://developer.godaddy.com/getstarted
- DNS (v3): `GET /v3/domains/zones/{zone}/dns-records`, `POST /v3/domains/zones/{zone}/dns-records`, `PUT /v3/domains/zones/{zone}/dns-records/{recordId}`, `DELETE /v3/domains/zones/{zone}/dns-records/{recordId}`. Header `Authorization: Bearer $GODADDY_PAT`. Scopes `domains.domain:read`, `domains.dns:update`. TTL "Minimum 600 (10 min), maximum 86400 (24 hrs)". "PUT operations require all writable fields ... partial updates aren't supported" (fetch-summary). Source: https://developer.godaddy.com/en/docs/api-users/domains/manage/dns
- DNS (v1, still documented): paths under `/v1/domains/{domain}/records` with GET/PUT/PATCH/DELETE; auth "Bearer PAT, sso-key" (fetch-summary). Source: https://developer.godaddy.com/en/docs/references/rest/domains/v1/manage-dns. That the legacy `sso-key` is "scheduled for deprecation in 2026" comes from a search summary only: NOT VERIFIED on a fetched page.

### Cloudflare

**UI:** "In the Cloudflare dashboard, go to the **DNS Records** page. Select **Add record**. Choose a record **Type**. Complete the required fields...Select **Save**." (fetch-quote)
Source: https://developers.cloudflare.com/dns/manage-dns-records/how-to/create-dns-records/, fetched 2026-09-27.

**API:** `POST /zones/{zone_id}/dns_records` on `https://api.cloudflare.com/client/v4/` (base URL confirmed from the page's curl example, raw). Auth: API token `Authorization: Bearer <token>` (preferred), or legacy `X-Auth-Email` + `X-Auth-Key`. Required permission: `DNS Write` (fetch-summary). TXT: "quoted strings, auto-split if >255 bytes". "A/AAAA records cannot exist on the same name as CNAME records." (fetch-quote). No account-eligibility restriction is stated.
Source: https://developers.cloudflare.com/api/resources/dns/subresources/records/methods/create/, fetched 2026-09-27.

### Namecheap

**UI:** "choose **Domain List** on the left and click on the Manage button next to your domain" → "**Advanced DNS tab** ... click on the Add new record button" (fetch-quote). The domain must use "**BasicDNS**, **PremiumDNS** or **FreeDNS**". "The domain name itself should not be included in the Host field." (fetch-quote)
Source: https://www.namecheap.com/support/knowledgebase/article.aspx/317/2237/how-do-i-add-txtspfdkimdmarc-records-for-my-domain, fetched 2026-09-27.

**API (raw; WebFetch/curl got 403, read in a real browser):**
- Production: `https://api.namecheap.com/xml.response`. Sandbox: `https://api.sandbox.namecheap.com/xml.response`.
- Call syntax: `https://<service url>/xml.response?ApiUser=<api_username>&ApiKey=<api_key>&UserName=<nc_username>&Command=<cmd_name>&ClientIp=<clientIPaddress>`
- Eligibility: "to enable API access on the production environment, you must meet our requirements. If you don't meet any of our requirements but still wish to use our APIs in production, contact our support team". **The intro page does not list the requirements. NOT VERIFIED.** Do not quote a domain count or balance figure.
- Enable: "Profile > Tools menu" → "Business & Dev Tools" → "MANAGE next to Namecheap API Access".
- IP allowlist: "You should whitelist at least one IP before your API access will begin to work. Please keep in mind that only IPv4 addresses can be used."
- **Destructive gotcha (setHosts):** "All host records that are not included into the API call will be deleted, so add them in addition to new host records." and "We recommend you use HTTPPOST method when setting more than 10 hostnames." Always `getHosts` first and re-send every record.

Sources: https://www.namecheap.com/support/api/intro/ and https://www.namecheap.com/support/api/methods/domains-dns/set-hosts/, fetched 2026-09-27.

### AWS Route 53

**UI (raw):** Route 53 console → "In the navigation pane, choose **Hosted zones**." → "choose the name of the hosted zone" → "Choose **Create record**." → "Choose **Create records**." "Changes generally propagate to all Route 53 name servers within 60 seconds."
Source: https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resource-record-sets-creating.html, fetched 2026-09-27.

**API (raw):** `ChangeResourceRecordSets`: `POST /2013-04-01/hostedzone/{{Id}}/rrset/`. Actions `CREATE`, `DELETE`, `UPSERT`. "Change batches are considered transactional changes ... either makes all or none of the changes". Propagation check: `GetChange` returns `PENDING` then `INSYNC`. The page lists the AWS CLI and SDKs as clients. The request-signing method (SigV4) is not stated on the fetched pages: NOT VERIFIED. No account-eligibility restriction is stated.
Sources: https://docs.aws.amazon.com/Route53/latest/APIReference/API_ChangeResourceRecordSets.html, https://docs.aws.amazon.com/Route53/latest/APIReference/Welcome.html, fetched 2026-09-27.
Bonus: SES can write its own DKIM/MAIL FROM records into Route 53 ("Publish Records Using Route 53"). See senders.md.

### Squarespace Domains

**UI:** open the domains dashboard (https://account.squarespace.com/domains) → click the domain → "**DNS**" in the side panel → edit a record with the pencil. Re-authentication is required. Fields: "**Type**, **Name**, **Priority**, **TTL**, or **Data**" (fetch-quote/summary). Requirement: "your domain needs to be registered through Squarespace or connected through Nameserver Connect." (fetch-quote)
Source: https://support.squarespace.com/hc/en-us/articles/360002101888-Adding-DNS-records-to-your-domain, fetched 2026-09-27.

**API:** "The article does not mention any API for DNS changes" (fetch-summary). No Squarespace DNS API was found. NOT VERIFIED that none exists, only that this page names none. Plan on click-by-click instructions.

### Porkbun

**UI:** Domain Management → domain → Details (fetch-summary, from the API KB).

**API (raw, from Porkbun's LLM doc):**
- Base: `https://api.porkbun.com/api/json/v3`. Create: `POST /api/json/v3/dns/create/{domain}` with body `name`, `type`, `content`, `ttl`, `prio`, `notes`, `dryRun`. Also `dns/edit/{domain}/{id}`, `dns/editByNameType/{domain}/{type}/{subdomain}`, `dns/delete/...`, `dns/retrieve/{domain}`.
- Auth: "send `X-API-Key` / `X-Secret-API-Key` headers (preferred) or `apikey` / `secretapikey` in the JSON body. Create keys at https://porkbun.com/account/api"
- TTL: "Minimum is determined by account settings (typically 600)."
- **Per-domain opt-in (fetch-quote, KB):** "You still need to enable API access for each individual domain to be manipulated via the API." Path: Domain Management → Details → "API Access".
- **Silent no-op gotcha (raw):** "a DNS write is accepted and stored even when the domain is NOT delegated to our nameservers ... so the write changed nothing that resolves". Read the `warnings` field on every write, or call `GET /dns/preflight/{domain}` first.
- Porkbun also runs a hosted MCP at `https://mcp.porkbun.com/mcp` (raw, llms.txt).

Sources: https://porkbun.com/llms/dns, https://porkbun.com/llms.txt, https://kb.porkbun.com/article/190-getting-started-with-the-porkbun-api, https://porkbun.com/api/json/v3/documentation, fetched 2026-09-27.

### Hostinger

**UI:** hPanel "**Domains > Manage > DNS / Nameservers**" (fetch-quote). "Even if your domain's nameservers point to an external provider, you can still proactively manage your DNS records in Hostinger dashboard." (fetch-quote). Those edits only take effect if Hostinger's nameservers are authoritative.
Source: https://www.hostinger.com/support/1583249-how-to-manage-dns-records-at-hostinger/, fetched 2026-09-27.

**API:** Base `https://developers.hostinger.com`. Header `Authorization: Bearer YOUR_API_TOKEN`. Token generated in "hPanel → API" (fetch-quote; https://docs.hostinger.com/api-reference/overview, which developers.hostinger.com 301s to). Endpoints (raw): `GET /api/dns/v1/zones/{domain}`; `PUT /api/dns/v1/zones/{domain}`.
**Overwrite gotcha (raw):** "If true, resource records (RRs) matching name and type will be deleted and new RRs will be created, otherwise resource records' ttl's are updated and new records are appended." **"Default: true"**. For an SPF or TXT edit, send every TXT value at that name or set `overwrite:false`.
Sources: https://docs.hostinger.com/api-reference/endpoints/dns/zone/get-dns-records, https://docs.hostinger.com/api-reference/endpoints/dns/zone/update-dns-records, fetched 2026-09-27.

### cPanel / WHM Zone Editor

**UI:** "cPanel » Home » Domains » Zone Editor". Buttons "+ A Record," "+ CNAME Record," "+ MX Record," and "Manage". TXT and the other types are under Manage (fetch-quote). "Your hosting provider can enable or disable this interface in WHM's Feature Manager interface" (fetch-quote).
Source: https://docs.cpanel.net/cpanel/domains/zone-editor/, fetched 2026-09-27.
WHM equivalent: WHM » DNS Functions » DNS Zone Manager (exists per the docs sitemap, https://docs.cpanel.net/whm/dns-functions/dns-zone-manager/; page not fetched).

**API (raw, from cPanel's OpenAPI spec):** UAPI `DNS::mass_edit_zone`: "updates a DNS zone by allowing multiple records to be added, modified, or removed in a single call." "You cannot use this function to edit temporary domains."
- CLI: `uapi --output=jsonpretty --user=username DNS mass_edit_zone zone='example.com' serial='202001010100' remove=23 add='{"dname":"example","ttl":14400,"record_type":"A","data":["127.0.0.1"]}'`
- HTTP: `https://hostname.example.com:2083/cpsess##########/execute/DNS/mass_edit_zone?zone=example.com&serial=...`
- Server template `https://{host}:{port}/execute`, default port `2083`. Security scheme in spec: HTTP `basic`. The API-token header format is NOT VERIFIED (it came only from a search summary).
- Note: editing the cPanel zone changes nothing live unless the server is authoritative. Use `DNS::has_local_authority` (listed in the spec) to check.

Sources: https://api.docs.cpanel.net/specifications/cpanel.openapi/dns/dns-mass_edit_zone and the spec at https://api.docs.cpanel.net/_spec/specifications/cpanel.openapi.yaml, fetched 2026-09-27.

---

## Part B: Testing and monitoring services

### mail-tester.com
- **How a test works:** "We generate a random email address each time you access our port. You should send a message from your favourite Newsletter/email software to this email address. Once done, click on the Check your score button" (fetch-quote, FAQ).
- **Free limit:** "You can perform 3 tests for free within the last 24 hours" (fetch-quote). Retention: "accessible for 7 days with our free version or 30 days if you created an account" (fetch-quote).
- **Paid:** monthly plans 50 tests/$10, 500/$25, 2,000/$80, 7,500/$250. One-time packs from 10 tests/$5 up to 15,000/$700 (fetch-summary of the pricing table).
- **Retrieval:** web page. With an account, JSON: `https://mail-tester.com/username-address_you_want_to_mail?format=json` (fetch-quote). "Integrate mail-tester results in your own application either by using an iframe or our JSON API." (fetch-quote). The API needs an account.
- Sources: https://www.mail-tester.com/faq, https://www.mail-tester.com/manager/, https://www.mail-tester.com/api-documentation, fetched 2026-09-27.
- Status: VERIFIED

### MXToolbox
- **Measures:** DNS, SPF/DKIM/DMARC, blacklist lookups, monitors. "Free users receive one free monitor with access to the top 30 blacklists" (fetch-quote).
- **API:** base `https://api.mxtoolbox.com/api/v1/`. Auth: "include it as an `Authorization` header on every request. The format is a plain UUID — no 'Bearer' prefix required." Lookup: `GET api/v1/Lookup/{Command}/?argument={argument}` (fetch-quote). Free tier: "68 DNS API requests" (fetch-quote).
- **Pricing:** NOT VERIFIED. https://mxtoolbox.com/public/planupgrade.aspx, https://mxtoolbox.com/c/products/upgrade-matrix and https://mxtoolbox.com/c/products/mxtoolboxapi all returned no plan prices in extracted text (likely rendered client-side). Check in a browser.
- **Retrieval:** web page, API (JSON), and monitor alerts.
- Source: https://mxtoolbox.com/api/api-reference, fetched 2026-09-27.
- Status: PARTIAL (pricing)

### GlockApps
- **How it works:** you get "the unique id string and the test list". "Copy the provided id string ... paste the id in any place in the message Subject line or body." The seed list has "100+ email addresses". Results are Inbox, Tabs, Spam, and Missing ("percentage of the messages, which were not delivered to the seed email addresses") (fetch-quote). Retrieval: "return to GlockApps and click **'View Report'**" (fetch-quote). Web report.
- **Pricing (monthly, fetch-summary):** Free $0 (2 credits); Essential $59/mo (360); Growth $99/mo (1080); Enterprise $129/mo (1800). "API Access" is listed as a plan feature (fetch-summary). Which tiers include it is NOT VERIFIED.
- Sources: https://glockapps.com/tutorials/test-inbox-placement-and-test-spam-score/, https://glockapps.com/pricing/, fetched 2026-09-27.
- Status: VERIFIED (API tiering partial)

### Google Postmaster Tools
- **Coverage:** "Data in Postmaster Tools only applies to messages sent to personal Gmail accounts. A personal Gmail account is an account that ends in @gmail.com or @googlemail.com." (fetch-quote). Requires "a Google Account or a Google Workspace account". Verify ownership by "TXT or CNAME records". "Data might be missing if the total number of messages for a given day is too low." (fetch-quote)
- **Dashboards (fetch-quote):** Compliance status, Spam rate ("The percent of your messages that recipients manually mark as spam in Gmail"), IP Reputation, Domain Reputation, Feedback loop, Authentication, Encryption, Delivery errors.
- **Change underway (fetch-quote):** "All the dashboards in old Postmaster Tools are available in v2, with the exception of the Domain and IP Reputation dashboards, which will be retired." Dates: "Stay tuned for more information on timing."
- **API: yes.** "The Postmaster Tools API lets you gather statistics on bulk emails sent to Gmail users" (fetch-quote). v2 methods: `domains.domainStats.query`, `domainStats.batchQuery`, `domains.getComplianceStatus`. "The trafficStats resource has been replaced with domainStats." (fetch-quote). v1 is being retired, date not stated.
- **Cost:** none of the fetched pages states a price or says "free". NOT VERIFIED.
- Sources: https://support.google.com/mail/answer/9981691?hl=en, https://support.google.com/a/answer/14668346?hl=en, https://support.google.com/mail/answer/16594218?hl=en, https://developers.google.com/workspace/gmail/postmaster, https://developers.google.com/workspace/gmail/postmaster/guides/migration-v2, fetched 2026-09-27.
- Status: VERIFIED (cost not stated)

### Microsoft SNDS
- **Moved:** `https://sendersupport.olc.protection.outlook.com/snds/index` now returns **308 → `https://substrate.office.com/ip-domain-management-snds/snds`**. That page says: "This site is replacing the previous site at https://sendersupport.olc.protection.outlook.com/snds/" (fetch-quote).
- **Measures:** "Outlook.com Smart Network Data Services (SNDS) gives you the data you need to understand and improve your reputation at Outlook.com." It is IP-based (fetch-quote). Access: "log in with a Microsoft Account and then request access to the IPs for which you are responsible" (fetch-quote). You "view IP data and manage feedback loop settings from one convenient website" (fetch-quote). Access "expires 10 months after approval or migration" (fetch-summary).
- **Relevance:** IP-level, so it only helps when the client controls the sending IP (own server or dedicated IP). It is useless for shared-IP ESPs.
- **Cost:** not stated. NOT VERIFIED. Automated-data (CSV) URL: NOT VERIFIED on the new portal (login wall).
- Source: https://substrate.office.com/ip-domain-management-snds/snds, fetched 2026-09-27.
- Status: PARTIAL

### Yahoo Sender Hub / Complaint Feedback Loop
- **CFL:** "Once enrolled, you'll receive a report when recipients mark your emails as Spam." (fetch-quote). "The Complaint Feedback Loop program only supports DKIM-signed email and is a domain based service." (fetch-quote). Format: "ARF (Abuse Reporting Format)" (fetch-quote). Sign-up: create a Sender profile, add and verify the domain, enroll (fetch-summary). Delivered **by email** (ARF).
- **Old enrollments are dead:** "you will need to sign up for a Sender Hub account, add and verify your domains, and enroll them in the CFL via the new system." and "you will stop receiving ARF reports if you are not set up in the new database by August 1, 2024." (fetch-quote, FAQ)
- **Performance feeds:** the Placement Feed gives "metrics on how many emails from a sender domain are delivered to the inbox, spam, and folders. It also provides metrics for error and complaint counts." Access: "reach out to mail-questions@yahooinc.com to learn more about this program and the requirements to gain access." (fetch-quote)
- **Cost:** not stated. NOT VERIFIED.
- Sources: https://senders.yahooinc.com/complaint-feedback-loop/, https://senders.yahooinc.com/faqs/, https://senders.yahooinc.com/email-deliverability-performance-feeds/, fetched 2026-09-27.
- Status: VERIFIED (cost not stated)

---

## Part C: Blocklists (DNSBL / URI lists)

### Spamhaus (ZEN public mirrors, and DQS)
- **Public-resolver restriction:** free use requires "low-volume non-commercial use" (fetch-quote), and queries must not come from Amazon, Google, Quad9, Cloudflare or similar public DNS, or from IPs with generic rDNS (fetch-summary). Queries via public resolvers like 8.8.8.8 or Cloudflare are blocked because Spamhaus "can't determine the volume of queries you are making." (fetch-quote)
- **Error return codes (these are NOT listings):**
  - `127.255.255.252`: "Typing error in DNSBL Name"
  - `127.255.255.254`: "Query via public/open resolver/generic unattributable rDNS"
  - `127.255.255.255`: "Excessive Number of Queries"
  - "You need to check that no application uses these codes to reject email or for any other blocking." (fetch-quote)
- **Fix:** use the free Data Query Service (DQS) through a public resolver, or query the public mirrors "from a dedicated IP that has proper reverse and forward DNS" (fetch-quote).
- **ZEN listing codes (fetch-summary of the docs table):** 127.0.0.2 SBL; 127.0.0.3 CSS; 127.0.0.9 DROP; 127.0.0.4 XBL; 127.0.0.10 and 127.0.0.11 PBL; 127.0.0.30 BCL. DBL (domains): 127.0.1.2 low-reputation, 127.0.1.4 phishing, 127.0.1.5 malware, 127.0.1.6 botnet C&C, 127.0.1.102–106 abused-legit variants.
- **DQS format:** `<reversed-ip>.<query-key>.zen.dq.spamhaus.net` (fetch-quote). Free DQS: "provided free of charge for use by non-commercial small organizations and individuals" and "must not consistently exceed 100,000 queries per day" (fetch-quote). The sign-up is at portal.spamhaus.com (search result, not fetched).
- **Lookup and delisting:** https://check.spamhaus.org ("IP and Domain Reputation Checker"). Per list (fetch-quote): SBL: "contact your Internet Service Provider's (ISP) abuse team to request them to contact Spamhaus for removal". XBL/CSS: "one removal request simultaneously covers the XBL and CSS". PBL: "delisting from this blocklist should only be requested if you run a mail server from the entered IP address." CSS removal requires RFC 5321/5322 best practices (PTR, valid HELO, FCrDNS) first (fetch-summary). "No fee" is stated in a search summary only: NOT VERIFIED on a fetched page.
- Sources (fetched 2026-09-27): https://www.spamhaus.org/resource-hub/dnsbl/using-our-public-mirrors-check-your-return-codes-now/, https://www.spamhaus.org/faqs/dnsbl-usage/, https://docs.spamhaus.com/datasets/docs/source/10-data-type-documentation/datasets/040-zones.html, https://docs.spamhaus.com/datasets/docs/source/70-access-methods/data-query-service/040-dqs-queries.html, https://www.spamhaus.com/terms-of-use-fair-use-policy-for-free-data-query-service/, https://www.spamhaus.org/resource-hub/delisting/good-bye-blocklist-removal-center-hello-ip-and-domain-reputation-checker/, https://www.spamhaus.org/resource-hub/ip-and-domain-reputation-checker/spamhaus-reputation-checker-troubleshoot-your-listing/
- Status: VERIFIED

### SpamCop (SCBL)
- **Zone:** `bl.spamcop.net` (fetch-summary). Listing: "IPs are listed when our users and spamtraps receive spam from the IP and the amount of spam meets the listing criteria." (fetch-quote)
- **Delisting:** automatic. "IPs are automatically delisted after 24 hours with no new spam reports." "It may take up to 4 hours for the delist to fully propagate to our mirrors and bl users." (fetch-quote). "The SCBL is time-based, resulting in quick and automatic delisting of these sites when reports stop." (fetch-quote)
- **Lookup:** web form at https://www.spamcop.net/bl.shtml. Return codes and public-resolver rules: NOT VERIFIED.
- Sources: https://www.spamcop.net/fom-serve/cache/298.html, https://www.spamcop.net/bl.shtml, fetched 2026-09-27.
- Status: PARTIAL

### Barracuda (BRBL)
- **Lookup:** web tool at https://www.barracudacentral.org/lookups. "The Barracuda Reputation System is a real-time database of IP addresses that have a 'poor' reputation for sending valid emails." (fetch-quote)
- **Delisting:** https://www.barracudacentral.org/rbl/removal-request. Fields: IP, email, Barracuda customer name/email, phone, reason. "Removal requests are typically investigated and processed within 12 hours of submission if provided with a valid explanation." "Requests without valid information will be ignored. Multiple requests will also be ignored." (fetch-quote)
- **DNS zone / registration requirement:** NOT VERIFIED. https://www.barracudacentral.org/rbl and /rbl/how-to-use returned HTTP 403 to WebFetch and to a real Firefox session. Two Barracuda Campus KB URLs from search returned 404. A search summary says the zone is `b.barracudacentral.org` and needs free registration, but that is unverified. Use the web lookup instead.
- Status: PARTIAL

### SURBL (domains in message links)
- **Zone:** "domainundertest.com.multi.surbl.org"; results in `multi.surbl.org` are bitmasked (fetch-quote). "If you get a result of 127.0.0.1 when doing a DNS query into the public nameservers, then it means your access is blocked." (fetch-quote). The page warns that public/redirecting DNS services "can adversely affect DNS responses and create false positives" (fetch-quote).
- **Volume:** the FAQ says high-volume sites (over 250,000 messages daily) should run local caching nameservers (fetch-summary).
- **Lookup and removal:** "To request removal from a SURBL list, please start with the the SURBL Lookup page and follow the instructions on the removal form." (fetch-quote). Lookup: https://www.surbl.org/surbl-analysis
- Sources: https://www.surbl.org/guidelines, https://www.surbl.org/faqs, fetched 2026-09-27.
- Status: VERIFIED

### URIBL (domains in message links)
- **Zones:** `multi.uribl.com` (recommended for bitmask checking), `black.uribl.com` (fetch-summary).
- **Refusal code:** "All queries that we refuse, we return a 127.0.0.1 response to, as bit 0x1 is not used for domain classification." Refusals hit "a shared DNS platform", naming OpenDNS and Google Public DNS (fetch-quote/summary). Free: "public lookups over DNS for low volume usage" (fetch-quote).
- **Lookup and removal:** lookup/removal via https://admin.uribl.com (lookup section) or webmaster@uribl.com (fetch-summary of the home page). Exact removal wording: NOT VERIFIED.
- Sources: https://uribl.com/refused.shtml, https://uribl.com/, fetched 2026-09-27.
- Status: PARTIAL (removal wording)

---

## Status summary

| Item | Status |
|---|---|
| GoDaddy | VERIFIED (UI, eligibility, v3 API). Legacy sso-key deprecation NOT VERIFIED |
| Cloudflare | VERIFIED |
| Namecheap | PARTIAL: production eligibility requirements not listed on the vendor page |
| Route 53 | VERIFIED (UI, API). Signing method not stated on the fetched pages |
| Squarespace Domains | PARTIAL: UI verified. No API found on the page |
| Porkbun | VERIFIED |
| Hostinger | VERIFIED |
| cPanel/WHM Zone Editor | VERIFIED (UI, UAPI). Token header NOT VERIFIED |
| mail-tester.com | VERIFIED |
| MXToolbox | PARTIAL (pricing) |
| GlockApps | VERIFIED |
| Google Postmaster Tools | VERIFIED (cost not stated) |
| Microsoft SNDS | PARTIAL (new portal, login wall) |
| Yahoo Sender Hub / CFL | VERIFIED (cost not stated) |
| Spamhaus | VERIFIED |
| SpamCop | PARTIAL |
| Barracuda BRBL | PARTIAL (zone NOT VERIFIED) |
| SURBL | VERIFIED |
| URIBL | PARTIAL |
