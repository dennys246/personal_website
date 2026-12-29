# AGENTS.md

Instructions for any coding agent working on dennyschaedig.com: a small Flask app that serves
hand-written Jinja templates, deployed on Render (`render.yaml`). This is the only instruction file.
Don't add a `CLAUDE.md` or `CLAUDE.local.md`: Claude Code stops reading this file if one exists.

**This repository is public.** Never commit secrets, contact details that aren't already on the site,
or anything from the owner's private notes (last section).

## Commands

```bash
python3 -m venv venv && ./venv/bin/pip install -r requirements.txt   # once
./venv/bin/python app.py          # serve on http://localhost:8000
./venv/bin/python check_site.py   # run before calling any change done
./build_css.sh                    # after adding or changing Tailwind classes; commit static/site.css
```

`static/site.css` is prebuilt. A class that wasn't in the last build has no styling until you rebuild.

## Layout

- `app.py`: every route, the redirect tables and the sitemap. All three are hand-maintained.
- `templates/base.html`: layout, navigation, canonical/Open Graph/Twitter tags and the site-wide JSON-LD graph.
- `templates/_maxim_*.html`: shared blocks for the Maxim essays.
- `check_site.py`: crawls the site and checks links, JSON-LD, redirects and page wiring.

## Content rules

- **Ask the owner before changing a job title, credential, claim or number about their work.** The wording
  is deliberate, even where two pages differ.
- Claim no more than the source supports. Null, partial and withdrawn results stay visible.
- The resume and CV PDFs in `static/` are exported by the owner. If a page change makes one stale, say so.

## SEO: part of every page change

Check these whenever you add, edit or review a page, and report gaps even if nobody asked:

- A unique `title` (aim for 60 characters or fewer) and `meta_description` (aim for 160 or fewer), plus `meta_keywords`.
- Page-specific JSON-LD where a schema.org type fits. If you override `structured_data`, call `super()` first.
- An entry in `sitemap_xml()` in `app.py`. Set `lastmod` to the date of the edit, on every content edit.
- One `<h1>`, a logical heading order, and descriptive `alt` text.
- Links in from related pages, and from the navigation when it matters.

## Maxim pages

`/maxim` holds **design essays: the why**. <https://pymaxim.bio> is canonical for **reference docs, install, CLI
and the evidence ledger**. Don't add reference material here; link to it.

- Essays are dated write-ups. When editing an old one, cut or condense; don't add technical claims. Keep every
  `id` that something links to, and keep the biology callouts. Correct a wrong claim with a visible, dated
  note, not a silent rewrite.
- **Never delete an entry from `RETIRED_MAXIM_PAGES` or `MOVED_MAXIM_PAGES`.** Those URLs are in published PyPI
  READMEs that can't be edited. The `/maxim` URL must also stay.

### Adding an essay

1. `app.py`: a route, the slug in `MAXIM_ESSAY_SLUGS`, and a `sitemap_xml()` entry.
2. `templates/maxim-overview.html`: a button in the right group of the essay index.
3. `templates/_maxim_related.html`: a row in `maxim_pages`, the single source for essay titles and blurbs.
4. The essay itself:
   - Near the top, set `maxim_written`, `maxim_docs` (pymaxim.bio links) and `maxim_related` (3 to 5 slugs), plus
     `maxim_updated` or `maxim_note` if needed. Then include `_maxim_status.html`.
   - At the end, include `_maxim_related.html`, which brings in the footer.
   - Override `title`, `meta_description`, `meta_keywords`, `og_type` and `structured_data`. The breadcrumb is
     Home → Projects → Maxim → the page.
5. `templates/ramblings.html`: ask the owner whether it gets a tile.

`check_site.py` fails if any of steps 1 to 3, or the includes in step 4, are missing.

### When pymaxim releases a version

Follow [docs/maxim-release-checklist.md](docs/maxim-release-checklist.md). Several pages state the current version and results.

## Private notes

The owner's agents share notes in `~/.agents/memory/personal-website/`; start with its `MEMORY.md`. Say in your
first reply whether you could read it. If it is missing or your sandbox blocks it, carry on and don't search for
it elsewhere.

- Notes are background and may be stale: check them against the code.
- Record a lasting fact there, not in your tool's own private memory. If every contributor needs it, propose
  adding it to this file instead.
- Never copy a note into this repository without the owner's approval, and never write credentials there.
