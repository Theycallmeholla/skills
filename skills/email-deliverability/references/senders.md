# Sending services: authentication records, alignment, and where to find them

**How to use this file:** every fact below is quoted from the vendor's own page with its URL and fetch date (all fetched 2026-09-27). If a vendor page is older than 6 months from the day you use it, re-fetch it before telling a client anything. Record values marked with `<...>` or `[...]` are placeholders the vendor shows. The real values come from the customer's own account screen. Never type a placeholder into DNS.

**Quote fidelity key**
- **(raw)**: the page's text was read directly, so the quote is word for word.
- **(fetch-quote)**: the fetch tool returned this string inside quotation marks as page text. It is very likely exact, but it went through a summarizer.
- **(fetch-summary)**: the fetch tool paraphrased this. Treat it as a pointer to the page, not as a quote. Re-read the page before relying on the exact wording.

---

## Google Workspace

| Item | Finding |
|---|---|
| SPF include | `include:_spf.google.com`. Full record for Workspace-only mail: "v=spf1 include:_spf.google.com ~all" (fetch-quote). Table given: Type `TXT`, Host `@`, Value `v=spf1 include:_spf.google.com ~all`. |
| DKIM record type | "The record type is **TXT**." (fetch-quote) |
| DKIM selector | "The default prefix selector is **google**. If you are using Google Workspace, this is the recommended option." (fetch-quote) |
| Key length | "**2048**—If your domain provider supports 2048-bit keys, select this option" / "**1024**—If your domain host doesn't support 2048-bit keys, select this option." (fetch-quote) |
| Where in UI | "In the Google Admin console, go to Menu > Apps > Google Workspace > Gmail", then "Click **Generate New Record**" (fetch-quote). The intermediate menu item between "Gmail" and "Generate New Record" was not returned. NOT VERIFIED. |
| Signs as customer domain | Yes. The DKIM key is generated for the customer's domain in the customer's Admin console (per the DKIM page above). |
| Custom return-path | Not applicable. Workspace is the mailbox host, so the envelope sender is the user's own address. No vendor statement was fetched. |
| DMARC | "Bulk senders (more than 5,000 messages daily) must Set up SPF, Set up DKIM, and Set up DMARC." and "All senders must Set up SPF or Set up DKIM." (fetch-quote) |
| Propagation | "Authentication can take up to 48 hours to become active after you add the record." (fetch-summary) |

Sources:
- SPF: https://knowledge.workspace.google.com/admin/security/set-up-spf (old URL support.google.com/a/answer/10684623 → 301 to support.google.com/a/answer/33786 → 301 here), fetched 2026-09-27.
- DKIM: https://knowledge.workspace.google.com/admin/security/set-up-dkim (old URL support.google.com/a/answer/180504 → 301 via answer/174124), fetched 2026-09-27.

---

## Microsoft 365 / Exchange Online

