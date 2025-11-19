#!/usr/bin/env python3
"""
site_cloner_full.py
Clone an entire website (within the same domain) with a readable folder structure.
Usage:
    python site_cloner_full.py https://yourwebsite.com ./mirror
"""

import os, re, time, argparse, hashlib
from urllib.parse import urlparse, urljoin, urldefrag, unquote
import requests
from bs4 import BeautifulSoup
from collections import deque

HEADERS = {"User-Agent": "SiteCloner/2.0"}
ASSET_TAGS = {"img": "src", "script": "src", "link": "href", "source": "src"}
CSS_URL_RE = re.compile(r'url\(([^)]+)\)')
MAX_PAGES = 200  # prevent infinite loops

# ---------- Helpers ----------

def ensure_dir(path): os.makedirs(path, exist_ok=True)
def ensure_dir_for_file(path): os.makedirs(os.path.dirname(path), exist_ok=True)

def safe_filename(url):
    parsed = urlparse(url)
    path = unquote(parsed.path.strip("/")) or "index"
    path = path.replace("/", "-")
    if parsed.query:
        qhash = hashlib.sha1(parsed.query.encode()).hexdigest()[:8]
        path += f"-{qhash}"
    return re.sub(r"[^0-9A-Za-z._-]", "_", path)

def is_internal_link(url, domain):
    p = urlparse(url)
    return not p.netloc or p.netloc == domain

def extract_urls_from_css(css_text, base_url):
    urls = set()
    for m in CSS_URL_RE.finditer(css_text):
        u = m.group(1).strip('\'" ')
        if not u.startswith("data:"):
            urls.add(urljoin(base_url, u))
    return urls

# ---------- Downloader ----------

def download_file(session, url, outdir, subfolder):
    parsed = urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower()
    if not ext:
        ext = ".bin"
    folder = "images" if ext in [".png",".jpg",".jpeg",".gif",".svg",".webp",".ico"] else \
             "css" if ext == ".css" else \
             "js" if ext == ".js" else "other"
    outpath = os.path.join(outdir, "assets", folder, os.path.basename(parsed.path) or f"file{hashlib.md5(url.encode()).hexdigest()[:6]}{ext}")
    ensure_dir_for_file(outpath)
    if os.path.exists(outpath): return outpath
    try:
        r = session.get(url, headers=HEADERS, timeout=30, stream=True)
        r.raise_for_status()
        with open(outpath, "wb") as f:
            for chunk in r.iter_content(8192): f.write(chunk)
        print("  ✓ Asset:", url)
    except Exception as e:
        print("  ✗ Failed asset:", url, e)
    return outpath

# ---------- Core ----------

def clone_site(start_url, outdir):
    session = requests.Session()
    parsed = urlparse(start_url)
    domain = parsed.netloc
    base_dir = os.path.join(outdir, domain)
    ensure_dir(base_dir)
    ensure_dir(os.path.join(base_dir, "assets"))

    seen, queue = set(), deque([start_url])
    pages_dir = os.path.join(base_dir, "pages")
    ensure_dir(pages_dir)

    while queue and len(seen) < MAX_PAGES:
        url = queue.popleft()
        if url in seen: continue
        seen.add(url)

        try:
            r = session.get(url, headers=HEADERS, timeout=30)
            r.raise_for_status()
        except Exception as e:
            print("Failed:", url, e)
            continue

        print(f"\n🔗 Scraping page ({len(seen)}) {url}")
        soup = BeautifulSoup(r.text, "html.parser")

        # Find and download assets
        for tag, attr in ASSET_TAGS.items():
            for t in soup.find_all(tag):
                if not t.has_attr(attr): continue
                src = t[attr].strip()
                if not src or src.startswith("data:"): continue
                full = urljoin(url, src)
                local_path = download_file(session, full, base_dir, "assets")
                if local_path:
                    rel = os.path.relpath(local_path, pages_dir)
                    t[attr] = os.path.join("..", rel)

        # Handle internal links for crawling
        for a in soup.find_all("a", href=True):
            link = urljoin(url, a["href"])
            link, _ = urldefrag(link)
            if is_internal_link(link, domain) and link not in seen and len(seen) + len(queue) < MAX_PAGES:
                queue.append(link)

        # Save page HTML
        fname = safe_filename(url) + ".html"
        page_path = os.path.join(pages_dir, fname)
        ensure_dir_for_file(page_path)
        with open(page_path, "w", encoding="utf-8") as f:
            f.write(str(soup))
        print("  → Saved:", page_path)

    print(f"\n✅ Done! Saved {len(seen)} pages in: {os.path.abspath(base_dir)}")

# ---------- CLI ----------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clone a full website with assets.")
    parser.add_argument("url", help="Website URL (starting page)")
    parser.add_argument("outdir", help="Output directory")
    args = parser.parse_args()

    clone_site(args.url, args.outdir)
    