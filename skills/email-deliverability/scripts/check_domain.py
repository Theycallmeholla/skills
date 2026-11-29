#!/usr/bin/env python3
"""
check_domain.py: read-only audit of a domain's email DNS.

Usage:
  python3 check_domain.py example.com                 # human report
  python3 check_domain.py example.com --json          # machine-readable
  python3 check_domain.py example.com --selector s1 --selector k2   # extra DKIM selectors

Reads DNS only (via the system `dig`) plus one HTTPS GET for the MTA-STS
policy file. Changes nothing. Standard library only.

What it checks and why (sources in ../references/sources.md):
  MX        where mail for the domain is received
  SPF       exactly one v=spf1 record (RFC 7208 §4.5: more than one is a
            permerror) and no more than 10 DNS-querying terms counted
            recursively (RFC 7208 §4.6.4)
  DMARC     exactly one v=DMARC1 record at _dmarc (RFC 9989 §4.10, which
            obsoleted RFC 7489 in May 2026: "If multiple DMARC Policy Records
            are returned for a single target, they are all discarded"),
            policy, reports, and external report destinations (RFC 9990 §4)
  DKIM      public keys at <selector>._domainkey for common selectors; DKIM
            can't be listed, so a miss only means "not at these selectors"
  MTA-STS   _mta-sts TXT + https://mta-sts.<domain>/.well-known/mta-sts.txt
  TLS-RPT   _smtp._tls TXT
  BIMI      default._bimi TXT
  NS        who hosts the DNS (where fixes get made)
"""
import argparse
import base64
import json
import re
import subprocess
import sys
import urllib.request

# Selectors tried when looking for DKIM keys. Each is a name some provider
# documents or commonly uses; a key found at one says the domain is set up
# for that sender. Absence proves nothing (DKIM keys aren't discoverable).
DEFAULT_SELECTORS = [
    'google',                     # Google Workspace default
    'selector1', 'selector2',     # Microsoft 365
    'k1', 'k2', 'k3',             # Mailchimp / Mandrill and others
    'mandrill', 'mte1',
    's1', 's2',                   # SendGrid and others
    'smtp', 'mx', 'mg', 'krs', 'pic', 'email', 'mail', 'dkim', 'default',
    'hs1', 'hs2',                 # HubSpot
    'zmail', 'zoho',              # Zoho
    'cm', 'mxvault', 'ctct1', 'ctct2', 'sig1', 'amazonses',
    'm1',                         # SendGrid with automated security off
    'mte2',                       # Mailchimp Transactional (with mte1)
    'km1', 'km2', 'kt1', 'kt2', 'ks1', 'ks2',   # Klaviyo marketing/transactional/service
    'pdk1', 'pdk2',               # Mailgun Automatic Sender Security
    'mailo',                      # HighLevel LC Email example selector
    'zendesk1', 'zendesk2',       # Zendesk (seen in real zones)
]

# SPF include/redirect domains → the service they usually belong to. Used
# only to label who is authorized; a guess from the hostname, stated as such.
KNOWN_SENDERS = {
    '_spf.google.com': 'Google Workspace',
    'spf.protection.outlook.com': 'Microsoft 365',
    'mailgun.org': 'Mailgun',
    'sendgrid.net': 'SendGrid',
    'servers.mcsv.net': 'Mailchimp',
    'spf.mandrillapp.com': 'Mandrill (Mailchimp transactional)',
    'amazonses.com': 'Amazon SES',
    '_spf.hubspotemail.net': 'HubSpot',
    'zoho.com': 'Zoho',
    'spf.mtasv.net': 'Postmark',
    '_spf.salesforce.com': 'Salesforce',
    'mail.zendesk.com': 'Zendesk',
    'spf.brevo.com': 'Brevo',
    'sendinblue.com': 'Brevo (Sendinblue)',
    'helpscoutemail.com': 'Help Scout',
    'spf.constantcontact.com': 'Constant Contact',
    '_spf.intercom.io': 'Intercom',
    '_netblocks.google.com': 'Google (netblocks)',
    '_netblocks2.google.com': 'Google (netblocks)',
    '_netblocks3.google.com': 'Google (netblocks)',
    'mktomail.com': 'Adobe Marketo',
    'spf.mailjet.com': 'Mailjet',
    '_spf.mlsend.com': 'MailerLite',
    'spf.sendinblue.com': 'Brevo (Sendinblue)',
    'mail.zendesk.com': 'Zendesk',
    '_spf.createsend.com': 'Campaign Monitor',
    'spf.emailsrvr.com': 'Rackspace Email',
}


