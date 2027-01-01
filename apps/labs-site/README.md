# Labs site

Static, bilingual landing site for `labs.sa`.

- `index.html`: Arabic page at `/` (`lang="ar"`, RTL).
- `en/index.html`: English page at `/en/`.
- `styles.css`: shared Labs visual identity.
- `main.js`: mobile navigation, sticky header, reveal animation.
- `assets/labs-mark.svg`: Labs brand mark.

The site names Labs Bot and Shops (`shops.sa`) as products under the Labs family. The Shops links point to `https://shops.sa/` and `https://shops.sa/pricing`.

## Server

Source is at `/var/www/botlabs/apps/labs-site`. Nginx site `/etc/nginx/sites-available/labs.sa` serves this directory. The certificate is `/etc/letsencrypt/live/labs.sa-wildcard/`.

## Deploy

Copy this directory and the related files to the same path on the server, then set file modes to 644 and reload nginx.
