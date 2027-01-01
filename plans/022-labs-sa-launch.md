# Labs SA launch plan (`labs.sa`, product name `Labs Bot`)

Date: 2026-01-01. This plan follows `plans/021-labs-bot-rebrand.md`. The domain replacement in section 1 is applied in this worktree. No build, deploy, or network probe was run.

## 1. Domain replacement applied

- Replaced 1 607 occurrences of `openbot.run` with `labs.sa` in 446 text files: code, tests, i18n messages, docs, workflows, nginx, Docker configuration, and plaintext environment files.
- Resulting origins include `https://labs.sa`, `https://api.labs.sa`, `wss://signal.labs.sa`, `https://signal1.labs.sa` to `signal-br.labs.sa`, `https://hooks.labs.sa`, `https://updates.labs.sa`, `https://analytics.labs.sa`, `https://nearintents.labs.sa`, `https://status.labs.sa`, `https://discord.labs.sa`, and mail addresses at `@labs.sa`.
- `apps/auth-api/wrangler.jsonc`, `apps/landing/wrangler.jsonc`, and `apps/web/wrangler.jsonc` now use `"zone_name": "labs.sa"` in their routes. The three files parse as JSONC.
- `CF_ACCESS_TEAM_DOMAIN` is `labs.cloudflareaccess.com`.
- `remote/nginx/signal.openbot.run.conf` is now `remote/nginx/signal.labs.sa.conf`. `remote/nginx/hooks.openbot.run.conf` is now `remote/nginx/hooks.labs.sa.conf`. Their contents and references use `labs.sa`.
- `rg -i 'openbot\.run'` returns no match in code, configuration, tests, i18n, and docs outside the plan files that describe this change. No file name contains `openbot.run`.

### Values that need your account data before deploy

| Item | Where | Action |
| --- | --- | --- |
| Cloudflare zone ID | `apps/auth-api/wrangler.jsonc:70` (`SIGNAL_ENTRY_ZONE_ID`) | Replace `LABS_SA_CLOUDFLARE_ZONE_ID` with the real zone ID of `labs.sa` |
| Cloudflare Access team | `apps/auth-api/wrangler.jsonc:76` | Create Access team `labs`, or set the actual `<team>.cloudflareaccess.com`; replace `CF_ACCESS_ADMIN_AUD` with the new Access application audience |
| D1 database IDs | `apps/auth-api/wrangler.jsonc:151-180` | Keep if the same Cloudflare account keeps the same D1 databases. If you use a new account, create the databases and put the new IDs here. Database names can stay `openbot-auth`, `openbot-billing`, `openbot-apps`, `openbot-hosts`, `openbot-signin` |
| R2 buckets | `apps/auth-api/wrangler.jsonc:183-198` | Create `openbot-avatars`, `openbot-skills`, `openbot-sites` (or change the names in the file) |
| Zone DNS | Cloudflare zone `labs.sa` | Add `labs.sa`, `www.labs.sa`, `api.labs.sa`, `nearintents.labs.sa`, `updates.labs.sa`, `analytics.labs.sa`, `status.labs.sa`, `discord.labs.sa`; Worker custom domains are created by Wrangler where configured |
| Signal and TURN DNS | Cloudflare zone `labs.sa` | Add DNS-only records for `signal.labs.sa`, `signal1.labs.sa`, `signal2.labs.sa`, `turn.labs.sa`, `hooks.labs.sa`, and any regional `signal-*` hosts you run. The old DNS and servers of `openbot.run` do not serve `labs.sa` |
| Signal home list | `apps/auth-api/wrangler.jsonc:63-69` | Update `REMOTE_SIGNAL_HOMES`, `REMOTE_SIGNAL_HOME_LOCATIONS`, `REMOTE_SIGNAL_HOME_COUNTRIES`, `REMOTE_AUTH_WEBHOOK_URLS` for your servers and regions. Delete homes you do not operate |
| Mail | Cloudflare/mail provider and `apps/auth-api/.env.production` | Create `hello@labs.sa`, `signin@labs.sa`, `sign@labs.sa`, `licenses@labs.sa`, `no_reply@labs.sa`; add SPF, DKIM, DMARC; update SMTP/SES credentials and the encrypted production env. The plaintext `remote/.env.production` already uses `admin@labs.sa`; set the real mailbox |
| Remote production env | `remote/.env.production` | Set real `ACME_EMAIL`, `SIGNAL_DOMAIN=signal.labs.sa`, `TURN_DOMAIN=turn.labs.sa`, `REMOTE_TICKET_JWKS_URL=https://api.labs.sa/.well-known/jwks.json`, `REMOTE_CONTROL_PLANE_URL=https://api.labs.sa`; the file already contains these `labs.sa` values. Check secret values before start |
| Ticket key pair | `apps/auth-api/.env.production` and `remote` | Generate your own `REMOTE_TICKET_PRIVATE_JWK`, `REMOTE_TICKET_PUBLIC_JWKS`, `REMOTE_AUTH_WEBHOOK_SECRET`; do not reuse upstream keys |
| GitHub App and OAuth | `apps/auth-api/wrangler.jsonc:75` and provider consoles | Create your own GitHub App/OAuth clients. Set callback URLs to `https://labs.sa/...` and `https://api.labs.sa/...`. Replace `GITHUB_APP_CLIENT_ID` |
| Apple and mobile | `apps/mobile/app.json`, `apps/auth-api/wrangler.jsonc:79` | The app still has bundle ID `run.openbot.mobile`, EAS owner `openbot`, project ID, and APNs topic `run.openbot.mobile`. For your own store app, use your own Apple/Google accounts and bundle IDs, your own Expo/EAS project, APNs key, and OTA signing certificate. Then update `app.json` (`bundleIdentifier`, `package`, `owner`, `projectId`, `updates.url`, `updates.codeSigningCertificate`) and `APNS_TOPIC` |
| Stripe and paid plans | encrypted `apps/auth-api/.env.production` and Stripe dashboard | Set your Stripe keys and webhook endpoint on `https://api.labs.sa`; check prices, tax, and customer portal |
| Hosted servers | `apps/auth-api` secrets and `wrangler.jsonc` vars | Set your VPS provider token and `HOSTED_SERVER_TEMPLATE`; or set `HOSTED_SERVERS_ENABLED` to `"false"` until ready |
| Slack, Telegram, Discord, GitHub | provider consoles and `apps/auth-api` secrets | Use `https://hooks.labs.sa/...` URLs and your app credentials. Empty values disable those integrations |
| Desktop releases | `electron-builder.yml` | Auto-update still uses GitHub `openbot-hub/openbot`. Use your own repository and signing keys for a separate release channel. Manual download links now use `https://labs.sa/download` |
| Encrypted environments | `apps/auth-api/.env.production`, `.env.dev` | These are dotenvx-encrypted values. The replacement does not decrypt them. Update production values with new mail, OAuth, Stripe, and Cloudflare settings from the main checkout that holds `.env.keys` |

