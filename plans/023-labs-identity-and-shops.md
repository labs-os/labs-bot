# Labs identity and Shops integration

Date: 2026-01-01. Scope: server `/var/www/botlabs`.

## Done

- The repository is uploaded to `/var/www/botlabs` on `root@2.24.157.31`.
- Bun 1.4.2 and Node 24.24.0 are installed on the server.
- `bun install --frozen-lockfile` installed 1,671 packages.
- Landing build succeeded with Vite. Prerender failed on the server Node 26, so it ran with Node 24.24.0. Static landing pages were generated under `apps/landing/dist/client`.
- TLS certificate `labs.sa-wildcard` was issued with certbot and Cloudflare DNS. It covers `labs.sa` and `*.labs.sa`.
- Nginx serves `labs.sa` and redirects `www.labs.sa` to `labs.sa`.
- A new Labs landing site is added at `apps/labs-site/`:
  - Arabic primary page at `/`
  - English page at `/en/`
  - Shared CSS and JavaScript
  - New Labs mark at `assets/labs-mark.svg`
  - Same content areas as the current landing: hero, how it works, providers, features, pricing, teams, FAQ, and download
- Shops is documented as a product under the Labs family in the header, ecosystem section, pricing, FAQ, footer, and `docs/labs-ecosystem.md`.
- Links to `https://shops.sa/` and `https://shops.sa/pricing` exist on the Labs site.

## Shops check

- `https://shops.sa/` returned HTTP 200.
- `https://shops.sa/pricing` returned HTTP 200.
- `shops.sa` runs as a Next.js server on `127.0.0.1:3000` behind nginx.
- No shared session or sign-in exists yet. Current integration is brand, navigation, and cross-links.

## Verification done

- `https://labs.sa/` returned HTTP 200 with `lang="ar"` and `dir="rtl"`. It contains 7 links to `shops.sa`.
- `https://labs.sa/en/` returned HTTP 200 with 7 links to `shops.sa`.
- `styles.css`, `main.js`, and `assets/labs-mark.svg` returned HTTP 200.
- `https://www.labs.sa/` redirects to `https://labs.sa/`.

## Open items

- Add a reciprocal link from `shops.sa` to `labs.sa` in the Shops codebase.
- Deploy the account Worker, web client, updates Worker, and Signal services.
- Replace placeholder Cloudflare zone ID and platform credentials.