| Item | Finding |
|---|---|
| SPF include | "Most Microsoft 365 organizations require `include:spf.protection.outlook.com` in the SPF TXT record for the domain." (raw). Scenario record: `v=spf1 include:spf.protection.outlook.com -all`. GCC High/DoD: `v=spf1 include:spf.protection.office365.us -all`. 21Vianet: `v=spf1 include:spf.protection.partner.outlook.cn -all` (raw). |
| SPF in admin portal? | "There are no admin portals or PowerShell cmdlets in Microsoft 365 for you to manage SPF records in your domain. Instead, you create the SPF TXT record at your domain registrar or DNS hosting service" (raw). |
| SPF flattening | "When you shouldn't flatten: Microsoft 365 (`include:spf.protection.outlook.com`). Microsoft's sending infrastructure uses dynamic IP addresses that change frequently." (raw) |
| DKIM record type | "CNAME records in Microsoft 365; other email systems might use TXT records" (raw). |
| DKIM hostnames | "The values are the same for all Microsoft 365 organizations: `selector1._domainkey` and `selector2._domainkey`." (raw) |
| DKIM targets (new format) | `selector1-<CustomDomainWithDashes>._domainkey.<InitialDomainPrefix>.<DynamicPartitionCharacter>-v1.dkim.mail.microsoft` (raw). "This value is part of the updated DKIM record format for new custom domains in Microsoft 365 introduced in May 2025. Existing custom domains and initial domains continue to use the old DKIM format" (raw). Old format example: `selector1-contoso-com._domainkey.contoso.onmicrosoft.com`. "The old and new formats can't coexist for the same selector." (raw) |
| Get the exact values | "**The values presented in this article are for illustration only**. To get the required values for your custom domains or subdomains, use the Defender portal or Exchange Online PowerShell procedures." (raw). PowerShell: `Get-DkimSigningConfig -Identity contoso.com \| Format-List Name,Enabled,Status,Selector1CNAME,Selector2CNAME` (raw). |
| Where in UI | "In the Defender portal at https://security.microsoft.com, go to **Email & collaboration** > **Policies & rules** > **Threat policies** > **Email authentication settings** page. Or, to go directly to the **Email authentication settings** page, use https://security.microsoft.com/authentication." then "select the **DKIM** tab" (raw). Direct: https://security.microsoft.com/authentication?viewid=DKIM. |
| Enable after CNAMEs | `Set-DkimSigningConfig -Identity <Domain> -Enabled $true` (raw). The UI toggle first shows a "Client error" dialog containing the needed CNAME values (raw). |
| Signs as customer domain / DMARC | "A message needs to be DKIM signed by the domain in the From address. We also recommend configuring DMARC, and DKIM passes DMARC validation only if the domain that DKIM signed the message and the domain in the From address align." (raw) |
| onmicrosoft.com | "Outbound messages from senders in the contoso.onmicrosoft.com domain are automatically DKIM signed by the contoso.onmicrosoft.com domain." (raw) |
| Subdomains for ESPs | "For email services that aren't under your direct control (for example, bulk email services), we recommend using a subdomain (for example, marketing.contoso.com) instead of your main email domain" (raw). |
| `~all` vs DMARC | "DMARC treats `-all` (hard fail) and `~all` (soft fail) as SPF failures. But the DMARC policy is effectively ignored for SPF `~all` failures if the messages don't also contain DKIM signatures." (raw) |
| Custom return-path | Not applicable (mailbox host). No vendor statement fetched. |

Sources:
- https://learn.microsoft.com/en-us/defender-office-365/email-authentication-spf-configure (page `updated_at` 2026-07-17), fetched 2026-09-27.
- https://learn.microsoft.com/en-us/defender-office-365/email-authentication-dkim-configure (page `updated_at` 2026-08-24), fetched 2026-09-27.

---

## SendGrid (Twilio SendGrid): Domain Authentication

| Item | Finding |
|---|---|
| Where in UI | "**Settings** > **Sender Authentication**" (fetch-quote) |
| Automated security | "When checked, Twilio SendGrid handles the signing of your DKIM and the authentication of your SPF with `CNAME` records." (fetch-quote) |
| Records (automated security ON) | Example table (fetch-quote): `CNAME em[0000].example.com → [u00000000].[wl000].sendgrid.net` (SPF); `CNAME s1._domainkey.example.com → s1.domainkey.[u00000000].[wl000].sendgrid.net` (DKIM); `CNAME s2._domainkey.example.com → s2.domainkey.[u00000000].[wl000].sendgrid.net` (DKIM); `TXT _dmarc.example.com → v=DMARC1; p=none;` |
| Records (automated security OFF) | `MX em[0000].example.com → mx.sendgrid.net.`; `TXT em[0000].example.com → v=spf1 include:sendgrid.net ~all`; `TXT m1._domainkey.example.com → k=rsa; t=s; p=MIG...`; `TXT _dmarc.example.com → v=DMARC1; p=none;` (fetch-quote) |
| SPF include | The only place `include:sendgrid.net` appears is on the `em####` subdomain (the bounce domain), with automated security OFF. It does not go on the root domain. |
| Custom return path | "If you want to override the return path, check **Use custom return path**" (fetch-quote). "This `return-path` informs receiving email servers where to route delayed bounces and unsubscribes." (fetch-quote) |
| Custom DKIM selector | "Type three letters or numbers that create a custom subdomain." (fetch-quote) |
| Signs as customer domain | Yes, via the `s1/s2._domainkey.<customer domain>` records above. |
| DMARC | SendGrid generates a DMARC TXT record `v=DMARC1; p=none;` at `_dmarc.example.com` (fetch-quote). Check this against any DMARC record already present: a domain may publish only one. |

Source: https://www.twilio.com/docs/sendgrid/ui/account-and-settings/how-to-set-up-domain-authentication, fetched 2026-09-27.