### Values kept as upstream names on purpose

`openbot.site` (hosted sites and live apps), `github.com/openbot-hub/openbot` (desktop releases), `@openbot/*` package scope, `openbot://` links, `app.openbot.desktop`, `run.openbot.mobile`, `OPENBOT_*` environment variables, `openbot.db`, and internal Worker and bucket names. They do not contain `openbot.run`, so the domain change does not move them. Their rebrand is a separate decision.

## 2. Target structure

Keep the current monorepo. Do not move folders before launch. Operate it as five planes:

| Plane | Components | Responsibility |
| --- | --- | --- |
| Local client | `src/main`, `src/renderer`, `src/backend`, `packages/ui`, `packages/i18n`, `packages/brand` | Desktop app, SQLite, agent processes, local workspaces, channels |
| Control plane | `apps/auth-api` | Accounts, sessions, teams, billing, hosted server records, D1 + R2 + Durable Objects |
| Realtime plane | `remote/` | Signal WebSocket, TURN, webhook ingress, regional homes |
| Delivery plane | `apps/landing`, `apps/web`, `apps/mobile-updates`, `apps/status`, `apps/site-router` | Site, `/app` client, OTA, status, hosted sites |
| Edge clients | `apps/mobile`, `apps/browser-extension`, `apps/obsidian-plugin`, `apps/slack-app`, `apps/telegram-app`, `apps/discord-app` | Phone, browser, and chat integrations |

Add one origin module in `packages/contracts` as the source for `LABS_ORIGIN`, `LABS_API_ORIGIN`, `LABS_HOOKS_ORIGIN`, and mail domains. Replace the hardcoded origins in `packages/contracts/src/*-links.ts`, `src/main/account-service-access.ts`, and `src/main/content-security-policy.ts` with that module. Mobile needs the same values at build time.

### Deploy order

1. Add the `labs.sa` zone to Cloudflare and set the real zone ID in `SIGNAL_ENTRY_ZONE_ID`.
2. Create D1 and R2 resources, the mailboxes, the ticket keys, and the Worker secrets. Deploy `apps/auth-api`. Check `https://api.labs.sa/health/live` and `https://api.labs.sa/.well-known/jwks.json`.
3. Deploy `apps/landing`, `apps/web`, `apps/mobile-updates`, `apps/status`, and the analytics service or endpoint. Check `https://labs.sa`, `https://labs.sa/app`, and `https://updates.labs.sa/manifest`.
4. Start `remote/` Signal and TURN on hosts with new `labs.sa` DNS and certificates. Check `https://signal.labs.sa/health/ready` and one regional home.
5. Update OAuth, MCP, Stripe, and chat provider callbacks.
6. Build desktop and mobile clients against `labs.sa`. Test sign-in, invitation join, remote host, phone pairing, web client, OTA, push, and webhooks.
7. Keep `openbot.run` live until old invitations, emails, and OAuth flows expire or redirect. Do not move DNS for `openbot.run` during the first `labs.sa` release.

