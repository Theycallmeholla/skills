#!/usr/bin/env python3
"""
parse_dmarc_reports.py: summarize DMARC aggregate (rua) reports, i.e. who is
sending mail as your domain and whether it passes.

Usage:
  python3 parse_dmarc_reports.py reports/            # a folder of reports
  python3 parse_dmarc_reports.py a.xml.gz b.zip c.eml  # any mix of files
  python3 parse_dmarc_reports.py reports/ --rdns     # add reverse DNS per IP
  python3 parse_dmarc_reports.py reports/ --json

Accepts .xml, .xml.gz / .gz, .zip, and .eml (the report email itself; its
attachments are unpacked). Standard library only; --rdns uses the system `dig`.

Element names follow the aggregate report format in RFC 9990 §3.1.1 (May
2026; same element names as RFC 7489 Appendix C, which it replaced; the
namespace it adds is stripped before parsing):
feedback/record/row/{source_ip,count,policy_evaluated/{disposition,dkim,spf}},
record/identifiers/header_from, record/auth_results/{dkim,spf}/{domain,result}.

policy_evaluated dkim/spf are the ALIGNED results (what DMARC used).
auth_results are the raw results and the domain each one checked, which is
how you tell "signed, but as the ESP's domain" from "not signed at all".
"""
import argparse
import email
import gzip
import io
import json
import os
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from email import policy


def xml_blobs_from_bytes(name, data):
    """Yield (label, xml_bytes) from one file's bytes, whatever its wrapper."""
    low = name.lower()
    if data[:2] == b'\x1f\x8b' or low.endswith('.gz'):
        try:
            yield name, gzip.decompress(data)
        except OSError as e:
            print(f'skip {name}: bad gzip ({e})', file=sys.stderr)
        return
    if data[:2] == b'PK' or low.endswith('.zip'):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for inner in z.namelist():
                    yield from xml_blobs_from_bytes(f'{name}:{inner}', z.read(inner))
        except zipfile.BadZipFile as e:
            print(f'skip {name}: bad zip ({e})', file=sys.stderr)
        return
    if low.endswith('.eml'):
        msg = email.message_from_bytes(data, policy=policy.default)
        for part in msg.walk():
            fn = part.get_filename()
            if fn:
                yield from xml_blobs_from_bytes(f'{name}:{fn}', part.get_payload(decode=True) or b'')
        return
    if data.lstrip()[:1] == b'<':
        yield name, data


def text(el, path, default=''):
    found = el.find(path)
    return (found.text or '').strip() if found is not None and found.text else default


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    # Some reporters add a namespace; strip it so plain paths work.
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    meta = {
        'org': text(root, 'report_metadata/org_name'),
        'report_id': text(root, 'report_metadata/report_id'),
        'begin': text(root, 'report_metadata/date_range/begin'),
        'end': text(root, 'report_metadata/date_range/end'),
        'domain': text(root, 'policy_published/domain'),
        'p': text(root, 'policy_published/p'),
    }
    rows = []
    for rec in root.findall('record'):
        rows.append({
            'ip': text(rec, 'row/source_ip'),
            'count': int(text(rec, 'row/count', '0') or 0),
            'disposition': text(rec, 'row/policy_evaluated/disposition'),
            'dkim_aligned': text(rec, 'row/policy_evaluated/dkim'),
            'spf_aligned': text(rec, 'row/policy_evaluated/spf'),
            'header_from': text(rec, 'identifiers/header_from'),
            'envelope_from': text(rec, 'identifiers/envelope_from'),
            'dkim': [(text(d, 'domain'), text(d, 'selector'), text(d, 'result')) for d in rec.findall('auth_results/dkim')],
            'spf': [(text(s, 'domain'), text(s, 'result')) for s in rec.findall('auth_results/spf')],
        })
    return meta, rows


def rdns(ip):
    try:
        out = subprocess.run(['dig', '+short', '-x', ip], capture_output=True, text=True, timeout=10).stdout.split()
        return out[0].rstrip('.') if out else ''
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return ''


