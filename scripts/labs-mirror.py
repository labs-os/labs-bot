#!/usr/bin/env python3
import concurrent.futures
import html
import os
import re
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

ORIGIN = "https://openbot.run"
OUT = Path("/var/www/botlabs/labs-site-full")
ROOT = Path("/var/www/botlabs")
THEME_SOURCE = ROOT / "apps/labs-site/labs-theme.css"
MARK_SOURCE = ROOT / "apps/labs-site/assets/labs-mark.svg"
ASSET_EXTENSIONS = (
    ".css", ".js", ".mjs", ".json", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico",
    ".woff", ".woff2", ".ttf", ".otf", ".eot", ".mp4", ".webm", ".mp3", ".ogg", ".wav",
    ".pdf", ".webmanifest", ".xml", ".txt", ".avif", ".wasm",
)
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
LOCK = threading.Lock()
STATS = {"pages": 0, "assets": 0, "failed": 0}


def fetch(url: str, retries: int = 3) -> bytes:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en,ar;q=0.9"})
            with urllib.request.urlopen(req, timeout=45) as response:
                return response.read()
        except Exception as error:
            last = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"fetch failed {url}: {last}")


def url_path(url: str) -> str:
    return urllib.parse.urlparse(url).path


def page_file(path: str) -> Path:
    clean = path.strip("/")
    if clean == "":
        return OUT / "index.html"
    if "." in clean.rsplit("/", 1)[-1]:
        return OUT / clean
    return OUT / clean / "index.html"


def is_asset_path(path: str) -> bool:
    if not path or path.startswith("//"):
        return False
    if path.startswith("/assets/"):
        return True
    if path.startswith("/plugins/icon/"):
        return True
    if path.startswith("/email/") or path.startswith("/social/"):
        return True
    lower = path.lower()
    return any(lower.endswith(ext) for ext in ASSET_EXTENSIONS)


def normalize_asset(value: str) -> str | None:
    value = html.unescape(value.strip())
    if not value or value.startswith(("data:", "blob:", "mailto:", "tel:", "javascript:", "#")):
        return None
    if value.startswith("https://openbot.run/"):
        value = value[len("https://openbot.run"):]
    elif value.startswith("//openbot.run/"):
        value = value[len("//openbot.run"):]
    elif value.startswith("http://openbot.run/"):
        value = value[len("http://openbot.run"):]
    elif value.startswith(("http://", "https://", "//")):
        return None
    if not value.startswith("/"):
        return None
    path = url_path(value)
    return path if is_asset_path(path) else None


def transform_html(text: str) -> str:
    text = text.replace("OpenBot", "Labs").replace("openbot.run", "labs.sa")
    if 'name="viewport"' not in text:
        text = text.replace("<head>", '<head><meta name="viewport" content="width=device-width, initial-scale=1">', 1)
    link = '<link rel="stylesheet" href="/labs-theme.css">'
    if link not in text and "</head>" in text:
        text = text.replace("</head>", link + "</head>", 1)
    return text


def transform_js(text: str) -> str:
    return text.replace("OpenBot", "Labs").replace("openbot.run", "labs.sa")


def asset_urls_in(text: str, base_path: str) -> set[str]:
    found: set[str] = set()
    for match in re.finditer(r'(?:src|href|poster|data-src)="([^"]+)"', text):
        path = normalize_asset(match.group(1))
        if path:
            found.add(path)
    for match in re.finditer(r'srcset="([^"]+)"', text):
        for part in match.group(1).split(","):
            candidate = part.strip().split(" ")[0]
            path = normalize_asset(candidate)
            if path:
                found.add(path)
    for match in re.finditer(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', text):
        value = match.group(1).strip()
        if value.startswith(("data:", "http://", "https://", "//")):
            continue
        resolved = urllib.parse.urljoin(base_path, value)
        path = normalize_asset(resolved)
        if path:
            found.add(path)
    for match in re.finditer(r'["\'](/assets/[A-Za-z0-9_./-]+)["\']', text):
        path = normalize_asset(match.group(1))
        if path:
            found.add(path)
    return found


def save_asset(path: str, collected: set[str]) -> None:
    target = OUT / path.lstrip("/")
    if target.exists() and path not in collected:
        return
    try:
        body = fetch(ORIGIN + path)
    except Exception as error:
        with LOCK:
            STATS["failed"] += 1
        print(f"ASSET FAIL {path}: {error}", flush=True)
        return
    lower = path.lower()
    if lower.endswith((".css", ".js", ".mjs")):
        text = body.decode("utf-8", errors="replace")
        if lower.endswith((".js", ".mjs")):
            text = transform_js(text)
        else:
            nested = asset_urls_in(text, path)
            with LOCK:
                for child in nested:
                    if child not in collected:
                        collected.add(child)
                        pending_assets.append(child)
        body = text.encode("utf-8")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    with LOCK:
        STATS["assets"] += 1


pending_assets: list[str] = []
collected = set()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sitemap = fetch(ORIGIN + "/sitemap.xml").decode("utf-8", errors="replace")
    urls = sorted(set(re.findall(r"<loc>(.*?)</loc>", sitemap)))
    print(f"sitemap urls: {len(urls)}", flush=True)

    def handle_page(url: str) -> None:
        path = url_path(url)
        target = page_file(path)
        try:
            body = fetch(url).decode("utf-8", errors="replace")
        except Exception as error:
            with LOCK:
                STATS["failed"] += 1
            print(f"PAGE FAIL {url}: {error}", flush=True)
            return
        assets = asset_urls_in(body, path)
        with LOCK:
            for asset in assets:
                if asset not in collected:
                    collected.add(asset)
                    pending_assets.append(asset)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(transform_html(body), encoding="utf-8")
        with LOCK:
            STATS["pages"] += 1
            if STATS["pages"] % 25 == 0:
                print(f"pages {STATS['pages']}/{len(urls)} assets queued {len(pending_assets)}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(handle_page, urls))

        while pending_assets:
            batch = pending_assets[:]
            pending_assets.clear()
            list(pool.map(lambda item: save_asset(item, collected), batch))
            print(f"assets done {STATS['assets']} pending {len(pending_assets)} failed {STATS['failed']}", flush=True)
            if STATS["assets"] + STATS["failed"] > 12000:
                break

    THEME_SOURCE.parent.joinpath("assets").mkdir(parents=True, exist_ok=True)
    (OUT / "labs-theme.css").write_bytes(THEME_SOURCE.read_bytes())
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    (OUT / "assets" / "labs-mark.svg").write_bytes(MARK_SOURCE.read_bytes())
    print(f"DONE {STATS}", flush=True)


if __name__ == "__main__":
    main()
