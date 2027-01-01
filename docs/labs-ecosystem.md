# Labs ecosystem

`Labs` is the parent brand. It has two products:

| Product | Domain | Role |
| --- | --- | --- |
| Labs Bot | `https://labs.sa` | Local-first workspace for teams of AI agents. Runs on a computer or a server |
| Shops | `https://shops.sa` | Arabic e-commerce platform for online stores, catalog, orders, and local payments |

## Brand relation

Shops is a product under the Labs family. Labs Bot and Shops are separate applications. They share the Labs identity, Arabic-first presentation, and local data ownership.

The Labs Bot landing site (`apps/labs-site/`) shows this relation in the header, the ecosystem section, and the footer. The main language is Arabic (`/`). An English page is at `/en/`.

## Shops integration

- `https://labs.sa/` links to `https://shops.sa/` in the header, the ecosystem section, the pricing and FAQ answers, and the footer.
- The ecosystem section names Shops and describes its role under Labs. It links to the Shops home page and pricing page.
- `https://shops.sa/` is a live Next.js application on the server. Nginx proxies `shops.sa`, `www.shops.sa`, and `app.shops.sa` to `127.0.0.1:3000` with `/etc/nginx/sites-enabled/shops-sa.conf`.
- The two sites use different origins. No shared cookie or single sign-on is active. Treat sign-in unification as a later step, not a current feature.

## Server layout

| Item | Location |
| --- | --- |
| Labs Bot repository | `/var/www/botlabs` |
| Labs site source | `/var/www/botlabs/apps/labs-site` |
| Labs site Nginx config | `/etc/nginx/sites-available/labs.sa` |
| TLS certificate | `/etc/letsencrypt/live/labs.sa-wildcard/` (`labs.sa` and `*.labs.sa`) |
| Shops source | `/var/www/shops.sa` |
| Shops Nginx config | `/etc/nginx/sites-enabled/shops-sa.conf` |

## Verify

```sh
curl -fsS -o /dev/null -w '%{http_code}\n' https://labs.sa/
curl -fsS -o /dev/null -w '%{http_code}\n' https://labs.sa/en/
curl -fsS -o /dev/null -w '%{http_code}\n' https://shops.sa/
curl -fsS https://labs.sa/ | grep -o 'https://shops.sa/'
```

All four commands must succeed. The last command must print the Shops URL.

## Next integration steps

1. Add a reciprocal Labs link on `shops.sa` from the Shops codebase and release it through its current deployment process.
2. Decide the shared account model. Either keep separate accounts or add one Labs identity provider for both domains.
3. Add shared analytics and launch events only after both sites agree on privacy and retention terms.
