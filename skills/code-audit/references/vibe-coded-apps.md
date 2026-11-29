# Vibe-Coded App Checklist

Thirty holes that keep showing up in apps built mostly by AI assistants, on hosted stacks
(Next.js, Supabase, Firebase, Vercel, Netlify, Stripe, Twilio, an LLM API). Load this in
Phase 2 when the stack matches or the owner says the app was built mostly with AI.

Several items overlap `security.md`. Those entries add only the checks specific to these
stacks; the general method stays in `security.md`.

Each entry has three parts:
- **What**: the hole, in one or two lines
- **Check**: where to look in the repo, or what to send to the live site
- **Fix**: what to change

Items marked **(live)** can only be confirmed against the deployed site. Run
`scripts/probe_live.sh <url>` for those, and only against a site the owner has authorized.

---

## A. Login and accounts

### 1. Missing auth on API routes and Server Actions (IDOR)
**What**: The UI hides a button, but the endpoint behind it never checks who is calling or
whether they own the record. In Next.js, every Server Action the app uses is reachable by a
direct POST request, so checking auth on the page that renders the form protects nothing.
**Check**: List every `app/api/**/route.*`, `pages/api/**`, and every `'use server'`
function (Next.js drops unused actions at build, but treat each one as public). For each one, find the session check and the ownership check
(`where: { id, userId: session.user.id }`). "Logged in" alone is not ownership.
**Fix**: Check the session inside each handler and action, not only in middleware or the page. Scope every query by
the caller's ID. Add a test that calls each route as user B with user A's record ID.

### 2. Next.js middleware bypass (CVE-2025-29927)
**What**: On unpatched Next.js, a request carrying the internal `x-middleware-subrequest`
header skips middleware entirely, so auth that lives only in `middleware.ts` is skipped too.
**Check**: Read the installed `next` version from the lockfile, not `package.json`. Fixed
in 12.3.5, 13.5.9, 14.2.25 and 15.2.3. 11.x got no fix. Note whether `middleware.ts` is the
only place auth is enforced (newer Next.js versions call this file `proxy.ts`).
**Fix**: Upgrade. If the app can't upgrade right away, strip the `x-middleware-subrequest`
header at the proxy or CDN. Either way, enforce auth in the route or page as well (item 1).

### 3. Credential stuffing
**What**: Bots replay leaked email/password pairs against the login form.
**Check**: Look for rate limiting on the login, signup and reset routes. Hosted auth
(Supabase, Clerk, Auth0) has its own limits, so check those settings were not loosened.
**Fix**: Rate-limit by IP and by account. Add a CAPTCHA after N failures. Offer MFA, and
require it for admins.

### 4. Weak JWT secret
**What**: Tokens signed with `secret`, `changeme`, or a value copied from a tutorial can be
forged offline.
**Check**: Grep for `jwt.sign(`, `JWT_SECRET`, `NEXTAUTH_SECRET`, `AUTH_SECRET`. Check
`.env.example` and the code's fallbacks (`process.env.JWT_SECRET || 'dev-secret'`).
Confirm verification pins the algorithm.
**Fix**: Use a random value of at least 32 bytes from the environment. Fail at boot if it's
unset, with no fallback. Rotate the secret if a weak one ever shipped.

### 5. Account pre-hijacking
**What**: An attacker signs up with the victim's email before the victim does, and keeps
access after the victim later signs in with Google or another provider and the accounts are
linked or merged.
**Check**: Find the account-linking logic (NextAuth `allowDangerousEmailAccountLinking`,
Supabase identity linking, custom "find user by email" in an OAuth callback). Can an
unverified email/password account be merged with an OAuth login?
**Fix**: Never link to an account whose email is unverified. When a verified login claims an
unverified account, drop its other sessions and its password.

### 6. Password reset poisoning
**What**: The reset email builds its link from the request's `Host` or `X-Forwarded-Host`
header. An attacker requests a reset for the victim with a forged host, and the victim's
token goes to the attacker's domain when they click.
**Check**: Grep the reset and email-verification code for `req.headers.host`,
`x-forwarded-host`, `request.url`, `new URL(req.url).origin`.
**Fix**: Build links from a fixed config value (`APP_URL`). Make reset tokens single-use and
expire them within an hour.