def main():
    ap = argparse.ArgumentParser(description='Summarize DMARC aggregate reports.')
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--rdns', action='store_true', help='reverse-DNS each source IP (helps name the sender)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    files = []
    for p in a.paths:
        if os.path.isdir(p):
            for dp, _, fns in os.walk(p):
                files += [os.path.join(dp, f) for f in sorted(fns)]
        else:
            files.append(p)

    reports, seen_ids = [], set()
    by_ip = defaultdict(lambda: {'count': 0, 'pass': 0, 'fail': 0, 'dispositions': defaultdict(int),
                                 'header_from': set(), 'dkim': set(), 'spf': set(), 'orgs': set()})
    for f in files:
        with open(f, 'rb') as fh:
            data = fh.read()
        for label, blob in xml_blobs_from_bytes(os.path.basename(f), data):
            try:
                meta, rows = parse(blob)
            except ET.ParseError as e:
                print(f'skip {label}: not valid XML ({e})', file=sys.stderr)
                continue
            key = (meta['org'], meta['report_id'])
            if key in seen_ids:  # the same report delivered twice
                continue
            seen_ids.add(key)
            reports.append(meta)
            for r in rows:
                s = by_ip[r['ip']]
                s['count'] += r['count']
                passed = 'pass' in (r['dkim_aligned'], r['spf_aligned'])
                s['pass' if passed else 'fail'] += r['count']
                s['dispositions'][r['disposition'] or '?'] += r['count']
                s['header_from'].add(r['header_from'])
                s['dkim'].update(f'{d or "?"}{"/" + sel if sel else ""}={res}' for d, sel, res in r['dkim'])
                s['spf'].update(f'{d or "?"}={res}' for d, res in r['spf'])
                s['orgs'].add(meta['org'])

    if not reports:
        print('No DMARC aggregate reports found in the given paths.')
        return 1

    total = sum(s['count'] for s in by_ip.values())
    failing = sum(s['fail'] for s in by_ip.values())
    rows = sorted(by_ip.items(), key=lambda kv: -kv[1]['count'])
    out = []
    for ip, s in rows:
        out.append({
            'ip': ip, 'rdns': rdns(ip) if a.rdns else None, 'messages': s['count'],
            'dmarc_pass': s['pass'], 'dmarc_fail': s['fail'], 'dispositions': dict(s['dispositions']),
            'header_from': sorted(s['header_from']), 'dkim': sorted(s['dkim']), 'spf': sorted(s['spf']),
            'reported_by': sorted(s['orgs']),
        })

    if a.json:
        print(json.dumps({'reports': len(reports), 'messages': total, 'failing': failing, 'sources': out}, indent=2))
        return 0

    domains = sorted({m['domain'] for m in reports})
    orgs = sorted({m['org'] for m in reports})
    begins = [int(m['begin']) for m in reports if m['begin'].isdigit()]
    ends = [int(m['end']) for m in reports if m['end'].isdigit()]
    import datetime as dt
    span = ''
    if begins and ends:
        f = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime('%Y-%m-%d')
        span = f' covering {f(min(begins))} to {f(max(ends))} (UTC)'
    print(f"{len(reports)} report(s) for {', '.join(domains)} from {', '.join(orgs)}{span}")
    print(f'{total} messages, {failing} failed DMARC ({(100 * failing / total if total else 0):.1f}%)\n')
    for r in out:
        tag = 'PASS' if r['dmarc_fail'] == 0 else ('FAIL' if r['dmarc_pass'] == 0 else 'MIXED')
        print(f"[{tag}] {r['ip']}" + (f"  ({r['rdns']})" if r['rdns'] else '') + f"  {r['messages']} msgs, {r['dmarc_fail']} failed")
        print(f"   From: {', '.join(r['header_from'])}   disposition: {r['dispositions']}")
        print(f"   DKIM: {', '.join(r['dkim']) or 'none'}")
        print(f"   SPF:  {', '.join(r['spf']) or 'none'}")
    print('\nRead it: a FAIL source that is yours needs DKIM set up as your domain (or SPF with a')
    print('custom return-path). A FAIL source you do not recognize is someone else using your')
    print('name: that is what p=quarantine/reject blocks, once every source of yours passes.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