# Nameserver / MX hostname suffix -> the company that usually runs it. A label
# from the hostname only, stated as such in the report; confirm with the user
# ("I see GoDaddy nameservers, is that where you log in to edit DNS?").
DNS_HOSTS = {
    'domaincontrol.com': 'GoDaddy',
    'cloudflare.com': 'Cloudflare',
    'registrar-servers.com': 'Namecheap',
    'awsdns': 'AWS Route 53',
    'googledomains.com': 'Google Domains (now Squarespace)',
    'squarespacedns.com': 'Squarespace Domains',
    'porkbun.com': 'Porkbun',
    'dns-parking.com': 'Hostinger',
    'hostinger.com': 'Hostinger',
    'azure-dns': 'Azure DNS',
    'nsone.net': 'NS1',
    'dnsimple.com': 'DNSimple',
    'digitalocean.com': 'DigitalOcean',
    'wixdns.net': 'Wix',
    'bluehost.com': 'Bluehost',
    'hostgator.com': 'HostGator',
    'siteground.net': 'SiteGround',
    'name.com': 'Name.com',
    'dynect.net': 'Dyn / Oracle',
}
MX_HOSTS = {
    'google.com': 'Google Workspace',
    'googlemail.com': 'Google Workspace',
    'mail.protection.outlook.com': 'Microsoft 365',
    'zoho.com': 'Zoho Mail',
    'zoho.eu': 'Zoho Mail',
    'secureserver.net': 'GoDaddy email',
    'pphosted.com': 'Proofpoint (filter in front of the real mailbox)',
    'mimecast.com': 'Mimecast (filter in front of the real mailbox)',
    'messagingengine.com': 'Fastmail',
    'icloud.com': 'iCloud Mail',
    'mailgun.org': 'Mailgun (inbound routes)',
    'mx.cloudflare.net': 'Cloudflare Email Routing (forwarding)',
    'cf-emailsecurity.net': 'Cloudflare Email Security (filter in front of the real mailbox)',
    'improvmx.com': 'ImprovMX (forwarding)',
    'protonmail.ch': 'Proton Mail',
}


# Minimal multi-label public suffixes (same list as check_headers.py).
MULTI = {'co.uk', 'org.uk', 'ac.uk', 'gov.uk', 'com.au', 'net.au', 'org.au', 'co.nz', 'com.br', 'co.jp', 'com.mx', 'co.za', 'co.in'}


def org_domain(d):
    parts = (d or '').lower().strip('.').split('.')
    if len(parts) >= 3 and '.'.join(parts[-2:]) in MULTI:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def label_host(host, table):
    h = host.lower().rstrip('.').split()[-1]
    return next((v for k, v in table.items() if k in h), None)


SERVER = None  # --server: ask this nameserver (e.g. the domain's own NS) instead of the local resolver
SERVER_ZONE = None  # ...but only for names inside this domain; vendor includes use the local resolver