### 7. User enumeration
**What**: Login, signup or reset gives a different answer (or takes a different time) for
"no such user" than for "wrong password".
**Check**: Read the error paths in login, signup and reset. Note whether one path skips the
password hash and returns faster.
**Fix**: Same message and same status for both cases. "If that email exists, we sent a link"
for reset.

---

## B. Data and storage

### 8. Open database
**What**: The browser talks to the database directly and nothing restricts what it can read.
Supabase tables without Row Level Security, Firebase rules set to `allow read, write: if
true`, or a database port open to the internet.
**Check**: Supabase: every table in `public` needs RLS enabled and a policy. Look in
`supabase/migrations` for `enable row level security` per table. A policy of
`using (true)` is the same as no policy. Firebase: read `firestore.rules`,
`database.rules.json` and `storage.rules`. Self-hosted: check that the DB port is
firewalled.
**Fix**: Enable RLS on every table, with policies scoped to `auth.uid()`. Lock the rules
files. Bind the database to localhost or a private network.

### 9. Supabase storage left public
**What**: A bucket marked public serves every file to anyone with the URL, and file paths are
often guessable (`invoices/123.pdf`). Private buckets rely on RLS policies on
`storage.objects`, which can be written too loosely.
**Check**: Find bucket creation in migrations or seed SQL (`storage.buckets`, `public =
true`). Read the policies on `storage.objects`. Owner-scoped policies usually match the first
folder of the path to `auth.uid()`.
**Fix**: Keep anything private in a private bucket and serve it through short-lived signed
URLs. Scope upload and read policies to the owner's folder.

### 10. Leaky API responses
**What**: An endpoint returns the whole database row, so the browser receives password
hashes, other users' emails, internal flags or Stripe IDs. The UI shows three fields and the
network tab shows thirty.
**Check**: Look for `findMany()`/`findUnique()` without `select`, `select('*')`, and handlers
that `return NextResponse.json(user)` with a raw row.
**Fix**: Select only the fields the client needs, or map rows to a response type.

### 11. Mass assignment
**What**: The update handler saves the whole request body, so a user can send
`role: "admin"`, `plan: "pro"` or `userId: <someone else>`.
**Check**: Grep for `update({ data: body })`, `.update(req.body)`, `{...body}` passed to the
ORM, and Supabase `.update(payload)` where `payload` comes from the client.
**Fix**: Validate the body with a schema (zod or similar) that lists the allowed fields.
Never accept ownership or role fields from the client.

### 12. Race conditions
**What**: Two requests arrive at once and both pass a check before either writes. The coupon
gets redeemed twice, the balance goes negative, the free trial starts twice.
**Check**: Find read-then-write sequences on money, credits, inventory, coupons and invites:
`if (user.credits > 0) { ... update credits - 1 }`.
**Fix**: Do the check and the write in one atomic statement
(`UPDATE ... SET credits = credits - 1 WHERE id = $1 AND credits > 0`), use a unique
constraint, or lock the row in a transaction.

### 13. Path traversal
**What**: A filename from the request builds a path on disk, and `../` walks out of the
intended folder.
**Check**: Grep for `path.join(`, `fs.readFile(`, `send_file(`, `open(` taking request input.
Same method as `security.md` section 9.
**Fix**: Resolve the path and confirm it is still inside the base folder. Better: look files
up by ID, never by a client-supplied name.

---

## C. Money and paid APIs

### 14. Price from the browser
**What**: The client sends the amount or the price, and the server charges what it was told.
**Check**: Find checkout and payment-intent creation. Is `amount`, `price`, `unit_amount` or
`total` read from the request body?
**Fix**: Send only a product or price ID from the client. Look up the price on the server, or
use Stripe Price IDs.