---

## Mailchimp (Marketing): Email domain authentication

| Item | Finding |
|---|---|
| Records | "you'll add 2 CNAME records to your domain's DNS records" and "Instructions will show the **Name** (Host) and **Value** information for **CNAME 1** and **CNAME 2**." (fetch-quote). The page's troubleshooting example uses `k2._domainkey`: "if you enter "k2._domainkey.example.com" and "k2._domainkey.example.com.example.com" is created, update your CNAME record to only include "k2._domainkey"." (fetch-quote). A first-pass fetch also reported `k3._domainkey` and a target like `dkim2.mcsv.net` (fetch-summary, NOT VERIFIED verbatim). Take the exact values from the account screen. |
| DMARC | "Create a new DMARC record. To do this, you'll need one TXT record. Instructions will show the **Host** value (_dmarc) and the **Value** (Points To) for the TXT record." (fetch-quote) |
| Where in UI | "Click your profile icon and choose **Account & billing**. If you're an account Manager, click **Account**. Click the **Domains** tab." then "**Start authentication** next to the verified email domain" (fetch-quote) |
| Warning | "If you change your CNAME records after you've authenticated, it could interfere with the information we have on file" (fetch-quote) |
| SPF include | NOT VERIFIED. The fetched page did not state an SPF include. |
| Custom return-path | NOT VERIFIED. Not on the fetched page. |
| Signs as customer domain | The DKIM CNAMEs are created at the customer's domain (`k2._domainkey`), so yes, per the troubleshooting example. The exact signing `d=` value is NOT VERIFIED from a vendor statement. |

Source: https://mailchimp.com/help/set-up-email-domain-authentication/, fetched 2026-09-27.

---

## Mailchimp Transactional (Mandrill)

| Item | Finding |
|---|---|
| DKIM | "add two new CNAME records with the names `mte1._domainkey.example.com` and `mte2._domainkey.example.com`" with values `dkim1.mandrillapp.com` and `dkim2.mandrillapp.com` respectively (fetch-quote for names, fetch-summary for the value pairing). |
| Domain verification | "a unique key, something like: `mandrill_verify.Yfe0JuqvZBiYIUXmTwQNiA`" added as TXT (fetch-quote). |
| DMARC | Minimum `v=DMARC1; p=none` as TXT at `_dmarc.yourdomain.com` (fetch-summary: "Users are required to establish a DMARC record"). |
| Custom return-path | "set up a CNAME record pointing your subdomain to mandrillapp.com" and use "a subdomain (like mail.example.com) and not a root domain." Configured under **Settings** > **Tracking & Return Path Domains** (fetch-quote). |
| Where in UI | Sending domains: **Settings** > **Domains** (fetch-summary). |
| SPF include | NOT VERIFIED. Not returned from the fetched page. |

Source: https://mailchimp.com/developer/transactional/docs/authentication-delivery/, fetched 2026-09-27.

---

## HubSpot: Email sending domain

| Item | Finding |
|---|---|
| Record types | "DKIM requires two CNAME records, while SPF records and DMARC each require a TXT record." (fetch-quote) |
| DKIM hostnames | NOT VERIFIED. The page does not print the hostnames. They are shown in the HubSpot connect-domain flow. |
| SPF | "Verify that an SPF record is present and includes `include:shared.hubspot.com`." (fetch-quote). "Add the string in the _Required data_ column after _include:_ to the end of the existing SPF record." (fetch-quote). A first-pass fetch also mentioned an account-specific form like `include:123456.spf03.hubspotemail.net` (fetch-summary, NOT VERIFIED verbatim). |
| DKIM check text | "Verify that a DKIM record is present and includes `k=rsa; t=s; p=MIG...`." The page also says "In the _Selector_ field, enter **`smtpapi`**." (fetch-quote). This reads as instructions for a DKIM *checker tool* on the page, not HubSpot's live selector. Confirm in context before using it. |
| DMARC | "Verify that your DMARC record exists." and "a subdomain will be considered authenticated if there's a DMARC record configured at the root domain level" (fetch-quote) |
| Where in UI | "click the **settings icon** in the top navigation bar. In the left sidebar menu, navigate to Content > **Domains & URLs**." then "In the top right, click **Connect sending domain**." (fetch-quote). A first-pass summary named the tab "Email Sending" (fetch-summary). |
| Limitation | "You can only authenticate an email sending domain that's not currently in use for another purpose, such as hosting your website." (fetch-quote, first pass) |
| Custom return-path | NOT VERIFIED. Not on the fetched page. |

