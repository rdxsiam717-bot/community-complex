#!/usr/bin/env python3
"""Apply site.config.json baseUrl to every public URL in this static site.

Switching to a custom domain later is three steps:
1. Edit baseUrl in site.config.json.
2. Run: python3 tools/build.py
3. Redeploy the repository root.
Canonical tags, Open Graph URLs, structured data, share links, sitemap.xml
and robots.txt all update together. Internal links stay relative.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "site.config.json")
ROUTES = ["", "facilities/", "governance/", "accounts/", "about/", "contact/"]

def main():
    with open(CONFIG_PATH, encoding="utf-8") as fh:
        config = json.load(fh)
    base = config["baseUrl"].strip()
    if not base.endswith("/"):
        base += "/"
    old = config.get("appliedBaseUrl", base)
    changed = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if ".git" in dirpath:
            continue
        for name in filenames:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            new = text.replace(old, base) if old != base else text
            if new != text:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new)
                changed.append(os.path.relpath(path, ROOT))
    urls = "".join(f"  <url><loc>{base}{route}</loc></url>\n" for route in ROUTES)
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n"
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(sitemap)
    robots = f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n"
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write(robots)
    config["baseUrl"] = base
    config["appliedBaseUrl"] = base
    with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
        json.dump(config, fh, indent=2)
        fh.write("\n")
    print(f"Base URL applied: {base}")
    print(f"HTML files updated: {len(changed)}")
    for item in changed:
        print(" -", item)
    print("sitemap.xml and robots.txt regenerated.")

if __name__ == "__main__":
    sys.exit(main())