### 15. Payment webhook not verified
**What**: The webhook route trusts the JSON it receives, so anyone can POST a fake
`checkout.session.completed` and unlock a paid plan.
**Check**: Find the Stripe (or other payment provider) webhook route. Is the signature
verified (`stripe.webhooks.constructEvent` with the raw body and the endpoint secret) before
anything is acted on? In Next.js, the raw body has to be read before it is parsed.
**Fix**: Verify the signature on every event. Re-fetch the object from the provider's API
before granting access. Handle events idempotently.

### 16. SMS pumping
**What**: Bots trigger OTP or verification texts to premium-rate numbers, and the owner pays
for every message.
**Check**: Find every route that sends SMS (Twilio, Vonage, Supabase phone auth). Look for
rate limits per IP, per number and per country, and whether all countries are enabled.
**Fix**: Allow only the countries you serve. Rate-limit sends. Add a CAPTCHA before sending.
Turn on the provider's fraud protection if it has one.

### 17. AI bill run-up
**What**: A route forwards prompts to OpenAI, Anthropic or another paid model with no login
or quota, so anyone can run up the bill (sometimes called denial of wallet).
**Check**: Grep for model SDK calls and `api.openai.com`/`api.anthropic.com` in route
handlers. Is there auth, a per-user quota, a cap on `max_tokens`, and a spending limit set
with the provider?
**Fix**: Require login. Set per-user quotas and hard caps on output tokens. Set a monthly
spend limit in the provider dashboard.

### 18. Prompt injection
**What**: Text the model reads (a user message, an uploaded file, a web page, an email)
contains instructions, and the model follows them. The damage depends on what the model can
reach: tools, other users' data, actions taken on the user's behalf.
**Check**: List what feeds the model and what its tools can do. Look for system prompts that
are the only thing stopping data access, model output fed back into SQL, shell or `fetch`,
and model output rendered as HTML.
**Fix**: Give the model only the permissions the current user already has, enforced in code,
not in the prompt. Ask the user before any action with side effects. Escape model output
before rendering it.

---

## D. Secrets and leftovers

### 19. Secret keys in the browser
**What**: A secret ends up in the client bundle: Supabase `service_role` key, an OpenAI or
Stripe secret key, or any variable with the `NEXT_PUBLIC_` (Next.js) or `VITE_` (Vite)
prefix, which is inlined into the shipped JavaScript.
**Check**: Grep for `NEXT_PUBLIC_.*(SECRET|KEY|TOKEN|SERVICE)`, `VITE_.*SECRET`,
`service_role`, and secret-key prefixes (`sk_live_`, `sk-`) in any file with `'use client'`
or under `src/`/`app/` that runs in the browser. **(live)** `probe_live.sh` decodes every JWT
in the shipped JavaScript and flags any whose payload says `service_role`.
**Fix**: Keep secret keys server-side only. The Supabase anon key is meant to be public and is
safe only when RLS is on (item 8). Rotate any key that shipped.

### 20. Exposed `.git` folder **(live)**
**What**: The site serves `/.git/`, so anyone can download the whole repo, history and
secrets included.
**Check**: `probe_live.sh` requests `/.git/HEAD` and `/.git/config`.
**Fix**: Deploy build output, not the checkout. Block dotfiles at the web server. Rotate any
secret that was ever committed.

