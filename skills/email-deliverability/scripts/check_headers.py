#!/usr/bin/env python3
"""
check_headers.py: read one delivered email's headers and say whether it
authenticated, and for which domain.

Usage:
  python3 check_headers.py message.eml
  python3 check_headers.py - < message.eml        # raw message on stdin

Input: the raw message (Gmail: ⋮ → "Show original" → "Download original";
or the Gmail API/MCP with format RAW). Standard library only.

It reads the Authentication-Results header added by the RECEIVING server
(the top-most one; lower ones can be forged by anyone upstream) and reports:
  - SPF result and the domain it checked (the Return-Path / envelope sender)
  - each DKIM signature's result and signing domain (d=)
  - the DMARC result
  - alignment: does the SPF domain or a passing DKIM d= share the From
    header's organizational domain? DMARC passes only if one aligns
    (RFC 9989 §4.4; formerly RFC 7489 §3.1). This is the check that catches "delivered, but signed
    as the ESP's domain, not yours".
Placement (Inbox vs Spam) is NOT in the headers; see SKILL.md.
"""
import email
import ipaddress
import re
import subprocess
import sys
from email import policy

# Minimal multi-label public suffixes, so "a.co.uk" isn't treated as "co.uk".
# For anything unusual, check alignment by hand.
MULTI = {'co.uk', 'org.uk', 'ac.uk', 'gov.uk', 'com.au', 'net.au', 'org.au', 'co.nz', 'com.br', 'co.jp', 'com.mx', 'co.za', 'co.in'}


def org_domain(d):
    d = (d or '').lower().strip('.').strip()
    parts = d.split('.')
    if len(parts) >= 3 and '.'.join(parts[-2:]) in MULTI:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:])


def addr_domain(v):
    m = re.search(r'@([A-Za-z0-9.-]+)', v or '')
    return m.group(1).lower() if m else None


def dig(name, rtype):
    try:
        out = subprocess.run(['dig', '+short', '+time=3', '+tries=2', rtype, name], capture_output=True, text=True, timeout=15).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []
    return [l.strip().rstrip('.') for l in out.splitlines() if l.strip() and not l.startswith(';')]


def sending_ip(msg, ar):
    """The IP the receiving server accepted the message from."""
    for h in msg.get_all('Received-SPF') or []:
        m = re.search(r'client-ip=([0-9a-fA-F:.]+)', str(h))  # RFC 7208 §9.1
        if m:
            return m.group(1)
    m = re.search(r'designates ([0-9a-fA-F:.]+) as permitted sender', ar)
    if m:
        return m.group(1)
    for h in msg.get_all('Received') or []:
        for cand in re.findall(r'\[([0-9a-fA-F:.]+)\]', str(h)):
            try:
                if ipaddress.ip_address(cand).is_global:
                    return cand
            except ValueError:
                pass
    return None


def fcrdns(ip):
    """(ptr hostname, forward-confirmed?) per Google's PTR requirement:
    PTR resolves to a hostname whose A/AAAA resolves back to the same IP."""
    ptrs = dig_ptr(ip)
    for host in ptrs:
        fwd = dig(host, 'AAAA' if ':' in ip else 'A')
        if ip in fwd:
            return host, True
    return (ptrs[0] if ptrs else None), False


def dig_ptr(ip):
    try:
        out = subprocess.run(['dig', '+short', '+time=3', '+tries=2', '-x', ip], capture_output=True, text=True, timeout=15).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return []
    return [l.strip().rstrip('.') for l in out.splitlines() if l.strip() and not l.startswith(';')]