## 3. Competing service position

Present `Labs Bot` at `labs.sa` as an Arabic-first, privacy-first agent workspace for Saudi and Gulf teams. The local-first model is the differentiator: chats and files stay on the user computer or on a server that the team controls, while accounts, mobile, and updates are managed.

| Plan | User | Promise |
| --- | --- | --- |
| Starter | Individual | Free desktop app, local agents, bring your own model keys, Arabic UI |
| Pro | Professional | Hosted server option, mobile app, routines, credits, priority support |
| Team | Small team | Shared channels, roles, member management, usage controls, audit and export |
| Business | Company | SSO/OIDC/SAML and SCIM, KSA hosting region, SLA, invoice and purchase order, dedicated onboarding |

### Launch offers

1. A migration path from OpenBot. The local schema is the same, so the first version can guide the user to back up and open an existing `openbot.db` and workspace. Later versions can import the profile, settings, and saved accounts.
2. A managed KSA region. Run Signal and TURN in Riyadh or Bahrain and offer hosted agent servers there. Keep the claim precise: the local database stays with the customer by design. List which control-plane records leave the region in the privacy page.
3. Local payment. Add Mada, Apple Pay, and a Saudi payment gateway (for example PayTabs or HyperPay) to the existing Stripe billing flow. Show prices with 15 percent VAT and send Arabic invoices.
4. Arabic-first onboarding. The `ar` locale exists with 66 message files. Complete a right-to-left QA pass for desktop, phone, web, and email. Publish Arabic guides, a support number, and a trial that does not need a card.
5. A curated agent pack for Gulf teams: customer support in Arabic and English, sales follow-up, government document review, operations reports, and finance reconciliation. Each pack has prompts, routines, connectors, and sample data.

## 4. Feature roadmap

### P0: differentiators for the launch

| Feature | Why it wins | Work |
| --- | --- | --- |
| Migration from OpenBot | Removes the main switching cost | Backup and import flow for `openbot.db`, workspace, and settings |
| Mada, Apple Pay, and local invoices | Teams can pay with local methods | New checkout adapter in `apps/auth-api` billing, VAT fields, Arabic invoice template |
| KSA realtime region | Lower latency and a clear residency story | Start a Signal/TURN home in the region and add it to `REMOTE_SIGNAL_HOMES` and locations |
| Agent spend controls | Companies need a limit before they allow autonomous agents | Per-agent and per-team monthly budget, warning threshold, stop at limit, usage dashboard |
| Arabic quality and support | Competitors often treat Arabic as a translation afterthought | RTL and Arabic copy QA, Arabic documentation, support process, local templates |
| One-click hosted server | The code already has hosted servers; make it a clear product | Simple plan page, region picker, status and restart actions, clear price |

### P1: team and trust features

1. An organization policy screen: tool allow and deny lists, network domains, file paths, approval rules, and model allow lists.
2. A compliance pack: audit-log export, data-retention choices, DPA, subprocessor list, deletion and export actions, and a public trust page at `labs.sa/trust`.
3. Usage and quality dashboards: tokens, cost, successful runs, failed runs, and response time for each agent and team. Add a prompt and routine regression suite so customers can see a change before rollout.
4. A curated marketplace: paid agent packs and connector bundles with reviews, version pinning, and a creator revenue share.
5. A team knowledge base: shared folders and approved sources for agents, with citations and access checks.
6. White-label option: a custom domain, logo, and login page for business customers. It reuses the existing account service and web client.
7. Hosted sites on `sites.labs.sa`: replace the remaining `openbot.site` links with your own domain and offer branded share links.

### P2: platform features

1. A visual routine and workflow builder with schedule, email, webhook, and chat triggers. Typed workflow definitions already exist in the repository.
2. A model gateway with regional Arabic models, fallback routing, caching, and a monthly cost report.
3. An evaluation service for agents: golden tasks, score history, and a release gate for prompt changes.
4. A connector SDK and public API keys with scopes for company systems.
5. Enterprise deployment images for a private cloud or on-premise installation, with license keys and update channels on `labs.sa`.

## 5. Checks before release

- `rg -i 'openbot\.run'` must return no match except historical release notes you decide to keep.
- `curl -fsS https://api.labs.sa/health/live` and `https://api.labs.sa/.well-known/jwks.json` return 200.
- `curl -fsS https://signal.labs.sa/health/ready` returns 200 from the real entry host.
- Sign in with a new code from `no_reply@labs.sa`. Join by invitation. Open `https://labs.sa/app`. Pair a phone. Send one OTA. Receive one routine webhook. Confirm one credit checkout.
- Open an existing OpenBot data folder with `Labs Bot` and confirm that agents, chats, and files are present.
- Keep the old desktop build and a backup of `openbot.db` until the first `labs.sa` release is stable.
