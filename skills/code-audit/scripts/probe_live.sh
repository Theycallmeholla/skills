#!/usr/bin/env bash
# probe_live.sh — read-only checks against a deployed site
#
# Usage: scripts/probe_live.sh <https://example.com>
#
# Covers the "(live)" items in references/vibe-coded-apps.md: exposed .git, public
# .env/backup files, source maps, secrets in shipped JavaScript, open admin tools,
# third-party script hosts, security headers, cookie flags, CORS, and cache headers.
#
# Sends only GET requests to the home page, its own scripts, and a short fixed list of
# well-known paths (about 40 requests). No fuzzing, no login, no payloads.
# Run it only against a site the owner has authorized you to test.
#
# Never prints secret values: found keys are masked, .env files show variable names only.
#
# Limits: scans only scripts referenced from the home page HTML, so code-split chunks
# loaded later are missed. Private-page caching (item 29) needs a signed-in request and
# is not checked here. Subdomain takeover (item 30) needs a DNS listing; check by hand.

set -uo pipefail

URL="${1:-}"
if [[ -z "$URL" || ! "$URL" =~ ^https?:// ]]; then
  echo "Usage: $0 <https://example.com>" >&2
  exit 1
fi

UA="code-audit-probe/1.0"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
FLAGS=0

LOWS=0
flag() { echo "  [FLAG] $*"; FLAGS=$((FLAGS + 1)); }
low()  { echo "  [low]  $*"; LOWS=$((LOWS + 1)); }
ok()   { echo "  [ok]   $*"; }
info() { echo "  [info] $*"; }
section() { echo; echo "== $* =="; }

# get <url> <body-file> [extra curl args...] -> prints "status content-type"
get() {
  local url="$1" out="$2"; shift 2
  curl -sS --max-time 15 --max-filesize 5000000 -A "$UA" -o "$out" \
    -w '%{http_code} %{content_type}' "$@" "$url" 2>/dev/null || true
}

mask() { local s="$1"; echo "${s:0:8}…(${#s} chars)"; }

b64url_decode() {
  local s="$1"
  s=$(printf '%s' "$s" | tr '_-' '/+')
  while (( ${#s} % 4 )); do s="$s="; done
  printf '%s' "$s" | base64 -d 2>/dev/null || printf '%s' "$s" | base64 -D 2>/dev/null
}

# ---------------------------------------------------------------------------
section "Target"
FINAL=$(curl -sS -L --max-time 15 -A "$UA" -o /dev/null -w '%{url_effective}' "$URL" 2>/dev/null)
if [[ -z "$FINAL" ]]; then
  echo "  Could not reach $URL" >&2
  exit 1
fi
ORIGIN=$(printf '%s' "$FINAL" | sed -E 's#^(https?://[^/]+).*#\1#')
HOST=$(printf '%s' "$ORIGIN" | sed -E 's#^https?://##')
echo "  Requested: $URL"
echo "  Landed on: $FINAL"
echo "  Origin:    $ORIGIN"

HOME_STATUS=$(get "$FINAL" "$TMP/home.html" -D "$TMP/home.headers")
echo "  Home page: HTTP ${HOME_STATUS%% *}"
# header lookup, case-insensitive, value only
hdr() { grep -i "^$1:" "$TMP/home.headers" | tail -1 | cut -d: -f2- | sed 's/^ *//' | tr -d '\r'; }

# ---------------------------------------------------------------------------
section "Exposed .git (item 20)"
s=$(get "$ORIGIN/.git/HEAD" "$TMP/git_head")
if [[ "${s%% *}" == "200" ]] && grep -qE '^(ref: |[0-9a-f]{40})' "$TMP/git_head"; then
  flag "/.git/HEAD is public: the repository can be downloaded"
else
  ok "/.git/HEAD not served (HTTP ${s%% *})"
fi
s=$(get "$ORIGIN/.git/config" "$TMP/git_config")
if [[ "${s%% *}" == "200" ]] && grep -q '\[core\]' "$TMP/git_config"; then
  flag "/.git/config is public"
else
  ok "/.git/config not served (HTTP ${s%% *})"
fi

# ---------------------------------------------------------------------------
section ".env and backup files (item 21)"
for p in .env .env.local .env.production .env.backup; do
  s=$(get "$ORIGIN/$p" "$TMP/envfile")
  code="${s%% *}"; ctype="${s#* }"
  if [[ "$code" == "200" && "$ctype" != *html* ]] && grep -qE '^[A-Z][A-Z0-9_]*=' "$TMP/envfile"; then
    names=$(grep -oE '^[A-Z][A-Z0-9_]*' "$TMP/envfile" | head -8 | tr '\n' ' ')
    flag "/$p is public. Variable names (values hidden): $names"
  else
    ok "/$p not served (HTTP $code)"
  fi
done
for p in backup.zip site.zip www.zip backup.sql db.sql dump.sql database.sql backup.tar.gz; do
  s=$(get "$ORIGIN/$p" "$TMP/backup" -r 0-1023)
  code="${s%% *}"; ctype="${s#* }"
  if [[ ( "$code" == "200" || "$code" == "206" ) && "$ctype" != *html* && -s "$TMP/backup" ]]; then
    flag "/$p is served (HTTP $code, $ctype)"
  fi
done
ok "Checked 8 common backup names (only hits are listed)"

# ---------------------------------------------------------------------------
section "Admin and debug tools (item 23)"
check_tool() {
  local path="$1" marker="$2" label="$3"
  local s; s=$(get "$ORIGIN$path" "$TMP/tool")
  if [[ "${s%% *}" == "200" ]] && grep -qi "$marker" "$TMP/tool"; then
    flag "$label reachable at $path"
  fi
}
check_tool /adminer.php            'adminer'              "Adminer"
check_tool /phpmyadmin/            'phpmyadmin'           "phpMyAdmin"
check_tool /api-docs               'swagger'              "Swagger / API docs"
check_tool /swagger-ui.html        'swagger'              "Swagger UI"
check_tool /server-status          'Apache Server Status' "Apache server-status"
s=$(get "$ORIGIN/api/debug" "$TMP/tool")
code="${s%% *}"; ctype="${s#* }"
if [[ "$code" == "200" && "$ctype" != *html* ]]; then
  flag "/api/debug answers with HTTP 200 ($ctype). Check what it returns"
fi
ok "Checked 6 well-known paths (only hits are listed)"

# ---------------------------------------------------------------------------
section "Security headers (items 24, 28)"
for h in strict-transport-security content-security-policy x-content-type-options referrer-policy; do
  v=$(hdr "$h")
  if [[ -n "$v" ]]; then ok "$h: ${v:0:90}"; else low "$h missing"; fi
done
xfo=$(hdr x-frame-options)
csp=$(hdr content-security-policy)
if [[ -n "$xfo" ]] || [[ "$csp" == *frame-ancestors* ]]; then
  ok "Framing restricted (clickjacking, item 28)"
else
  low "No X-Frame-Options or CSP frame-ancestors: the site can be framed (clickjacking, item 28)"
fi
pb=$(hdr x-powered-by); sv=$(hdr server)
[[ -n "$pb" ]] && info "X-Powered-By: $pb (reveals the stack; harmless alone)"
[[ -n "$sv" ]] && info "Server: $sv"

# ---------------------------------------------------------------------------
section "Cookies set by the home page"
if grep -qi '^set-cookie:' "$TMP/home.headers"; then
  grep -i '^set-cookie:' "$TMP/home.headers" | tr -d '\r' | while IFS= read -r line; do
    name=$(printf '%s' "$line" | sed -E 's/^[^:]*: *([^=]+)=.*/\1/')
    missing=""
    printf '%s' "$line" | grep -qi '; *secure'   || missing="$missing Secure"
    printf '%s' "$line" | grep -qi '; *httponly' || missing="$missing HttpOnly"
    printf '%s' "$line" | grep -qi '; *samesite' || missing="$missing SameSite"
    if [[ -n "$missing" ]]; then
      echo "  [info] cookie '$name' lacks:$missing (matters only if it is a session cookie)"
    else
      echo "  [ok]   cookie '$name' has Secure, HttpOnly, SameSite"
    fi
  done
else
  info "No cookies set on the home page"
fi

# ---------------------------------------------------------------------------
section "CORS"
curl -sS --max-time 15 -A "$UA" -H "Origin: https://probe.invalid" -D "$TMP/cors.headers" \
  -o /dev/null "$FINAL" 2>/dev/null
acao=$(grep -i '^access-control-allow-origin:' "$TMP/cors.headers" | tail -1 | cut -d: -f2- | tr -d ' \r')
acac=$(grep -i '^access-control-allow-credentials:' "$TMP/cors.headers" | tail -1 | cut -d: -f2- | tr -d ' \r')
if [[ "$acao" == "https://probe.invalid" ]]; then
  if [[ "$acac" == "true" ]]; then
    flag "Reflects any Origin WITH credentials: other sites can read signed-in responses"
  else
    flag "Reflects any Origin (without credentials). Check API routes the same way"
  fi
elif [[ -n "$acao" ]]; then
  info "Access-Control-Allow-Origin: $acao"
else
  ok "No CORS header for a foreign Origin on the home page"
fi

# ---------------------------------------------------------------------------
section "Cache headers on the home page (item 29)"
for h in cache-control cf-cache-status x-vercel-cache x-nextjs-cache age; do
  v=$(hdr "$h"); [[ -n "$v" ]] && info "$h: $v"
done
info "Repeat this by hand on a signed-in page: personalized pages need Cache-Control: private, no-store"

# ---------------------------------------------------------------------------
section "Scripts loaded by the home page (items 19, 22, 24)"
grep -oiE '<script[^>]*src="[^"]+"' "$TMP/home.html" 2>/dev/null \
  | sed -E 's/.*src="([^"]+)".*/\1/' | sed 's/&amp;/\&/g' > "$TMP/srcs"
: > "$TMP/own"; : > "$TMP/third"
while IFS= read -r src; do
  case "$src" in
    //*)        abs="https:$src" ;;
    http*://*)  abs="$src" ;;
    /*)         abs="$ORIGIN$src" ;;
    *)          abs="$ORIGIN/$src" ;;
  esac
  h=$(printf '%s' "$abs" | sed -E 's#^https?://([^/]+).*#\1#')
  if [[ "$h" == "$HOST" ]]; then echo "$abs" >> "$TMP/own"; else echo "$h" >> "$TMP/third"; fi
done < "$TMP/srcs"

own_n=$(wc -l < "$TMP/own" | tr -d ' ')
echo "  $own_n same-origin scripts; third-party script hosts:"
if [[ -s "$TMP/third" ]]; then
  sort -u "$TMP/third" | while IFS= read -r h; do
    if [[ "$h" == *polyfill.io* || "$h" == *polyfill.com* ]]; then
      echo "  [FLAG] $h (polyfill.io/.com served malware in 2024; remove)"
    else
      echo "    - $h"
    fi
  done
  grep -qE 'polyfill\.(io|com)' "$TMP/third" && FLAGS=$((FLAGS + 1))
else
  echo "    (none)"
fi

# Download own scripts (max 20) for source-map and secret checks; scan the HTML too.
cp "$TMP/home.html" "$TMP/js_0.txt"
i=0; maps=0
while IFS= read -r js && (( i < 20 )); do
  i=$((i + 1))
  get "$js" "$TMP/js_$i.txt" >/dev/null
  ms=$(get "$js.map" "$TMP/map")
  if [[ "${ms%% *}" == "200" ]] && head -c 200 "$TMP/map" | grep -q '"version"'; then
    maps=$((maps + 1))
    [[ $maps -le 3 ]] && echo "  [FLAG] source map served: ${js#$ORIGIN}.map"
  fi
done < "$TMP/own"
if (( maps > 0 )); then
  FLAGS=$((FLAGS + 1))
  echo "  Source maps found for $maps of $i scripts (item 22)"
else
  echo "  [ok]   No source maps for the $i scripts checked (item 22)"
fi

# Secrets in shipped JavaScript (item 19)
cat "$TMP"/js_*.txt > "$TMP/alljs" 2>/dev/null
found=0
for jwt in $(grep -oE 'eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}' "$TMP/alljs" | sort -u | head -20); do
  payload=$(b64url_decode "$(printf '%s' "$jwt" | cut -d. -f2)")
  role=$(printf '%s' "$payload" | grep -oE '"role" *: *"[^"]+"' | head -1 | sed -E 's/.*"([^"]+)"$/\1/')
  if [[ "$role" == "service_role" ]]; then
    flag "Supabase service_role key in shipped JS: $(mask "$jwt"). Rotate it now"; found=1
  elif [[ -n "$role" ]]; then
    info "JWT with role '$role' in shipped JS: $(mask "$jwt") (anon keys are meant to be public; RLS must be on)"
  fi
done
for pat in 'sk_live_[0-9A-Za-z]{16,}' 'rk_live_[0-9A-Za-z]{16,}' 'sk-proj-[A-Za-z0-9_-]{20,}' \
           'sk-ant-[A-Za-z0-9_-]{20,}' 'AKIA[0-9A-Z]{16}' 'ghp_[A-Za-z0-9]{36}' 'xox[baprs]-[A-Za-z0-9-]{10,}'; do
  for k in $(grep -oE "$pat" "$TMP/alljs" | sort -u | head -3); do
    flag "Secret-looking key in shipped JS: $(mask "$k")"; found=1
  done
done
(( found == 0 )) && ok "No secret-key patterns in the home page or its $i scripts"

# ---------------------------------------------------------------------------
section "Stack hints"
if [[ "$pb" == *Next* ]] || grep -q '/_next/' "$TMP/home.html" 2>/dev/null; then
  info "Next.js detected: check the lockfile's next version against CVE-2025-29927 (item 2) and audit Server Actions (item 1)"
fi
if grep -q 'supabase\.co' "$TMP/alljs" 2>/dev/null; then
  info "Supabase detected: verify RLS on every table and storage bucket (items 8, 9)"
fi
if grep -qE 'firebaseio\.com|firebaseapp\.com' "$TMP/alljs" 2>/dev/null; then
  info "Firebase detected: read the Firestore, Realtime Database and Storage rules (item 8)"
fi
info "Not checked here: subdomain takeover (item 30) and signed-in caching (item 29)"

echo
echo "Done. $FLAGS flag(s), $LOWS low (missing headers). Confirm each one by hand before reporting it."