def main(raw):
    msg = email.message_from_bytes(raw, policy=policy.default)
    from_dom = addr_domain(str(msg.get('From', '')))
    rp_dom = addr_domain(str(msg.get('Return-Path', '')))
    ars = msg.get_all('Authentication-Results') or []
    out = [f"From: {msg.get('From')}", f"Return-Path: {msg.get('Return-Path')}", f"Subject: {msg.get('Subject')}", '']
    if not ars:
        out.append('No Authentication-Results header. Was this copied from the SENT folder? Use the copy the recipient received.')
        print('\n'.join(out))
        return 1
    ar = re.sub(r'\s+', ' ', str(ars[0]))
    out.append('Authentication-Results (receiving server): ' + ar[:600])
    out.append('')

    spf = re.search(r'\bspf=(\w+)(?:[^;]*?smtp\.mailfrom=([^\s;]+))?', ar)
    dmarc = re.search(r'\bdmarc=(\w+)(?:[^;]*?header\.from=([^\s;]+))?', ar)
    dkims = re.findall(r'\bdkim=(\w+)[^;]*?header\.(?:d|i)=@?([^\s;]+)', ar)

    spf_res = spf.group(1) if spf else 'none'
    spf_dom = addr_domain(spf.group(2)) or (spf.group(2) or '').lower() if spf and spf.group(2) else rp_dom
    out.append(f'SPF:   {spf_res}   (checked domain: {spf_dom or "unknown"})')
    for res, d in dkims:
        out.append(f'DKIM:  {res}   (signed as: {d.lower()})')
    if not dkims:
        out.append('DKIM:  none found in Authentication-Results')
    out.append(f"DMARC: {dmarc.group(1) if dmarc else 'none'}   (From domain: {from_dom})")
    out.append('')

    fo = org_domain(from_dom)
    spf_aligned = spf_res == 'pass' and spf_dom and org_domain(spf_dom) == fo
    dkim_aligned = [d for res, d in dkims if res == 'pass' and org_domain(d) == fo]
    out.append(f"Alignment with {from_dom} (relaxed, org domain {fo}):")
    out.append(f"  SPF  {'ALIGNED' if spf_aligned else 'not aligned'}" + ('' if spf_aligned else f'  (passing domain is {spf_dom})' if spf_res == 'pass' else ''))
    out.append(f"  DKIM {'ALIGNED via ' + ', '.join(dkim_aligned) if dkim_aligned else 'not aligned'}")
    ok = bool(spf_aligned or dkim_aligned)
    out.append('')

    # Other things mailbox providers check (see references/sources.md §1, §3).
    out.append('Other sender checks:')
    for sig in msg.get_all('DKIM-Signature') or []:
        sig = re.sub(r'\s+', '', str(sig))
        alg = re.search(r'(?:^|;)a=([^;]+)', sig)
        d = re.search(r'(?:^|;)d=([^;]+)', sig)
        sel = re.search(r'(?:^|;)s=([^;]+)', sig)
        line = f"  DKIM-Signature d={d.group(1) if d else '?'} s={sel.group(1) if sel else '?'} a={alg.group(1) if alg else '?'}"
        if alg and alg.group(1).lower() == 'rsa-sha1':
            line += '  <- rsa-sha1 MUST NOT be used (RFC 8301 §3.1)'
        out.append(line)
    ip = sending_ip(msg, ar)
    if ip:
        host, confirmed = fcrdns(ip)
        if confirmed:
            out.append(f'  Sending IP {ip}: PTR {host}, forward-confirmed (meets Gmail/Yahoo reverse DNS requirement)')
        elif host:
            out.append(f'  Sending IP {ip}: PTR {host}, but it does NOT resolve back to {ip} (Gmail requires forward-confirmed reverse DNS)')
        else:
            out.append(f'  Sending IP {ip}: no PTR record (Gmail and Yahoo require valid reverse DNS)')
    else:
        out.append('  Sending IP: not found in the headers')
    tls = [h for h in (msg.get_all('Received') or []) if re.search(r'\bwith\s+(E?SMTPS|ESMTPSA)\b|\btls\s*1|TLS1_[0-9]|version=TLS', str(h), re.I)]
    out.append('  TLS: ' + ('a Received hop records an encrypted connection (ESMTPS/TLS, RFC 3848)' if tls else 'no Received hop shows TLS; check the full raw headers before concluding it was unencrypted'))
    lu, lup = msg.get('List-Unsubscribe'), msg.get('List-Unsubscribe-Post')
    if lu and lup and 'one-click' in str(lup).lower() and 'https://' in str(lu).lower():
        out.append('  Unsubscribe: List-Unsubscribe (https) + List-Unsubscribe-Post one-click present (meets Gmail marketing requirement)')
    elif lu:
        out.append('  Unsubscribe: List-Unsubscribe present but not Gmail one-click (needs an https URL plus "List-Unsubscribe-Post: List-Unsubscribe=One-Click"). Only matters for marketing/promotional mail.')
    else:
        out.append('  Unsubscribe: no List-Unsubscribe header. Fine for 1:1 and transactional mail; required for marketing mail to Gmail bulk-sender standards.')
    out.append('')
    if ok and not dmarc:
        out.append('NOTE: the receiving server reported no DMARC result even though this sender aligns. Usually the From domain has zero or several DMARC records (RFC 9989 §4.10: multiple records are all discarded). Run check_domain.py on it.')
    if ok:
        out.append('VERDICT: authenticated as the From domain. DMARC can pass for this sender.')
    else:
        out.append('VERDICT: NOT aligned. This sender would fail DMARC for the From domain; with p=quarantine/reject it would be junked or bounced. Set up DKIM for this sender as the From domain (custom/dedicated sending domain).')
    print('\n'.join(out))
    return 0 if ok else 2


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(64)
    data = sys.stdin.buffer.read() if sys.argv[1] == '-' else open(sys.argv[1], 'rb').read()
    sys.exit(main(data))
