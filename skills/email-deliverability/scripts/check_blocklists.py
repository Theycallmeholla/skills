#!/usr/bin/env python3
"""
check_blocklists.py: look up sending IPs and domains on DNS blocklists, and
tell a real listing apart from a refused query.

Usage:
  python3 check_blocklists.py 203.0.113.7 example.com      # any mix of IPs and domains
  python3 check_blocklists.py 203.0.113.7 --resolver 192.0.2.53   # ask a specific DNS server
  SPAMHAUS_DQS_KEY=... python3 check_blocklists.py 203.0.113.7    # use Spamhaus DQS

Where the IPs come from: a delivered message (check_headers.py prints the
sending IP), the ip4: entries in the domain's SPF, or the ESP's dashboard.
An ESP's shared IP being listed is the ESP's problem to raise, not the user's.

Why refusals matter (references/dns-hosts-and-tools.md, Part C):
  Spamhaus answers queries that arrive through big public resolvers (Google,
  Cloudflare, Quad9, ...) with 127.255.255.254 instead of a result. SURBL and
  URIBL answer refused queries with 127.0.0.1. Both look like "listed" to a
  naive check and are not. When that happens this script says so; rerun with
  --resolver pointing at a non-public resolver, or set SPAMHAUS_DQS_KEY (free
  Data Query Service for small non-commercial use), or use the web lookups.

Standard library only; uses the system `dig`.
"""
import argparse
import ipaddress
import os
import subprocess
import sys

# Spamhaus return codes that are errors, not listings (Spamhaus "check your
# return codes" page, quoted in references).
SPAMHAUS_ERRORS = {
    '127.255.255.252': 'typing error in the list name',
    '127.255.255.254': 'refused: query came through a public/open resolver or an IP with generic reverse DNS',
    '127.255.255.255': 'refused: too many queries',
}
# Listing meanings from Spamhaus's zone docs table (summarized, per references).
ZEN_CODES = {
    '127.0.0.2': 'SBL (spam source)', '127.0.0.3': 'CSS (snowshoe/low reputation)', '127.0.0.9': 'DROP',
    '127.0.0.4': 'XBL (exploited/infected host)', '127.0.0.10': 'PBL (IP range not meant to send mail directly)',
    '127.0.0.11': 'PBL (IP range not meant to send mail directly)', '127.0.0.30': 'BCL',
}
DBL_CODES = {
    '127.0.1.2': 'low-reputation domain', '127.0.1.4': 'phishing', '127.0.1.5': 'malware', '127.0.1.6': 'botnet C&C',
}

WEB_LOOKUPS = {
    'Spamhaus': 'https://check.spamhaus.org',
    'SpamCop': 'https://www.spamcop.net/bl.shtml',
    'Barracuda': 'https://www.barracudacentral.org/lookups',
    'SURBL': 'https://www.surbl.org/surbl-analysis',
    'URIBL': 'https://admin.uribl.com',
}


def dig_a(name, resolver):
    cmd = ['dig', '+short', '+time=3', '+tries=2', 'A', name]
    if resolver:
        cmd.insert(1, '@' + resolver)
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=15).stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None
    return [l.strip() for l in out.splitlines() if l.strip() and not l.startswith(';')]


def reverse_ip(ip):
    a = ipaddress.ip_address(ip)
    if a.version == 4:
        return '.'.join(reversed(ip.split('.')))
    return '.'.join(reversed(a.exploded.replace(':', '')))


def interpret(listname, answers):
    """(status, detail) where status is clean / LISTED / REFUSED / ERROR."""
    if answers is None:
        return 'ERROR', 'dig failed or timed out'
    if not answers:
        return 'clean', 'not listed'
    if listname.startswith('Spamhaus'):
        errs = [SPAMHAUS_ERRORS[a] for a in answers if a in SPAMHAUS_ERRORS]
        if errs:
            return 'REFUSED', errs[0]
        table = DBL_CODES if 'DBL' in listname else ZEN_CODES
        meaning = ', '.join(table.get(a, a) for a in answers)
        if 'DBL' in listname and any(a.startswith('127.0.1.1') for a in answers):
            meaning += ' (127.0.1.10x = legitimate domain flagged as abused)'
        return 'LISTED', meaning
    if listname in ('SURBL', 'URIBL'):
        if answers == ['127.0.0.1']:
            return 'REFUSED', 'refused (127.0.0.1): usually a shared/public resolver'
        return 'LISTED', 'answer ' + ', '.join(answers) + ' (bitmask; see the list\'s lookup page for which sub-list)'
    # SpamCop: return codes were not verified in references; report the raw answer.
    return 'LISTED?', 'answer ' + ', '.join(answers) + ' (return codes not verified; confirm on the web lookup)'