Source: https://knowledge.hubspot.com/marketing-email/manage-email-authentication-in-hubspot, fetched 2026-09-27.

---

## Amazon SES: Easy DKIM and custom MAIL FROM

| Item | Finding |
|---|---|
| Easy DKIM | "When you set up Easy DKIM for a domain identity, Amazon SES automatically adds a 2048-bit DKIM key to every email that you send from that identity." (raw). Key length choice: "**RSA_2048_BIT** or **RSA_1024_BIT**" (raw). |
| DKIM records | "From the **Publish DNS records** table, copy the three CNAME records that appear in this section" (raw). "Each CNAME record's value is composed of the DKIM token followed by a hosted zone domain (for example, `{{token}}.dkim.{{us-west-2}}.amazonses.com`). The hosted zone portion varies by AWS Region and identity." (raw). API field: `SigningHostedZone` in `DkimAttributes` (raw). Correct name example: `abc123._domainkey.domain.com`. Incorrect: `_abc123._domainkey.domain.com` (raw). |
| Where in UI | "In the navigation pane, under **Configuration**, choose **Identities**" → domain → "**Authentication** tab" → "expand **Publish DNS records**" (raw). |
| Route 53 | "If you use Route 53 as your DNS provider, Amazon SES can automatically create the appropriate records for you." (raw) |
| Per-region | "The validation records that you have to add to your domain's DNS settings are different for each AWS Region." (raw) |
| Default MAIL FROM | "Messages that you send through Amazon SES automatically use a subdomain of `amazonses.com` as the default MAIL FROM domain." (raw) |
| Custom MAIL FROM records | MX `{{subdomain}}.{{domain}}.{{com}}` → `10 feedback-smtp.{{region}}.amazonses.com`. TXT same name → `"v=spf1 include:amazonses.com ~all"` (raw). "you must publish exactly one MX record to the DNS server of your MAIL FROM domain. If the MAIL FROM domain has multiple MX records, the custom MAIL FROM setup with Amazon SES will fail." (raw) |
| MAIL FROM rules | "The MAIL FROM domain has to be a subdomain of the parent domain of a verified identity"; "shouldn't be a subdomain that you also use to send email from"; "shouldn't be a subdomain that you use to receive email." (raw) |
| MAIL FROM UI | Identity → "**Custom MAIL FROM domain** pane, choose **Edit**" → "**Use a custom MAIL FROM domain**". Behavior on MX failure: "Use default MAIL FROM domain" or "Reject message" (raw). |
| DMARC via SPF | "The domain in the From address of the email header must align (match) with the domain, or a subdomain of, that's specified in the MAIL FROM address. In order to achieve SPF alignment with SES, the domain's DMARC policy must not specify a strict SPF policy (aspf=s)." (raw) |
| DMARC via DKIM | "The domain specified in the DKIM signature must align (match) with the domain in the From address. If the domain's DMARC policy specifies strict alignment for DKIM, these domains must match exactly (SES uses a strict DKIM policy by default)." (raw) |

Sources (all fetched 2026-09-27):
- https://docs.aws.amazon.com/ses/latest/dg/send-email-authentication-dkim-easy.html
- https://docs.aws.amazon.com/ses/latest/dg/creating-identities.html
- https://docs.aws.amazon.com/ses/latest/dg/mail-from.html
- https://docs.aws.amazon.com/ses/latest/dg/send-email-authentication-dmarc.html

---

## Postmark

| Item | Finding |
|---|---|
| DKIM | "add a new TXT record with the Hostname and Value shown in your DNS Settings page" (fetch-quote). The page gives no hostname example: NOT VERIFIED. Read it from the account. |
| Where in UI | "Navigate to your **Sender Signatures** tab. Under the domain you are adding DKIM authentication for, click **DNS Settings** or **Add a DKIM DNS record**." (fetch-quote) |
| Domain-wide sending | "The entire domain will also become verified for sending, meaning you can send from any email address on the domain without needing to add it as a Sender Signature first." (fetch-quote) |
| Custom Return-Path | "Add a CNAME record to your DNS that points to pm.mtasv.net". Default hostname is `pm-bounces` (fetch-quote). UI: "choose Signatures" → "Select the DNS Settings link on the domain" → "Navigate to the Return-Path section" (fetch-quote). |
| DMARC / alignment | "When you set up a Return-Path domain of pm-bounces.example.com and send emails from example.com then the domains will be aligned." (fetch-quote) |
| SPF include | "It is no longer required to include Postmark in your own custom SPF record." and "adding include:spf.mtasv.net to your SPF record will do nothing for you because it will be for your root domain which is not used in your Return Path." (fetch-quote) |

