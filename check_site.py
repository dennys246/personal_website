"""Crawl the sitemap with Flask's test client and fail on anything broken.

Run from the repo root inside a venv that has requirements.txt installed:

    ./venv/bin/python check_site.py

Checks: every sitemap URL renders 200, every internal href resolves (and its
#fragment exists on the target page), every JSON-LD block parses, the Maxim
redirect variants land where they should, and every page template is fully wired
in (see "Adding an essay" in AGENTS.md).
"""
import json
import re
import sys
from pathlib import Path

from flask import template_rendered

from app import MAXIM_ESSAY_SLUGS, app

c = app.test_client()
sitemap = c.get("/sitemap.xml").get_data(as_text=True)
locs = re.findall(r"<loc>http://localhost(/[^<]*)</loc>", sitemap)

pages = {}
problems = []
rendered = {}  # template name -> the sitemap path that serves it


def record_template(_sender, template, **_extra):
    rendered[template.name] = p


template_rendered.connect(record_template, app)
for p in locs:
    r = c.get(p)
    if r.status_code != 200:
        problems.append((p, "sitemap page", r.status_code))
        continue
    pages[p] = r.get_data(as_text=True)
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', pages[p], re.S):
        try:
            json.loads(blob)
        except ValueError as e:
            problems.append((p, "json-ld", str(e)))
template_rendered.disconnect(record_template, app)

# Page wiring: a missed step here used to go unnoticed.
ROOT = Path(__file__).resolve().parent
NOT_PAGES = {"base.html", "404.html"}
for f in sorted((ROOT / "templates").glob("*.html")):
    if not f.name.startswith("_") and f.name not in NOT_PAGES and f.name not in rendered:
        problems.append((f.name, "wiring", "no sitemap page renders this template"))

LEGAL_SLUGS = {"privacy-policy", "terms-and-conditions"}  # no dateline or related block
maxim_pages = app.jinja_env.get_template("_maxim_related.html").module.maxim_pages
for name, p in sorted(rendered.items()):
    if not p.startswith("/maxim/"):
        continue
    slug = p[len("/maxim/"):]
    if slug not in MAXIM_ESSAY_SLUGS:
        problems.append((p, "wiring", "slug missing from MAXIM_ESSAY_SLUGS"))
    if f'href="{p}"' not in pages.get("/maxim", ""):
        problems.append((p, "wiring", "not linked from the /maxim hub"))
    if slug in LEGAL_SLUGS:
        continue
    if slug not in maxim_pages:
        problems.append((p, "wiring", "no maxim_pages row in _maxim_related.html"))
    source = (ROOT / "templates" / name).read_text(encoding="utf-8")
    for partial in ("_maxim_status.html", "_maxim_related.html"):
        if f'{{% include "{partial}" %}}' not in source:
            problems.append((p, "wiring", f"does not include {partial}"))
    related = re.search(r"{% set maxim_related = \[(.*?)\] %}", source, re.S)
    for other in re.findall(r'"([^"]+)"', related.group(1)) if related else ():
        if other not in maxim_pages:
            problems.append((p, "wiring", f"unknown maxim_related slug {other!r}"))
for slug in MAXIM_ESSAY_SLUGS:
    if "/maxim/" + slug not in pages:
        problems.append((slug, "wiring", "in MAXIM_ESSAY_SLUGS but not in the sitemap"))

# AGENTS.md is the only instruction file; these make some tools skip it.
if not (ROOT / "AGENTS.md").is_file():
    problems.append(("AGENTS.md", "agents", "missing"))
for name in ("CLAUDE.md", ".claude/CLAUDE.md", "CLAUDE.local.md", "AGENTS.override.md"):
    if (ROOT / name).exists():
        problems.append((name, "agents", "hides AGENTS.md; move its content there"))

ids = {p: set(re.findall(r'id="([^"]+)"', h)) for p, h in pages.items()}
for p, h in pages.items():
    for href in set(re.findall(r'href="([^"]+)"', h)):
        if href.startswith(("http", "mailto:", "tel:")):
            continue
        path, _, frag = href.partition("#")
        if path.startswith("/static/"):
            continue
        target = path or p
        if target not in pages:
            if c.get(target).status_code != 200:
                problems.append((p, href, "broken link"))
        elif frag and frag not in ids[target]:
            problems.append((p, href, "missing id"))

REDIRECTS = {
    "/maxim/maxim-overview": "/maxim",
    "/maxim/maxim-overview.html": "/maxim",
    "/maxim/memory-systems/": "/maxim/memory-systems",
    "/maxim/semantic-memory": "/maxim/memory-systems#semantic",
    "/maxim/usage-guide": "https://pymaxim.bio/installation/",
    "/maxim/reachability/": "/maxim/reachability",
    "/maxim/maxim-reachability": "/maxim/reachability",
    "/story": "/about",
    "/projects/": "/projects",
    "/maxim/": "/maxim",
}
for src, dst in REDIRECTS.items():
    r = c.get(src)
    if r.status_code != 301 or r.headers.get("Location") != dst:
        problems.append((src, "redirect", f"{r.status_code} {r.headers.get('Location')}"))
if c.get("/maxim/does-not-exist").status_code != 404:
    problems.append(("/maxim/does-not-exist", "redirect", "expected 404"))
if c.get("/no-such-page").status_code != 404:
    problems.append(("/no-such-page", "404 page", "expected 404"))
for icon in ("/favicon.ico", "/apple-touch-icon.png"):
    if c.get(icon).status_code != 200:
        problems.append((icon, "root icon", "expected 200"))

print(f"{len(pages)} pages, {len(REDIRECTS)} redirects checked")
if problems:
    for item in problems:
        print("  PROBLEM:", *item)
    sys.exit(1)
print("OK")