def canary(zone_suffix, is_ip, resolver):
    """RFC 5782 §5: IPv4 lists MUST list 127.0.0.2 and MUST NOT list
    127.0.0.1; domain lists MUST list "test". If the test entry doesn't come
    back as a listing, this list isn't answering us (blocked resolver, dead
    mirror), so an empty answer for the real target means nothing."""
    q = f'2.0.0.127.{zone_suffix}' if is_ip else f'test.{zone_suffix}'
    ans = dig_a(q, resolver)
    if not ans:
        return False, 'no answer for its test entry'
    if any(a in SPAMHAUS_ERRORS for a in ans):
        return False, SPAMHAUS_ERRORS[next(a for a in ans if a in SPAMHAUS_ERRORS)]
    if ans == ['127.0.0.1']:
        return False, 'refused (127.0.0.1)'
    return True, 'test entry answered ' + ','.join(ans)


def main():
    ap = argparse.ArgumentParser(description='DNS blocklist lookups for IPs and domains.')
    ap.add_argument('targets', nargs='+', help='IPv4/IPv6 addresses and/or domains')
    ap.add_argument('--resolver', help='DNS server to query (avoid public resolvers; see docstring)')
    a = ap.parse_args()
    dqs = os.environ.get('SPAMHAUS_DQS_KEY')

    rows = []
    canaries = {}
    for t in a.targets:
        try:
            ipaddress.ip_address(t)
            is_ip = True
        except ValueError:
            is_ip = False
        if is_ip:
            rev = reverse_ip(t)
            zen = f'{dqs}.zen.dq.spamhaus.net' if dqs else 'zen.spamhaus.org'
            checks = [('Spamhaus ZEN' + (' (DQS)' if dqs else ''), rev, zen)]
            if ipaddress.ip_address(t).version == 4:
                checks.append(('SpamCop', rev, 'bl.spamcop.net'))
        else:
            d = t.lower().strip('.')
            dbl = f'{dqs}.dbl.dq.spamhaus.net' if dqs else 'dbl.spamhaus.org'
            checks = [('Spamhaus DBL' + (' (DQS)' if dqs else ''), d, dbl), ('SURBL', d, 'multi.surbl.org'), ('URIBL', d, 'multi.uribl.com')]
        for name, label, zone in checks:
            q = f'{label}.{zone}'
            key = (zone, is_ip)
            if key not in canaries:
                canaries[key] = canary(zone, is_ip, a.resolver)
            live, why = canaries[key]
            status, detail = interpret(name, dig_a(q, a.resolver))
            if not live and status in ('clean', 'REFUSED'):
                status, detail = 'UNKNOWN', f'list is not answering ({why}); "not listed" can\'t be trusted'
            rows.append((t, name, status, detail))

    w = max(len(r[0]) for r in rows)
    for t, name, status, detail in rows:
        print(f'{t:<{w}}  {name:<20} {status:<8} {detail}')

    refused = [r for r in rows if r[2] in ('REFUSED', 'UNKNOWN')]
    listed = [r for r in rows if r[2].startswith('LISTED')]
    print()
    if refused:
        print(f'{len(refused)} lookup(s) were REFUSED or UNKNOWN, so those lists told you nothing. Rerun with --resolver <a non-public DNS server>,')
        print('set SPAMHAUS_DQS_KEY for Spamhaus, or use the web lookups below.')
    if listed:
        print('Before acting on a listing, confirm it on the list\'s own web lookup, find who controls the IP/domain,')
        print('and fix the cause before requesting removal (references/playbooks.md recipe 14).')
    print('Not checked by DNS here: Barracuda (its DNS zone rules could not be verified). Web lookups:')
    for k, v in WEB_LOOKUPS.items():
        print(f'  {k}: {v}')
    return 1 if listed else 0


if __name__ == '__main__':
    sys.exit(main())