Sources (fetched 2026-09-27):
- https://postmarkapp.com/support/article/1091-how-do-i-set-up-dkim-for-postmark
- https://postmarkapp.com/support/article/910-how-do-i-add-a-custom-return-path
- https://postmarkapp.com/support/article/how-do-i-set-up-spf-for-postmark

---

## Zoho Mail

| Item | Finding |
|---|---|
| SPF | `"v=spf1 include:zohomail.com -all"` (single service). `"v=spf1 include:one.zoho.com -all"` (multiple Zoho services). Soft-fail variant `"v=spf1 include:zohomail.com ~all"` (fetch-quote). The fetch reported no data-center variants (`.eu`, `.in`) on this page: NOT VERIFIED for non-US data centers. |
| SPF verify path | Admin Console > Domains > select domain > Email Configuration > SPF > Verify SPF Record (fetch-summary) |
| DKIM record type | "Select **TXT** from the **Record** **Type** drop-down menu." (fetch-quote) |
| DKIM hostname | "<selector>._domainkey.<yourdomainname.com>" (fetch-quote). The admin picks the selector: "Provide the selector name, for the domain to be used with Zoho Mail." (fetch-quote) |
| Where in UI | "**Domains** from the left menu" → "**Email Configuration** tab" → "**DKIM**" (fetch-quote) |
| DMARC | The DKIM page does not mention DMARC. NOT VERIFIED. |
| Custom return-path | Not applicable (mailbox host). NOT VERIFIED. |

Sources (fetched 2026-09-27):
- https://www.zoho.com/mail/help/adminconsole/spf-configuration.html
- https://www.zoho.com/mail/help/adminconsole/dkim-configuration.html

---

## Brevo (formerly Sendinblue)

| Item | Finding |
|---|---|
| Where in UI | "In Brevo, click the account dropdown and select Settings > Senders, Domains, IPs > Domains." then "Click Add a domain." (raw) |
| Records | Table (raw): "Brevo code / TXT / Verifies that you own and control your sending domain"; "DKIM record / 1 TXT or 2 CNAME / Digitally signs emails"; "DMARC record / TXT". "Depending on your Brevo account, you may need to add three or four records." (raw) |
| DKIM key | "By default, DKIM records of CNAME type use a 2048-bit key. By default, DKIM records of TXT type use a 1024-bit DKIM key." A 2048-bit TXT key "will then appear in your DNS records with a value starting with sib2k" and requires contacting support (raw). "Two CNAME records ... allows Brevo to rotate keys periodically without any action from you" (raw). |
| DKIM hostname | API doc example shows a TXT DKIM at host `mail._domainkey.` and verification value format `"brevo-code:[hash]"` (fetch-summary from developer doc). The exact CNAME hostnames are NOT VERIFIED. |
| SPF | "The SPF and MX records are not required to authenticate a domain. We only provide these records when setting up a dedicated IP." (raw) |
| DMARC | "your domain should have one DMARC record with a rua tag." Brevo's rua: `; rua=mailto:rua@dmarc.brevo.com`. Example: `v=DMARC1; p=none; rua=mailto:rua@dmarc.brevo.com` (raw). Automatic setup: "If your domain already has a DMARC record, you'll be asked if you want to replace it with Brevo's DMARC record." (raw) Do not let automatic setup replace a stricter existing policy. |
| Automatic setup | "simply log in to your domain provider's account directly from Brevo. Brevo will detect your provider, add the required DNS records (Brevo code, DKIM, DMARC)" (raw) |
| API | `GET https://api.brevo.com/v3/senders/domains/{domainName}` and `PUT https://api.brevo.com/v3/senders/domains/{domainName}/authenticate` (fetch-summary) |
| Custom return-path | NOT VERIFIED. The page mentions a new flow covering "branded subdomain setup" but no record details. |

