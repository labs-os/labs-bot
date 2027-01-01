# Labs platform plan

Date: 2026-01-02. Server: `root@2.24.157.31`. Project: `/var/www/botlabs`.

## Completed in this round

- A persistent tmux session `labs-bot` is open on the server in `/var/www/botlabs`. Attach with `tmux attach -t labs-bot`.
- `unslop-anything` was installed on the server and run against `apps/labs-site`. The hidden-at-rest reveal defect and em dashes were fixed; the remaining minor findings are mostly gradient text, glow shadows, and focusable status dots.
- The complete `https://openbot.run` site was mirrored to `/var/www/botlabs/labs-site-full`:
  - 479 HTML pages from `sitemap.xml`, including all locale home pages, `/download/*`, news, guides, compare, providers, marketplace, plugins, changelog, teams, pricing, credits, brand, and privacy.
  - 587 assets downloaded with 0 failures.
  - HTML text and JavaScript brand strings changed from `OpenBot` to `Labs`; domain strings changed from `openbot.run` to `labs.sa`.
  - All pages inject `/labs-theme.css`, which replaces the OpenBot logo with the Labs mark and changes the palette from black/purple to deep navy with blue and mint accents.
- Nginx root for `labs.sa` is `/var/www/botlabs/labs-site-full`. Sample pages verified HTTP 200 after redirects: `/`, `/ar/`, `/ar/pricing/`, `/teams/`, `/news/`, `/guides/openbot-101/`, `/compare/`, `/providers/`, `/plugins/linear/`, `/marketplace/`, `/changelog/`, `/brand/`, `/privacy-policy/`, `/download/macos/`.
- The Obsidian, Studio templates, and Umbrel store repositories from `openbot-hub` are cloned under `/var/www/botlabs/labs-repos` and locally committed with Labs branding:
  - `openbot-obsidian`: commit `8d3ea69`
  - `studio-templates`: commit `476941a`
  - `openbot-umbrel-store`: commit `4f7538e`

## GitHub Labs organization

The GitHub CLI token on the server (`labs-os`) is invalid, so the repositories cannot be created or pushed yet.

Required steps after a valid token is supplied:

1. Create or select the Labs GitHub organization or account.
2. Create repositories for `labs-bot`, `labs-obsidian`, `labs-studio-templates`, `labs-umbrel-store`, and `labs-site`.
3. Push the main project and the three prepared repositories. Update package names, manifest names, plugin IDs, store slugs, and GitHub URLs to Labs values.
4. Keep `openbot-hub/openbot` as the upstream remote and sync fixes from upstream.
5. Enable branch protection and CI on the new repositories.

## Apps for all devices named Labs

| Device | Target | Brand changes |
| --- | --- | --- |
| macOS | Electron DMG, universal/arm64 and x64 | `productName: Labs`, app display name Labs, new icon, Labs signing and notarization |
| Windows | NSIS installer x64 | `productName: Labs`, Labs icon, new AppUserModelID or migrated `appId`, Labs code signing |
| Linux | AppImage x64 and arm64 | `productName: Labs`, Labs icon and desktop entry |
| iPhone | Expo iOS app, App Store | display name Labs, new icon, own bundle ID, EAS project, APNs key and OTA certificate |
| Android | Google Play and APK | display name Labs, new package ID, own signing key and Play listing |
| Browser | Chrome extension | Labs name, icons, listing, updated manifest and privacy URL |
| Obsidian | Community plugin | Labs manifest name, author, description, and repository |
| Chat servers | Slack, Telegram, Discord apps | Labs display name and avatars, new app credentials |
| Servers | Umbrel store and Docker image | Labs store name, app entry, image tags and docs |

## Development roadmap

### Phase 1: Stable brand and infrastructure

- Finish the domain cutover: deploy `auth-api`, web client, `updates.labs.sa`, and Signal/TURN.
- Add a Cloudflare token with Workers, D1, R2, and DNS permissions.
- Replace all placeholder production secrets with Labs accounts.
- Create the Labs GitHub organization and push the prepared repositories.
- Publish desktop and mobile builds with the Labs display name and new icons.

### Phase 2: Arabic and local market differentiation

- Arabic-first onboarding, documentation, support, and email templates.
- Mada, Apple Pay, and local payment gateway integration with 15% VAT invoices.
- KSA or Bahrain Signal/TURN home for low latency; document the data-residency boundary.
- One-click managed hosted server plans with region and price.
- Migration path from OpenBot data folders.
- Per-agent and per-team spend limits and usage dashboards.

### Phase 3: Team and trust platform

- Organization policies: tool allowlists, network and file rules, approval steps.
- Compliance pack: audit export, retention controls, DPA, subprocessor list, trust page.
- Shared knowledge bases with citations and access checks.
- Curated Labs marketplace for Arabic agent packs with creator revenue share.
- White-label custom domains for business customers.
- Reciprocal Shops integration and a future shared Labs identity/sign-in.

### Phase 4: Ecosystem

- Visual workflow builder.
- Regional model gateway and Arabic model presets.
- Agent evaluation and regression service.
- Connector SDK and scoped public API.
- Enterprise private-cloud and on-premise images.

## Arabic pages and full coverage update

- Internal-link crawl found 29 missing internal pages; 26 were added. The mirror now has 505 HTML pages, and 502 pages include `/labs-ar.js`; the other 3 are native Arabic pages (`/ar/`, `/ar/pricing/`, `/ar/teams/`).
- Every English page gets the Arabic translation layer `/labs-ar.js`: it sets the `googtrans=/en/ar` cookie, calls the Google Translate widget, and translates the whole page to Arabic at load. Native Arabic pages keep their Arabic text.
- The four remaining internal links are binary download routes (`/download/macos/latest`, `/download/windows/latest`, `/download/linux/latest`, `/download/android/latest`). Nginx returns 302 to the live upstream download route for each.
- Tested HTTP 200: `/`, `/ar/`, `/guides/openbot-101/`, `/plugins/linear/`, `/labs-ar.js`; download redirects reach the current macOS DMG and Android APK assets.
- `tmux` session `labs-bot` is active in `/var/www/botlabs`.

## GitHub and desktop update

- GitHub token works for account `labs-os`. Repositories created: `labs-os/labs-bot`, `labs-os/labs-obsidian`, `labs-os/labs-studio-templates`, `labs-os/labs-umbrel-store`, `labs-os/labs-site`.
- Pushed support repositories: `labs-obsidian`, `labs-studio-templates`, `labs-umbrel-store`, `labs-site`. The main `labs-bot` push runs in tmux session `labs-bot`.
- A new Labs desktop instance is installed at `/opt/Labs/app` and launched as user `openbot` under its own Xvfb display with `--user-data-dir=/var/lib/openbot/.config/Labs`. The existing `/opt/OpenBot` process is untouched.
- The new app uses a patched `app.asar` with `OpenBot` replaced by `Labs`, `openbot.run` replaced by `labs.sa`, a Labs PNG icon, binary `labsbot`, and updated `AppRun`.
- Launch verified: main process and renderer processes are alive (`labsbot`), and logs show provider initialization. Sign-in and cloud features need the `labs.sa` account service, which is still pending Cloudflare deployment.