def dig(name, rtype):
    """Answers for one DNS query, [] on none. TXT strings are joined."""
    try:
        out = subprocess.run(['dig', '+short', '+time=3', '+tries=2'] + (['@' + SERVER] if SERVER and name.lower().rstrip('.').endswith(SERVER_ZONE) else []) + [rtype, name],
                             capture_output=True, text=True, timeout=15).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []
    rows = [l.strip() for l in out.splitlines() if l.strip() and not l.startswith(';')]
    if rtype == 'TXT':
        # A TXT answer can be split into several quoted strings; join them.
        rows = [''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', r)) or r for r in rows]
    return rows


def dig_ptr(ip):
    """Reverse DNS names for an IP; [] on none, timeout, or SERVFAIL."""
    try:
        out = subprocess.run(['dig', '+short', '+time=3', '+tries=1', '-x', ip],
                             capture_output=True, text=True, timeout=10).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []
    return [l.strip().rstrip('.') for l in out.splitlines() if l.strip() and not l.startswith(';')]


def txt_starting(name, prefix):
    return [r for r in dig(name, 'TXT') if r.lower().startswith(prefix.lower())]


# ---------- SPF ----------

LOOKUP_TERMS = re.compile(r'^(?:[+\-~?])?(include|a|mx|ptr|exists)(?:[:/]|$)|^redirect=', re.I)


def spf_walk(domain, seen=None, depth=0):
    """Recursively count DNS-querying terms (RFC 7208 §4.6.4: include, a,
    mx, ptr, exists, redirect). Returns (count, tree, problems). Every
    evaluation counts, so an include reached twice is counted twice; `seen`
    holds only the current path, to stop include loops."""
    seen = seen if seen is not None else set()
    problems = []
    records = txt_starting(domain, 'v=spf1')
    if not records:
        return 0, {'domain': domain, 'record': None}, ([f'{domain}: no SPF record found'] if depth else [])
    if len(records) > 1:
        problems.append(f'{domain}: {len(records)} SPF records (RFC 7208 §4.5: permerror)')
    rec = records[0]
    node = {'domain': domain, 'record': rec, 'children': []}
    count = 0
    for term in rec.split()[1:]:
        if LOOKUP_TERMS.match(term):
            count += 1
            m = re.match(r'^(?:[+\-~?])?include:(\S+)|^redirect=(\S+)', term, re.I)
            target = m and (m.group(1) or m.group(2))
            if target and target.lower() in seen:
                problems.append(f'{domain}: include loop back to {target}')
            elif target and depth < 10:
                c, child, p = spf_walk(target, seen | {target.lower()}, depth + 1)
                count += c
                node['children'].append(child)
                problems += p
    return count, node, problems


def spf_senders(node, found=None):
    found = found if found is not None else []
    for child in node.get('children', []):
        d = child['domain'].lower()
        label = next((v for k, v in KNOWN_SENDERS.items() if d == k or d.endswith('.' + k) or d.endswith(k)), None)
        found.append(f"{child['domain']} ({label})" if label else child['domain'])
    return found


# ---------- DMARC ----------

def parse_tags(record):
    tags = {}
    for part in record.split(';'):
        if '=' in part:
            k, v = part.split('=', 1)
            tags[k.strip().lower()] = v.strip()
    return tags


# ---------- DKIM ----------

def dkim_key_bits(record):
    """Rough RSA key size from the p= value (DER length), or None."""
    m = re.search(r'\bp=([A-Za-z0-9+/=]+)', record.replace(' ', ''))
    if not m:
        return None
    try:
        n = len(base64.b64decode(m.group(1) + '=' * (-len(m.group(1)) % 4)))
    except Exception:
        return None
    if 'k=ed25519' in record.replace(' ', '').lower():
        return 'ed25519'
    # SubjectPublicKeyInfo sizes for RSA keys, approximately.
    for bits, size in ((4096, 550), (2048, 294), (1024, 162), (512, 94)):
        if n >= size - 8:
            return bits
    return None


def check(domain, extra_selectors):
    domain = domain.strip().lower().rstrip('.')
    r = {'domain': domain, 'problems': [], 'warnings': [], 'ok': []}

    # NS
    r['ns'] = dig(domain, 'NS')
    r['dns_host'] = sorted({label_host(n, DNS_HOSTS) for n in r['ns']} - {None})

    # MX
    r['mx'] = dig(domain, 'MX')
    r['mail_provider'] = sorted({label_host(m, MX_HOSTS) for m in r['mx']} - {None})
    if r['mx']:
        r['ok'].append(f"MX: {len(r['mx'])} record(s)")
    else:
        r['warnings'].append('MX: none (the domain cannot receive mail; fine only for send-only domains)')

    # SPF
    spf = txt_starting(domain, 'v=spf1')
    r['spf'] = {'records': spf}
    if not spf:
        r['problems'].append('SPF: no v=spf1 record')
    else:
        if len(spf) > 1:
            r['problems'].append(f'SPF: {len(spf)} records at the root (RFC 7208 §4.5: permerror, SPF fails for everyone). Merge into one.')
        count, tree, probs = spf_walk(domain)
        r['spf'].update({'lookups': count, 'tree': tree, 'authorized': spf_senders(tree)})
        r['problems'] += [f'SPF: {p}' for p in probs if not p.startswith(domain + ':')]
        if count > 10:
            r['problems'].append(f'SPF: {count} DNS lookups counted (limit 10, RFC 7208 §4.6.4: permerror). Flatten or remove includes.')
        elif count >= 8:
            r['warnings'].append(f'SPF: {count} DNS lookups (limit 10). Little room for another sender.')
        else:
            r['ok'].append(f'SPF: 1 record, {count} DNS lookups')
        allq = re.search(r'([+\-~?])?all\b', spf[0])
        qual = (allq.group(1) or '+') if allq else None
        r['spf']['all'] = {'+': '+all', '-': '-all', '~': '~all', '?': '?all', None: 'missing'}[qual]
        if qual == '+':
            r['problems'].append('SPF: ends in +all (authorizes every server on the internet)')
        elif qual is None:
            r['warnings'].append('SPF: no "all" term at the end')

        # Servers authorized by single IP (not a range) are usually the
        # business's own box. Gmail/Yahoo require forward-confirmed reverse DNS
        # for sending IPs (sources.md §1, §3); only matters if it sends mail.
        r['spf']['ptr'] = {}
        for m in re.finditer(r'\bip4:([0-9.]+)(?:/32)?(?=\s|$)', spf[0]):
            ip = m.group(1)
            ptrs = dig_ptr(ip)
            confirmed = any(ip in dig(h, 'A') for h in ptrs)
            r['spf']['ptr'][ip] = {'ptr': ptrs, 'confirmed': confirmed}
            if not ptrs:
                r['warnings'].append(f'SPF: ip4:{ip} has no working reverse DNS (no PTR answer). If this server sends mail itself, Gmail and Yahoo require forward-confirmed reverse DNS; the IP owner (hosting company) sets it.')
            elif not confirmed:
                r['warnings'].append(f'SPF: ip4:{ip} reverse DNS is {ptrs[0]}, which does not resolve back to {ip} (not forward-confirmed).')

    # DMARC
    dmarc = txt_starting(f'_dmarc.{domain}', 'v=DMARC1')
    r['dmarc'] = {'records': dmarc}
    if not dmarc:
        r['problems'].append('DMARC: no record at _dmarc (no policy, no reports)')
    elif len(dmarc) > 1:
        r['problems'].append(f'DMARC: {len(dmarc)} records at _dmarc. RFC 9989 §4.10 (formerly RFC 7489 §6.6.3): all of them are discarded, so DMARC is not applied at all (no policy, no reports). Keep exactly one.')
    else:
        t = parse_tags(dmarc[0])
        r['dmarc']['tags'] = t
        p = t.get('p', '').lower()
        if p not in ('none', 'quarantine', 'reject'):
            r['problems'].append(f'DMARC: missing or invalid p= ("{t.get("p")}")')
        else:
            r['ok'].append(f'DMARC: 1 record, p={p}' + (f', pct={t["pct"]}' if 'pct' in t else ''))
            if p == 'none':
                r['warnings'].append('DMARC: p=none only monitors; nothing is blocked. Move to quarantine/reject once every sender aligns.')
        if 'rua' not in t:
            r['warnings'].append('DMARC: no rua= (you receive no aggregate reports, so you cannot see who sends as you)')
        # RFC 9990 §4 (formerly RFC 7489 §7.1): a report address at another organizational domain
        # only receives reports if that domain publishes
        # <domain>._report._dmarc.<destination host> with v=DMARC1.
        for tag in ('rua', 'ruf'):
            for uri in t.get(tag, '').split(','):
                m = re.search(r'mailto:[^@]+@([^!,\s]+)', uri.strip(), re.I)
                if m and org_domain(m.group(1)) != org_domain(domain):
                    dest = m.group(1).lower()
                    auth = txt_starting(f'{domain}._report._dmarc.{dest}', 'v=DMARC1')
                    if auth:
                        r['ok'].append(f'DMARC: {tag} destination {dest} authorizes reports for {domain}')
                    else:
                        r['problems'].append(f'DMARC: {tag} sends to {dest}, but {domain}._report._dmarc.{dest} has no v=DMARC1 record, so receivers will not send those reports (RFC 9990 §4). Reporting services usually publish this for you once the domain is added in their dashboard.')

    # DKIM
    selectors = list(dict.fromkeys(DEFAULT_SELECTORS + list(extra_selectors)))
    found = []
    for s in selectors:
        name = f'{s}._domainkey.{domain}'
        txt = [t for t in dig(name, 'TXT') if 'p=' in t.replace(' ', '')]
        cname = dig(name, 'CNAME')
        if cname and not txt:  # an authoritative --server won't chase the CNAME; follow it ourselves
            txt = [t for t in dig(cname[0].rstrip('.'), 'TXT') if 'p=' in t.replace(' ', '')]
        if txt or cname:
            rec = txt[0] if txt else ''
            empty = bool(txt) and re.search(r'\bp=\s*(;|$)', rec) is not None
            found.append({'selector': s, 'cname': cname[0] if cname else None,
                          'bits': dkim_key_bits(rec) if rec else None, 'revoked': empty})
    r['dkim'] = {'checked': selectors, 'found': found}
    if found:
        r['ok'].append('DKIM: keys at ' + ', '.join(f['selector'] for f in found))
        for f in found:
            if f['bits'] == 1024:
                r['warnings'].append(f"DKIM: selector {f['selector']} is a 1024-bit key (RFC 8301 §3.2: signers SHOULD use at least 2048)")
            if f['revoked']:
                r['warnings'].append(f"DKIM: selector {f['selector']} has an empty p= (revoked key)")
    else:
        r['warnings'].append('DKIM: no key at any common selector. Not proof of absence: find the selector in a sent email\'s DKIM-Signature header (s=).')

    # Malformed records: a TXT that carries a version tag but doesn't start
    # with it (leading space, quote, or junk) is ignored by receivers, which
    # then behave as if the record were missing.
    for name, tag in ((domain, 'v=spf1'), (f'_dmarc.{domain}', 'v=DMARC1'),
                      (f'_mta-sts.{domain}', 'v=STSv1'), (f'_smtp._tls.{domain}', 'v=TLSRPTv1'),
                      (f'default._bimi.{domain}', 'v=BIMI1')):
        for rec in dig(name, 'TXT'):
            if tag.lower() in rec.lower() and not rec.lower().startswith(tag.lower()):
                r['problems'].append(f'{name}: record contains "{tag}" but does not start with it, so receivers ignore it: {rec[:80]!r}')

    # MTA-STS / TLS-RPT / BIMI
    sts = txt_starting(f'_mta-sts.{domain}', 'v=STSv1')
    r['mta_sts'] = {'txt': sts, 'policy': None}
    if len(sts) > 1:
        r['problems'].append(f'MTA-STS: {len(sts)} _mta-sts records; RFC 8461 §3.1: if not exactly one, senders treat the domain as having no policy')
    if sts:
        try:
            with urllib.request.urlopen(f'https://mta-sts.{domain}/.well-known/mta-sts.txt', timeout=10) as resp:
                ctype = resp.headers.get('Content-Type', '')
                r['mta_sts']['policy'] = resp.read(4000).decode('utf-8', 'replace')
            pol = r['mta_sts']['policy']
            fields = {}
            mxs = []
            for line in pol.splitlines():
                k, _, v = line.partition(':')
                k, v = k.strip().lower(), v.strip()
                if k == 'mx':
                    mxs.append(v.lower().rstrip('.'))
                elif k:
                    fields[k] = v
            mode = fields.get('mode', 'missing')
            issues = []
            if fields.get('version') != 'STSv1':
                issues.append('version is not STSv1')
            if mode not in ('enforce', 'testing', 'none'):
                issues.append(f'mode "{mode}" invalid')
            if not fields.get('max_age', '').isdigit():
                issues.append('max_age missing')
            if 'text/plain' not in ctype.lower():
                issues.append(f'served as "{ctype}", RFC 8461 §3.2 says senders SHOULD require text/plain')
            # Every live MX must match an mx: pattern, or enforce mode blocks mail to it.
            def covered(host):
                return any(host == p or (p.startswith('*.') and host.endswith(p[1:]) and host.count('.') == p.count('.')) for p in mxs)
            live = [m.split()[-1].lower().rstrip('.') for m in r['mx']]
            uncovered = [h for h in live if not covered(h)]
            if mode != 'none' and not mxs:
                issues.append('no mx: lines')
            elif uncovered and mode != 'none':
                issues.append('MX not covered by policy: ' + ', '.join(uncovered))
            if issues:
                (r['problems'] if mode == 'enforce' else r['warnings']).append(f'MTA-STS policy (mode {mode}): ' + '; '.join(issues))
            else:
                r['ok'].append(f'MTA-STS: TXT + valid policy (mode {mode}, {len(mxs)} mx pattern(s))')
        except Exception as e:
            r['problems'].append(f'MTA-STS: TXT present but policy file not reachable at https://mta-sts.{domain}/.well-known/mta-sts.txt ({type(e).__name__}). Senders that cached an old policy may keep applying it.')
    tlsrpt = txt_starting(f'_smtp._tls.{domain}', 'v=TLSRPTv1')
    r['tls_rpt'] = tlsrpt
    if tlsrpt and 'rua=' not in tlsrpt[0].replace(' ', ''):
        r['warnings'].append('TLS-RPT: record has no rua= (RFC 8460 §3), so no reports are sent')
    if sts and not tlsrpt and not any(x.startswith(f'_smtp._tls.{domain}:') for x in r['problems']):
        r['warnings'].append('TLS-RPT: MTA-STS is set up but there is no _smtp._tls record, so you will not hear about TLS failures')
    bimi = txt_starting(f'default._bimi.{domain}', 'v=BIMI1')
    r['bimi'] = bimi
    if bimi and r['dmarc'].get('tags', {}).get('p', '').lower() not in ('quarantine', 'reject'):
        r['warnings'].append('BIMI: record present but DMARC is not at enforcement (quarantine/reject), so logos will not show')
    return r


def report(r):
    L = [f"Email DNS check: {r['domain']}", '']
    if r['ns']:
        L.append('DNS hosted at: ' + ', '.join(r['ns']) + (f"  (looks like {', '.join(r['dns_host'])}, from the hostnames)" if r['dns_host'] else ''))
    L.append('MX: ' + (', '.join(r['mx']) or 'none') + (f"  (looks like {', '.join(r['mail_provider'])})" if r['mail_provider'] else ''))
    for rec in r['spf'].get('records', []):
        L.append(f'SPF: {rec}')
    if 'lookups' in r['spf']:
        L.append(f"SPF lookups: {r['spf']['lookups']} of 10   ending: {r['spf'].get('all')}")
        if r['spf'].get('authorized'):
            L.append('SPF authorizes: ' + '; '.join(r['spf']['authorized']))
    for rec in r['dmarc'].get('records', []):
        L.append(f'DMARC: {rec}')
    for f in r['dkim']['found']:
        L.append(f"DKIM {f['selector']}: " + (f"CNAME → {f['cname']}, " if f['cname'] else '') + (f"{f['bits']}-bit key" if f['bits'] else ('target has no key (NXDOMAIN or empty)' if f['cname'] else '?-bit key')) + (' (REVOKED)' if f['revoked'] else ''))
    L.append('MTA-STS: ' + ('yes' if r['mta_sts']['txt'] else 'no') + '   TLS-RPT: ' + ('yes' if r['tls_rpt'] else 'no') + '   BIMI: ' + ('yes' if r['bimi'] else 'no'))
    L.append('')
    for title, key in (('PROBLEMS', 'problems'), ('WARNINGS', 'warnings'), ('OK', 'ok')):
        if r[key]:
            L.append(f'{title}:')
            L += [f'  - {x}' for x in r[key]]
    return '\n'.join(L)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Read-only email DNS audit for a domain.')
    ap.add_argument('domain')
    ap.add_argument('--selector', action='append', default=[], help='extra DKIM selector to check at the domain (repeatable)')
    ap.add_argument('--key', action='append', default=[], help='a DKIM key seen in a real header, as selector:signing-domain (e.g. pic:mail.example.com); repeatable')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--server', help="nameserver to ask, e.g. the domain's own NS right after a change (the local resolver can serve the old value until the TTL expires). Only names inside the domain are asked there; vendor includes use the local resolver.")
    a = ap.parse_args()
    SERVER, SERVER_ZONE = a.server, a.domain.lower().rstrip('.')
    res = check(a.domain, a.selector)
    for k in a.key:
        sel, _, dom = k.partition(':')
        dom = dom or a.domain
        name = f'{sel}._domainkey.{dom}'
        txt = [t for t in dig(name, 'TXT') if 'p=' in t.replace(' ', '')]
        cname = dig(name, 'CNAME')
        hit = {'selector': f'{sel} @ {dom}', 'cname': cname[0] if cname else None, 'bits': dkim_key_bits(txt[0]) if txt else None, 'revoked': False}
        if txt or cname:
            res['dkim']['found'].append(hit)
            res['ok'].append(f'DKIM: key from header found at {name}')
        else:
            res['problems'].append(f'DKIM: no key published at {name} (mail signed with it will fail DKIM)')
    print(json.dumps(res, indent=2) if a.json else report(res))
    sys.exit(1 if res['problems'] else 0)
