# Labs Bot rebrand audit

Date: 2026-01-01. Worktree: `/Users/m/Desktop/LabsOS/labs-bot` (OpenBot 0.98.1, mobile 1.4.20).

Method: static audit with `rg` and file reads. No code is changed. Counts exclude `CHANGELOG.md`, `ANALYTICS.md`, `PRIVACY.md`, `bun.lock`, and snapshots unless stated.

## 1. What the product is

OpenBot is a local-first multi-agent workspace in Electron. Codex, Claude Code, Gemini, Grok, and other providers run on the user computer with the user account. Each agent has its own session, thread, workspace, and SQLite database. SQLite (`openbot.db`) is the source of truth. A user can also join a team host or a remote host.

Cloudflare is a control plane only. It stores accounts, avatars, host configuration, memberships, invitations, logical sessions, and signed mobile OTA bundles. Chats, files, and commands stay on the host computer. The repository also contains a phone app (Expo), a browser client, a browser extension, an Obsidian plugin, Slack/Telegram/Discord apps, marketing site, status site, and a self-hosted Signal + TURN service for remote hosts and teams.

## 2. What is tied to labs.sa

`labs.sa` appears 1 194 times in 421 files (all references, excluding the four large documents above). The runtime trees (`src`, `packages`, `apps`, `remote`) contain 909 references outside tests and Markdown.

| Origin | Role | Evidence in this worktree | Effect if it is removed |
| --- | --- | --- | --- |
| `labs.sa`, `www.labs.sa` | Public site, invitations `/join`, web client `/app`, agent pages, marketplace, artifacts, OAuth files and callback, built-in MCP URLs | `apps/auth-api/wrangler.jsonc:22-26`; `apps/web/wrangler.jsonc:10`; `packages/contracts/src/invite-links.ts:3`; `docs/architecture/integrations.md` | Invitation links, web client, public pages, OAuth callbacks stop |
| `api.labs.sa` | Account service: email sign-in, teams, hosted servers, credits, billing | desktop default at `src/main/account-service-access.ts:36`; mobile constant at `packages/contracts/src/invite-links.ts:5`; `apps/auth-api/wrangler.jsonc:30` | Sign-in, teams, hosted servers, billing stop |
| `signal.labs.sa`, `signal1`, `signal2`, `signal-us`, `signal-au`, `signal-sg`, `signal-sfo`, `signal-jp`, `signal-br` | Signal WebSocket for remote hosts and teams. Signal gives the TURN addresses | `apps/auth-api/wrangler.jsonc:61-69`; `docs/TROUBLESHOOTING.md:482-485` | Remote and team connections stop |
| `hooks.labs.sa` | Webhook ingress for routines, Slack events, and Telegram updates | `docs/webhooks.md:65`; `docs/architecture/channels-and-messaging.md:1177` | Routine webhooks and chat integrations stop |
| `updates.labs.sa` | Signed Expo OTA manifests and bundles | `apps/mobile/app.json:436`; `apps/mobile-updates/wrangler.jsonc:10` | Phone OTA updates stop |
| `analytics.labs.sa` | OpenPanel telemetry for desktop, mobile, web, and account API | `src/main/analytics.ts:96`; `src/renderer/src/analytics.ts:62`; `packages/telemetry/src/transport.ts:29`; `src/main/content-security-policy.ts:24` | Telemetry stops; no core feature |
| `nearintents.labs.sa` | NEAR wallet signing page for credits | `packages/contracts/src/team-protocol/near-wallet-v1.ts:150` | Crypto credit top-up stops |
| `status.labs.sa`, `discord.labs.sa` | Support and status links | `apps/auth-api/src/lib/landing-links.ts:36,48`; mobile support screen | Cosmetic link targets |
| `*.labs.sa`, `openbot.site` | Hosted sites, live apps and games | `apps/site-router/wrangler.jsonc:11-16`; `packages/contracts/src/game-studio.ts:135` | Hosted sites and live apps stop |
| `github.com/openbot-hub/openbot` | Desktop releases and auto-update feed. Not `labs.sa`, but upstream-controlled | `electron-builder.yml:21-24`; `src/main/download-url.ts:1-2` | Desktop auto-updates and downloads stop |
| `openbot://` | Deep links for invitations and MCP sign-in | `electron-builder.yml:3-6`; `src/main/index.ts:1673` | Installed shortcuts and old links stop |
| `openbot.site` | Hosted-site zone | `apps/site-router/wrangler.jsonc` | Hosted-site links stop |