### 21. `.env` and backup files left public **(live)**
**What**: `.env`, `backup.zip`, `db.sql` or `site.tar.gz` sitting in the web root.
**Check**: `probe_live.sh` requests a short list of common names. In the repo, check `public/`
and `static/` for anything that isn't an asset.
**Fix**: Delete them from the web root (move, don't destroy, if they are the only copy).
Block those patterns at the web server. Rotate any credential inside them.

### 22. Source maps in production **(live)**
**What**: `.js.map` files ship with the site, handing anyone the original source: comments,
internal routes, and sometimes keys.
**Check**: `next.config.*` `productionBrowserSourceMaps`, Vite `build.sourcemap`, webpack
`devtool`. `probe_live.sh` tries `<script>.map` for the scripts on the home page.
**Fix**: Turn them off for production builds, or upload them to your error tracker and don't
serve them.

### 23. Admin and debug tools left open **(live)**
**What**: Adminer, phpMyAdmin, Prisma Studio, Swagger UI, GraphQL playgrounds or
`/api/debug` routes reachable from the internet.
**Check**: Grep for debug routes and dev-only tools in the deploy path. `probe_live.sh`
requests a few well-known paths.
**Fix**: Remove them from production, or put them behind an IP allowlist and a login.

---

## E. Browser and network

### 24. Polyfill.io and other third-party scripts
**What**: A `<script>` loaded from a domain you don't control can change under you. In 2024
the polyfill.io domain changed hands and began serving malicious code to the 100,000+ sites
that loaded it.
**Check**: Grep for `<script src="http` and `next/script` with external URLs. List each
domain. Flag `polyfill.io` (and its relaunch `polyfill.com`) on sight. Check for
`integrity=` on static CDN files.
**Fix**: Self-host what you can. Pin versions and add Subresource Integrity hashes. Keep a
Content-Security-Policy `script-src` allowlist.

### 25. Made-up package names (slopsquatting)
**What**: The AI suggested a package that doesn't exist, or misspelled one that does.
Attackers register those names with malware inside.
**Check**: For each dependency in the manifest, confirm it exists on the registry, has a real
repository and download history, and isn't a near-miss of a popular name. Treat new,
low-download packages added in AI-written commits with suspicion.
**Fix**: Remove anything you can't vouch for. Install from the lockfile in CI (`npm ci`).

### 26. SSRF
**What**: The server fetches a URL the user supplied (link previews, "import from URL",
webhooks, image proxies) and can be pointed at internal services or the cloud metadata
endpoint.
**Check**: Find every server-side `fetch`/`axios`/`got` whose URL comes from input. Method
and blocklist in `security.md` section 7.
**Fix**: Allowlist hosts where possible. Block private ranges and metadata IPs after DNS
resolution. Don't follow redirects blindly.

### 27. Open redirect
**What**: `/login?next=https://evil.example` sends users to any site after login, which makes
phishing links look like yours.
**Check**: Grep for `redirect(`, `router.push(`, `NextResponse.redirect(`, `res.redirect(`
with `next`, `returnTo`, `callbackUrl` or `redirect` taken from the query.
**Fix**: Accept only relative paths that start with a single `/`, or an allowlist.

### 28. Clickjacking **(live)**
**What**: Another site loads yours in an invisible frame and tricks users into clicking real
buttons.
**Check**: `probe_live.sh` reports `X-Frame-Options` and CSP `frame-ancestors`.
**Fix**: Send `Content-Security-Policy: frame-ancestors 'self'` (or `X-Frame-Options: DENY`).

### 29. Private pages cached by the CDN **(live, partly)**
**What**: A CDN or page cache stores a logged-in page or an API response and serves it to the
next visitor, along with their data. Also happens when Next.js renders a page statically that
should be dynamic.
**Check**: In the repo, look at cache settings for routes that read cookies or sessions
(`export const dynamic`, `revalidate`, `Cache-Control` headers, CDN rules that cache
everything). **(live)** Sign in, load a private page, and check its `Cache-Control` and
`cf-cache-status`/`x-vercel-cache`/`age` headers. `probe_live.sh` reports the headers for the
home page only.
**Fix**: Send `Cache-Control: private, no-store` on anything personalized. Exclude logged-in
routes and API routes from CDN cache rules. Bypass the cache when a session cookie is present.

### 30. Subdomain takeover **(live)**
**What**: A DNS record still points at a service you stopped using (a deleted Vercel,
Netlify, Heroku, GitHub Pages or S3 site). Someone else claims that name on the service and
serves their content on your subdomain.
**Check**: List the domain's CNAME records (DNS provider export, or `dig CNAME <host>` for
each known subdomain). For each target, confirm the project or bucket still exists and
belongs to the owner. A "no such app / bucket" page on the subdomain is the tell.
**Fix**: Delete DNS records for anything you no longer run, at the same time you delete the
service.

---

## Reporting

Report these like any other finding, with `file:line` or the exact URL and response. Live
findings need the request and the response status as evidence. Severity follows the guide in
`SKILL.md`: an open database, a forgeable payment webhook or a public `service_role` key is
Critical; a missing header on its own is Low.
