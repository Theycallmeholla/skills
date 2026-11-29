#!/usr/bin/env python3
"""
access_inventory.py: list which credentials and tools are available for
email/DNS work, by NAME ONLY. Never prints a secret's value.

Usage:
  python3 access_inventory.py                       # environment + CLIs + MCP config
  python3 access_inventory.py path/to/.env other/.env.local   # also scan these files

What it looks at:
  - environment variable names and .env keys that match a known provider
  - CLIs on PATH that can change DNS or send mail (aws, wrangler, doctl, gcloud, ...)
  - MCP server names configured for Claude Code (~/.claude.json, .mcp.json)
Anything found is a candidate only: confirm with the user that the key is the
right account before using it, and never echo or log its value.
"""
import json
import os
import re
import shutil
import sys

# Provider -> regex over variable names. Broad on purpose; the user confirms.
PATTERNS = {
    'GoDaddy DNS API': r'GODADDY|GD_(API_)?(KEY|SECRET)',
    'Cloudflare': r'CLOUDFLARE|^CF_(API|ZONE|ACCOUNT)',
    'Namecheap': r'NAMECHEAP',
    'AWS (Route 53 / SES)': r'^AWS_(ACCESS_KEY_ID|SECRET_ACCESS_KEY|PROFILE|SESSION_TOKEN)',
    'DigitalOcean': r'DIGITALOCEAN|^DO_(API_)?TOKEN',
    'Porkbun': r'PORKBUN',
    'cPanel / WHM': r'CPANEL|WHM',
    'Google (Postmaster / Workspace admin)': r'GOOGLE_APPLICATION_CREDENTIALS|GOOGLE_.*(SERVICE|SA)_?(ACCOUNT|KEY)|POSTMASTER',
    'Microsoft 365 / Graph': r'AZURE_|MSGRAPH|GRAPH_(CLIENT|TENANT)|M365',
    'GoHighLevel / LeadConnector': r'^GHL_|HIGHLEVEL|LEADCONNECTOR',
    'SendGrid': r'SENDGRID',
    'Mailgun': r'MAILGUN',
    'Postmark': r'POSTMARK',
    'Mailchimp / Mandrill': r'MAILCHIMP|MANDRILL',
    'Brevo': r'BREVO|SENDINBLUE',
    'Amazon SES': r'^SES_',
    'Resend': r'RESEND',
    'HubSpot': r'HUBSPOT',
    'Klaviyo': r'KLAVIYO',
    'MXToolbox': r'MXTOOLBOX',
    'GlockApps': r'GLOCKAPPS',
    'Spamhaus DQS': r'SPAMHAUS|DQS',
    'Generic SMTP': r'^SMTP_(HOST|USER|PASS)',
}

CLIS = ['dig', 'curl', 'openssl', 'swaks', 'aws', 'wrangler', 'flarectl', 'doctl', 'gcloud', 'az', 'gh']


def match(name):
    return [p for p, rx in PATTERNS.items() if re.search(rx, name, re.I)]


def env_keys(path):
    keys = []
    try:
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                m = re.match(r'\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)', line)
                if m:
                    keys.append((m.group(1), bool(m.group(2).strip().strip('"\''))))
    except OSError as e:
        print(f'  cannot read {path}: {e.strerror}')
    return keys


def mcp_servers():
    names = {}
    for path in (os.path.expanduser('~/.claude.json'), os.path.join(os.getcwd(), '.mcp.json')):
        try:
            with open(path) as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        for n in (data.get('mcpServers') or {}):
            names[n] = path
        for proj in (data.get('projects') or {}).values():
            for n in (proj.get('mcpServers') or {}):
                names.setdefault(n, path + ' (project)')
    return names


def main(files):
    print('Credentials by name (values never shown):')
    hits = 0
    for k in sorted(os.environ):
        for p in match(k):
            print(f'  env   {k:40s} -> {p}')
            hits += 1
    for path in files:
        for k, has_value in env_keys(path):
            for p in match(k):
                print(f'  {path}: {k:30s} -> {p}' + ('' if has_value else '  (EMPTY)'))
                hits += 1
    if not hits:
        print('  none matched. Ask the user where keys live (a .env file, a password manager, a dashboard).')

    print('\nCLIs on PATH:')
    for c in CLIS:
        where = shutil.which(c)
        print(f'  {c:10s} {"yes  " + where if where else "no"}')

    print('\nMCP servers configured for Claude Code (names only; check your tool list for which are connected):')
    servers = mcp_servers()
    if servers:
        for n in sorted(servers):
            print(f'  {n}')
    else:
        print('  none found in ~/.claude.json or ./.mcp.json')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