Other names that `rg` finds are infrastructure or operations names: `turn`, `turn2`, `viewer`, `routines`, `hosted`, `staging`, `story-host`, `signal-b`. Their full use is not traced in this audit. Treat them as upstream operations names.

`apps/auth-api/wrangler.jsonc` also holds account-service state: D1 databases `openbot-auth`, `openbot-billing`, `openbot-apps`, `openbot-hosts`, `openbot-signin`; R2 buckets `openbot-avatars`, `openbot-skills`, `openbot-sites`; mail senders `*@labs.sa`; `APNS_TOPIC=run.openbot.mobile`; `GITHUB_APP_CLIENT_ID`; `CF_ACCESS_TEAM_DOMAIN=labs.cloudflareaccess.com`; signal homes and auth webhook URLs. Production secrets are in encrypted `apps/auth-api/.env.production` and need the root `.env.keys` from the main checkout.

## 3. What a rename touches

| Layer | Examples | Risk if changed | Stage 1 rule |
| --- | --- | --- | --- |
| User-visible text | `OpenBot` occurs 61 169 times in 4 518 files (includes docs, tests, and copy). English i18n has 2 349 hits in 20 locales. Hardcoded UI strings exist in desktop, mobile, sites, emails | Low if only string values change | Change to `Labs Bot` |
| Logo and wordmark | `packages/brand/src/AppLogo.tsx`, `wordmark-shape.ts`, `build/icon-*`, `apps/auth-api/public/email/logo-*`, mobile icons | Low if file names and paths stay | Change |
| Desktop identity | `electron-builder.yml`: `appId: app.openbot.desktop`, `productName: OpenBot`, protocol `openbot`, GitHub publish owner/repo | Installer identity, Windows upgrade, keychain, auto-update | Keep except display labels, until upgrade is tested |
| Runtime data | `src/main/index.ts:379` calls `app.setName("OpenBot")`; `userData` holds `openbot.db`, attachments, `openbot-*-v1.bin`, logs | A new app name uses a new `userData` folder and looks like data loss | Keep `app.setName`, or migrate data explicitly |
| Mobile identity | `apps/mobile/app.json`: name `OpenBot`, slug `openbot`, scheme `openbot`, bundle ID `run.openbot.mobile`, app groups `group.run.openbot.mobile`, associated domain `applinks:labs.sa`, EAS owner `openbot`, updates URL, code-signing certificate | Store record, push topic, deep links, OTA | Keep technical IDs |
| Wire and persisted names | Capability names, cookies/localStorage keys `openbot.*`, environment variables `OPENBOT_*`, key ID `openbot-remote-1`, URL schemes `openbot-avatar://` and `openbot-remote-avatar://`, table names | Sessions, saved state, remote compatibility | Keep |
| Packages | `@openbot/*`, workspace folder names | Internal only | Keep |
| License | `LICENSE` is PolyForm Noncommercial 1.0.0; `NOTICE` and author attribution exist | Legal terms | Keep |

## 4. Two conversion options

| Option | Scope | Features | Risk |
| --- | --- | --- | --- |
| A. Brand only (recommended first) | Change visible copy and logos to `Labs Bot`. Keep `labs.sa`, `openbot://`, `app.openbot.desktop`, `run.openbot.mobile`, `OPENBOT_*`, package scope, data path, and update feeds | All current features stay. Accounts, updates, hosted servers, billing, and mobile services still come from OpenBot | Low. No data migration and no service cutover |
| B. Full independence | Use own domain `[LABS_DOMAIN]`, own Cloudflare account, Signal + TURN, mail, analytics, OTA, store accounts, release repo, and billing/provider accounts | Possible, but each upstream service must be copied or replaced | High. Needs dual-run and cutover tests |

Option A is not a full white-label. Users still create OpenBot accounts at `labs.sa`, and the operator depends on upstream services and their terms. Option B is a separate project.

## 5. Steps

### Stage 0: protect the baseline

