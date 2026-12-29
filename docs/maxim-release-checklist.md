# Maxim release checklist

Several pages state the current pymaxim version, its results or its download counts. Update them on every release.
The essays themselves are dated and stay as written.

## 1. Gather the facts

| Fact | Source |
|---|---|
| Version, number of releases | PyPI JSON: `https://pypi.org/pypi/pymaxim/json` |
| Release name, date, what changed | `gh release list -R dennys246/Maxim`, then `docs/announcements/release_<x_y_z>.md` in the Maxim repo. If the GitHub release has no name, use the CHANGELOG header. |
| Status of each result | <https://pymaxim.bio/research/evidence/> **and** the Maxim repo's `main`, which can be ahead of it |
| All-time downloads | pepy.tech: `https://pepy.tech/api/v2/projects/pymaxim`, field `total_downloads` |
| Downloads a month | pypistats.org: `https://pypistats.org/api/packages/pymaxim/recent`, field `last_month` |
| Unit test count | `gh run list -R dennys246/Maxim --commit <tag sha> --workflow test.yml`. Add up the `= N passed` line of each `unit-tests` shard. |

Don't swap the two download sources. pypistats keeps only 180 days, so it has no all-time total. pepy includes
mirrors, so its 30-day figure runs much higher. Name the source in the commit message.

If the release notes correct an earlier claim, use the corrected version everywhere.

## 2. Update the pages

- [ ] `templates/maxim-overview.html`
  - [ ] `softwareVersion` in the JSON-LD
  - [ ] "current release" and "The most recent" results in the introduction
  - [ ] "Evidence at a Glance": the statuses, and the engineering line below the table
  - [ ] "Release History": a new row at the top of `releases`, and older rows restated at today's status
  - [ ] "What Has Been Tested"
  - [ ] The FAQ answer to "How is Maxim different from other AI agents?", which appears twice: in the JSON-LD and on the page
- [ ] `templates/maxim-hivemind.html`: the "As of" box, and "current as of" under Phasing
- [ ] `templates/maxim-substrate-primary.html`: the "As of" box
- [ ] `templates/projects.html`: the Maxim card's Status/Result line
- [ ] `templates/main.html`: the Maxim card (version and downloads a month)

## 3. If a result was corrected, downgraded or withdrawn

- [ ] Search every template for the old claim, including essays, the blurbs in `_maxim_related.html` and the tiles in `ramblings.html`.
- [ ] Put a visible, dated correction on the essay that made the claim. Leave its text as published.

## 4. Finish

- [ ] Search the templates for the previous version number. Only historical mentions should remain.
- [ ] Set `lastmod` in `sitemap_xml()` for every page you changed.
- [ ] Run `check_site.py`. Run `build_css.sh` first if you used new Tailwind classes.
- [ ] Ask the owner whether this release gets its own essay or only the Release History row.
- [ ] Tell the owner if the resume or CV PDF now quotes an outdated number.
