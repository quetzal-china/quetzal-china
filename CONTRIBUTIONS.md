# Maintaining the contribution cards

The profile displays a curated selection of public upstream contributions. All cards use the same light palette, including when GitHub itself uses a dark theme. Counts describe the selected projects only.

## Files

| File | Purpose |
| --- | --- |
| `data/contributions.json` | Project order, manually reviewed summaries, technical categories, and representative PR numbers |
| `data/contributions-cache.json` | Verified public merged PR records and the UTC snapshot timestamp |
| `scripts/update_contributions.py` | Fetching, validation, SVG generation, and README replacement |
| `assets/contrib-*.svg` | One fixed light card per featured project |
| `assets/contributions-summary.svg` | Totals across the selected projects |
| `README.md` | The generated section between the contribution markers |

The script uses only the Python standard library. Python 3.10 or newer is required.

## Refresh from GitHub

Run from the repository checkout:

```bash
python3 scripts/update_contributions.py
```

Set `GITHUB_TOKEN` in the process environment for authenticated requests. In GitHub Actions, pass the built-in token through the step's `env` mapping; do not store it in either JSON file or in the README. Public data can also be fetched without a token, subject to GitHub's unauthenticated limits.

For each configured repository, the script checks that it is public, then requests every available page for this search:

```text
repo:OWNER/REPO author:USERNAME is:pr is:merged is:public
```

If the search response omits merge metadata, the script reads the individual PR. A counted PR must have its number, title, canonical URL, `state: "closed"`, a valid `merged_at` timestamp, and `draft: false`. Missing fields, inconsistent pagination, duplicate records, incomplete search results, and searches exceeding 1,000 results fail the entire refresh. Counts never fall back to commits, opened PRs, stars, or estimates.

All selected repositories must finish successfully before output is written. Fetch, validation, or render failures preserve the previous cache, cards, and README. Changed files are staged before replacement, and a filesystem write failure triggers a rollback of replaced content. A process or machine termination during replacement cannot be made transactional across several independent files; normal Git checkout recovery remains available in that exceptional case.

When the normalized PR records have not changed, a successful live refresh keeps the existing cache and its timestamp byte-for-byte. This prevents daily commits caused solely by the clock. The displayed snapshot time identifies the saved data snapshot, not the most recent successful check; Actions logs record when checks ran.

## Render an existing verified snapshot

```bash
python3 scripts/update_contributions.py --from-cache
```

This makes no network requests and does not rewrite the cache or change `fetched_at`. Use it for design changes or to render a snapshot whose PR metadata has already been checked. The script validates the cache structure and merge fields; offline rendering cannot independently authenticate manually edited metadata.

## Edit the selection

Add or edit a project in `data/contributions.json`:

```json
{
  "username": "quetzal-china",
  "projects": [
    {
      "repo": "Unidata/cftime",
      "slug": "cftime",
      "featured": false,
      "summary": "Preserved fractional microseconds when parsing reference dates.",
      "representatives": [449]
    }
  ]
}
```

Live refreshes rank configured projects by descending GitHub stars. Offline renders use the cached order. Use a unique lowercase asset slug containing letters, digits, and single hyphens. The optional boolean `featured` field defaults to `true`; featured projects generate `assets/contrib-<slug>.svg` cards above the fold, while projects with `"featured": false` are still counted in `assets/contributions-summary.svg` and listed in the collapsible table of all selected projects. At least one project must be featured. Write the summary as a factual description of the user's contribution; it is deliberately maintained by a person rather than inferred from PR counts. Every representative PR must appear among that project's verified merged records, or generation fails.

The cache has this structure:

```json
{
  "username": "quetzal-china",
  "fetched_at": "2026-12-11T08:00:00Z",
  "projects": [
    {
      "repo": "OWNER/REPO",
      "pull_requests": [
        {
          "number": 123,
          "title": "Example title; replace with verified GitHub metadata",
          "url": "https://github.com/OWNER/REPO/pull/123",
          "state": "closed",
          "merged_at": "2026-12-10T08:00:00Z",
          "draft": false
        }
      ]
    }
  ]
}
```

The cache example above is a schema illustration, not an additional contribution claim. A real cache must contain exactly the configured repositories and the same username. Prefer a live refresh over hand-editing counts or PR metadata.

README must contain exactly one marker pair:

```html
<!-- CONTRIBUTIONS:START -->
<!-- CONTRIBUTIONS:END -->
```

Only the content between these markers is replaced. Each featured project card links to the author's merged PRs in that repository; the collapsible table lists every selected project with its summary, merged-PR filter link, and direct links to representative PRs. The footer reports the snapshot time in UTC.

## Visual behavior

Each project card is an original 820 × 164 SVG with a 16-pixel corner radius. Project titles use 22-pixel type, summaries 18-pixel type, and badges and metadata 16-pixel type. The overview is 820 × 94. The warm-white background is `#FFFDFC`, with purple `#78629E`, blue `#6D8FA8`, text `#404457`, muted text `#73788B`, and border `#E8E2EE`.

There are no theme selectors, external fonts, scripts, image dependencies, star counts, or remote card services. Variable text is XML-escaped. Contribution summaries wrap to two lines and are truncated if necessary; clipping bounds variable text areas. Each SVG includes a title and description, and each README image has descriptive alternative text.

After changing the selection, inspect the generated README and images before committing. Obsolete `contrib-*.svg` files are not deleted automatically; remove unused assets explicitly after reviewing the change. A daily scheduled refresh plus a manual workflow trigger is sufficient for this profile.