1. Create a copy or a git repository. This worktree has no `.git` directory.
2. Back up `openbot.db`, attachments, `openbot-central-auth-v1.bin`, `openbot-saved-accounts-v1.bin`, and `openbot-*-v1.bin` from the current `userData` folder.
3. Keep the current OpenBot 0.98.1 desktop build and mobile 1.4.20 build for rollback.
4. Record the current behaviour of sign-in, invitation join, remote host, web client, and phone update.

### Stage 1: visible brand only (safe release)

1. In the 20 locale folders under `packages/i18n/src/messages`, replace the brand word `OpenBot` with `Labs Bot` in message values only. Keep message keys. Example: `packages/i18n/src/messages/en/onboarding.ts` has `OpenBot` in several values.
2. Replace hardcoded user-facing `OpenBot` strings in desktop, mobile, auth-api site, emails, extension, and plugins. Do not replace identifiers from the table in section 3.
3. Replace logos in `packages/brand`, `build`, `apps/auth-api/public`, and mobile assets. Keep file names so imports and paths stay the same.
4. Keep `appId`, protocol `openbot`, `app.setName("OpenBot")`, `openbot.db`, package names, `OPENBOT_*` variables, domains, mobile bundle ID, APNs topic, and update URLs.
5. Keep `productName: OpenBot` for the first test build, or change only the in-app and window labels. A `productName` change changes the installed app name and needs an upgrade test on macOS, Windows, and Linux.
6. Run focused tests and smoke flows: open existing data, sign in, join by invitation, connect to a remote host, open the web client, send a phone update, run desktop auto-update, and open an `openbot://` link.

### Stage 2: own domain (only when full independence is wanted)

1. Deploy `apps/auth-api` with `[LABS_DOMAIN]` routes and new D1/R2 resources. Deploy Signal and TURN with own DNS and certificates. Follow `docs/self-hosting.md`. Keep `apps/auth-api/wrangler.jsonc` environment sections under review.
2. Make base URLs configurable. Desktop already reads `OPENBOT_AUTH_API_URL`, `OPENBOT_MOBILE_AUTH_API_URL`, and `OPENBOT_REMOTE_SIGNAL_URL`. Mobile email sign-in uses the fixed constant in `packages/contracts/src/invite-links.ts`, so it needs a build-time change. Add the new origin to `src/main/content-security-policy.ts`.
3. Update OAuth/MCP callback URLs, built-in MCP URLs, marketplace/plugin/agent-template links, and widget links in `packages/contracts`.
4. Keep `labs.sa` live. Old invitations, emails, OAuth callbacks, and installed apps use it. Run both services during migration. Self-hosted accounts are separate, so users sign in again.
5. Build new mobile releases with the new OTA URL and signing certificate. Keep bundle ID `run.openbot.mobile` for store continuity; its APNs topic must match. Change EAS owner only with access to the new account.
6. If desktop releases move to a new GitHub repository, change `electron-builder.yml` publish owner/repo and keep the same signing and notarization keys. Keep Team API capability names and field meanings; the support window is 60 days.
7. Hosted servers and paid features need upstream accounts and secrets: Stripe, VPS provider (boat), GitHub App, Slack, Telegram, Discord, APNs, SMTP/SES, and the Cloudflare zone. Without them, keep them off as `docs/self-hosting.md` describes: the `labs.sa/app` browser client, hosted servers, GitHub App, Slack, Telegram, and Live Activity relay.
8. Rollback: point desktop back with the environment variables, sign out first as the self-hosting guide says.

## 6. Recommendation

Use Option A now. It gives the `Labs Bot` name with no loss of features and no infrastructure cutover. Do not change `appId`, `openbot://`, `app.setName("OpenBot")`, mobile bundle IDs, or `labs.sa` in the first release. Treat Option B as a later stage with dual-running services.

## 7. Unconfirmed items

- Which upstream accounts the operator controls: Cloudflare zone, GitHub org, Apple, Google, Stripe, mail, VPS provider, APNs.
- Full role of `turn`, `turn2`, `viewer`, `routines`, `hosted`, `staging`, and `story-host` hostnames. This audit found them in docs and scripts only.
- No build, runtime test, or network probe was run in this audit.