Sources (fetched 2026-09-27):
- https://help.brevo.com/hc/en-us/articles/12163873383186 (WebFetch and curl both returned HTTP 403. Read in a real browser via Firefox devtools.)
- https://developers.brevo.com/docs/domain-authentication-and-verification

---

## Klaviyo: Branded sending domain

| Item | Finding |
|---|---|
| Routing choice | Dynamic routing uses NS records. Static routing uses CNAME records (fetch-summary). |
| Dynamic (NS) example | `send.helloworld.com NS ns1.klaviyo.com` … `ns4.klaviyo.com`, plus `helloworld.com TXT klaviyo-site-verification=public_API_key` (fetch-quote table) |
| Static (CNAME) example | `send.helloworld.com CNAME 1.klaviyodns.com`; `km1._domainkey.helloworld.com CNAME km1.domainkey.1.klaviyodns.com`; `km2._domainkey.helloworld.com CNAME km2.domainkey.1.klaviyodns.com`; `helloworld.com TXT klaviyo-site-verification=public_API_key` (fetch-quote table) |
| DKIM selectors | "Marketing domains use `km1`/`km2` selectors, transactional domains use `kt1`/`kt2` selectors, service domains use `ks1`/`ks2` selectors." (fetch-quote) |
| DMARC | Klaviyo generates `v=DMARC1; p=none;` (fetch-quote) |
| Where in UI | Settings > Domains > Add Domain (fetch-summary) |
| Signs as customer domain | Yes. DKIM names sit on the root domain (`km1._domainkey.helloworld.com`). |
| Return-path | The `send.` subdomain is the sending subdomain. That it serves as the return-path is NOT VERIFIED verbatim. |
| Service domains | "Static service domains require an additional MX record" (fetch-summary) |

Source: https://help.klaviyo.com/hc/en-us/articles/115000357752, fetched 2026-09-27.

---

## Constant Contact: Self-authentication

| Item | Finding |
|---|---|
| Where in UI | Profile name (upper-right) > Settings > **Advanced settings** tab > **Email Authentication** section (fetch-summary) |
| Options | CNAME: "the simplest and most secure way to authenticate your domain email address". TXT: "the best option if you have multiple Constant Contact accounts using the same domain" (fetch-quote) |
| CNAME targets | Example values `100._domainkey.dkim1.ccsend.com` and `200._domainkey.dkim2.ccsend.com` (fetch-quote from troubleshooting page). The page gives no hostnames: NOT VERIFIED. |
| DMARC | "Don't forget to also publish the DMARC policy record...to comply with the latest authentication requirements" (fetch-quote) |
| Limit | "You can only authenticate one domain in your account" (fetch-quote) |
| SPF include | NOT VERIFIED. Neither fetched page mentions SPF. |
| Custom return-path | NOT VERIFIED. |

Sources (fetched 2026-09-27):
- https://knowledgebase.constantcontact.com/email-digital-marketing/tutorials/KnowledgeBase/5932-Self-authenticate-your-emails-using-your-own-domain?lang=en_US
- https://knowledgebase.constantcontact.com/email-digital-marketing/articles/KnowledgeBase/49735-Troubleshooting-DKIM-self-authentication-using-CNAME-TXT-and-DMARC?lang=en_US

---

## Mailgun

| Item | Finding |
|---|---|
| SPF | `"v=spf1 include:mailgun.org ~all"` (fetch-quote) |
| MX (receiving) | `"10 mxa.mailgun.org"` and `"10 mxb.mailgun.org"` (fetch-quote) |
| Tracking CNAME | Points to `mailgun.org`, for clicks/opens/unsubscribes (fetch-summary) |
| DKIM (manual) | TXT, value shown in the control panel's "Domain Verification & DNS" section (fetch-summary). The hostname format is NOT VERIFIED from the verify page. |
| DKIM (Automatic Sender Security) | Hostnames like "pdk1._domainkey.my.domain.com" with targets like "pdk1._domainkey.9d876.dkim1.mailgun.com" (fetch-quote). Keys "automatically rotated every 120 days by default" (fetch-quote). "signing messages with up to 3 DKIM keys" (fetch-quote). |
| Unverified-domain limits | Verification removes the 300 emails-per-day limit and "sent via Mailgun.org" (fetch-summary) |
| DMARC | Neither page mentions DMARC. NOT VERIFIED. |
| Custom return-path | NOT VERIFIED. |

