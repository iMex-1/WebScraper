#!/usr/bin/env python3
"""
site_cloner_mainpages.py
Clone only the main pages (homepage + header/footer links) of a website.
Usage:
    python site_cloner_mainpages.py https://yourwebsite.com ./mirror
"""

import os, re, argparse, hashlib
from urllib.parse import urlparse, urljoin, urldefrag, unquote
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "SiteCloner/3.0"}
ASSET_TAGS = {"img": "src", "script": "src", "link": "href", "source": "src"}
CSS_URL_RE = re.compile(r'url\(([^)]+)\)')

# ---------- Helpers ----------

def ensure_dir(path): os.makedirs(path, exist_ok=True)
def ensure_dir_for_file(path): os.makedirs(os.path.dirname(path), exist_ok=True)

def safe_filename(url):
    parsed = urlparse(url)
    path = unquote(parsed.path.strip("/")) or "index"
    if parsed.query:
        qhash = hashlib.sha1(parsed.query.encode()).hexdigest()[:8]
        path += f"-{qhash}"
    return re.sub(r"[^0-9A-Za-z._-]", "_", path)

def extract_urls_from_css(css_text, base_url):
    urls = set()
    for m in CSS_URL_RE.finditer(css_text):
        u = m.group(1).strip('\'" ')
        if not u.startswith("data:"):
            urls.add(urljoin(base_url, u))
    return urls

def download_file(session, url, base_dir):
    parsed = urlparse(url)
    ext = os.path.splitext(parsed.path)[1].lower() or ".bin"

    if ext in [".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico"]:
        subfolder = "images"
    elif ext == ".css":
        subfolder = "css"
    elif ext == ".js":
        subfolder = "js"
    else:
        subfolder = "other"

    fname = os.path.basename(parsed.path) or f"file_{hashlib.md5(url.encode()).hexdigest()[:6]}{ext}"
    outpath = os.path.join(base_dir, "assets", subfolder, fname)
    ensure_dir_for_file(outpath)

    if os.path.exists(outpath): return outpath

    try:
        r = session.get(url, headers=HEADERS, timeout=30, stream=True)
        r.raise_for_status()
        with open(outpath, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        print(f"  ✓ {url}")
        return outpath
    except Exception as e:
        print(f"  ✗ Failed asset: {url} - {e}")
        return None

# ---------- Core ----------

def get_main_links(session, homepage):
    """Extract links from nav, header, and footer sections."""
    print(f"\n🔍 Fetching main links from {homepage}")
    r = session.get(homepage, headers=HEADERS, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    base = urlparse(homepage).netloc

    main_links = set()
    for section in soup.find_all(["nav", "header", "footer"]):
        for a in section.find_all("a", href=True):
            link = urljoin(homepage, a["href"])
            link, _ = urldefrag(link)
            p = urlparse(link)
            if (not p.netloc or p.netloc == base) and link.startswith(homepage):
                main_links.add(link)

    # Always include homepage
    main_links.add(homepage)
    print(f"Found {len(main_links)} main pages to clone.")
    return sorted(main_links)

def clone_page(session, url, base_dir, pages_dir):
    print(f"\n📄 Cloning: {url}")
    try:
        r = session.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return

    soup = BeautifulSoup(r.text, "html.parser")

    # Download assets and rewrite paths
    for tag, attr in ASSET_TAGS.items():
        for t in soup.find_all(tag):
            if not t.has_attr(attr): continue
            src = t[attr].strip()
            if not src or src.startswith("data:"): continue
            full = urljoin(url, src)
            local = download_file(session, full, base_dir)
            if local:
                rel = os.path.relpath(local, pages_dir)
                t[attr] = os.path.join("..", rel)

    # Save page
    fname = safe_filename(url) + ".html"
    outpath = os.path.join(pages_dir, fname)
    ensure_dir_for_file(outpath)
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(str(soup))
    print(f"  → Saved {outpath}")

def clone_main_pages(homepage, outdir):
    session = requests.Session()
    parsed = urlparse(homepage)
    domain = parsed.netloc
    base_dir = os.path.join(outdir, domain)
    pages_dir = os.path.join(base_dir, "pages")
    ensure_dir(os.path.join(base_dir, "assets"))
    ensure_dir(pages_dir)

    links = get_main_links(session, homepage)
    for link in links:
        clone_page(session, link, base_dir, pages_dir)

    print(f"\n✅ Done! Saved {len(links)} main pages in {os.path.abspath(base_dir)}")

# ---------- CLI ----------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clone only main pages of a website (header/footer links).")
    parser.add_argument("url", help="Website homepage URL")
    parser.add_argument("outdir", help="Output directory")  
    args = parser.parse_args()

    clone_main_pages(args.url, args.outdir)