Sources (fetched 2026-09-27):
- https://documentation.mailgun.com/docs/mailgun/user-manual/domains/domains-verify
- https://documentation.mailgun.com/docs/mailgun/user-manual/domains/dkim_security
- https://help.mailgun.com/hc/en-us/articles/32884700912923-Domain-Verification-Setup-Guide: HTTP 403, not read.

---

## cPanel / WHM server mail: Email Deliverability

| Item | Finding |
|---|---|
| What it is | "Use this interface to identify problems with your mail-related DNS records for one or more of your domains." (raw) Sections: DKIM, SPF, DMARC, Reverse DNS (PTR) (raw). |
| Availability | "For the Email Deliverability interface to appear, your hosting provider must enable Email Deliverability in WHM's Feature Manager interface ( WHM » Home » Packages » Feature Manager » Feature Lists )." (raw) |
| Third-party mailbox hosts | "If you use a third-party email service, such as Gmail™ or Microsoft Outlook 365®, refer to their documentation for instructions on configuring DKIM and SPF." (raw) |
| Repair | "This feature allows the system to repair a domain's invalid records ... This process can take up to five minutes" and "This option is unavailable if the system does not control the domain's DNS records." (raw) |
| DKIM | TXT. The UI shows "Suggested “DKIM” (TXT) Record" with Copy / Generate Local DKIM Key / View Split (255-char) (raw). The selector name (e.g. `default`) is not on the page: NOT VERIFIED. |
| Authority warning | "To correctly install a DKIM record, your server must be the authoritative nameserver. If it is not, you can locally install this record. You must also contact your nameserver provider to update the authoritative nameserver." Same sentence for SPF (raw). A "locally installed" record does nothing if DNS is hosted elsewhere. |
| SPF defaults | "The system automatically includes the primary mail exchanger and other servers for which you created an MX record." / "The system automatically includes your server's main IPv4 or IPv6 addresses" / "By default, the system recommends the ~all entry." (raw). There is an Include List for services "such as Mailchimp®" (raw). |
| DMARC | "DMARC requires valid SPF and DKIM records. The domain must have valid SPF and DKIM records for the DMARC record to be active." and "click Install the Suggested Record" (raw) |
| PTR | "You must have the authority to update the PTR record for the IP address ... contact the organization that owns it, such as your hosting provider" (raw) |
| PHP mail DKIM gotcha | "DKIM may not verify emails that you send from PHP applications, even if you've enabled DKIM" (DSO handler without MPM ITK). Fix is in WHM » Home » Service Configuration » Exim Configuration Manager (raw) |
| WHM version | "The system modifies the DKIM and SPF records if it is authoritative for a domain's DNS records." It manages the server hostname's DMARC (raw). |
| Where in UI | cPanel's "Email Deliverability" interface (the exact "cPanel » Home » Email » …" breadcrumb was not in the extracted text: NOT VERIFIED). |

Sources (both "Last modified: 2026 July 8" on page; fetched 2026-09-27; found via https://docs.cpanel.net/sitemap.xml after the guessed URL docs.cpanel.net/cpanel/email/email-deliverability/ returned 404):
- https://docs.cpanel.net/cpanel/email/email-deliverability-in-cpanel/
- https://docs.cpanel.net/whm/email/email-deliverability-in-whm/

---

## Status summary

| Service | Status | Gaps |
|---|---|---|
| Google Workspace | VERIFIED | Full Admin console menu path after "Gmail" |
| Microsoft 365 | VERIFIED | none |
| SendGrid | VERIFIED | none |
| Mailchimp | PARTIAL | SPF, return-path, exact CNAME targets |
| Mailchimp Transactional | PARTIAL | SPF include |
| HubSpot | PARTIAL | DKIM hostnames, return-path |
| Amazon SES | VERIFIED | none |
| Postmark | PARTIAL | DKIM hostname format (UI-only) |
| Zoho Mail | PARTIAL | DMARC, non-US data-center SPF |
| Brevo | PARTIAL | DKIM CNAME hostnames, return-path |
| Klaviyo | VERIFIED (fetch-quote) | return-path wording |
| Constant Contact | PARTIAL | hostnames, SPF, return-path |
| Mailgun | PARTIAL | DMARC, return-path, manual DKIM hostname |
| cPanel/WHM | VERIFIED | DKIM selector name, UI breadcrumb |
