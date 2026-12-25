# Maintaining the contribution cards

The profile displays a curated selection of public upstream contributions. Both the header and all contribution cards ship in paired light and dark SVG variants and adapt automatically to GitHub's color theme via native `<picture>` elements (`prefers-color-scheme`). Counts describe the selected projects only.

## Files

| File | Purpose |
| --- | --- |
| `data/contributions.json` | Project order, manually reviewed summaries, technical categories, and representative PR numbers |
| `data/contributions-cache.json` | Verified public merged PR records and the UTC snapshot timestamp |
| `scripts/update_contributions.py` | Fetching, validation, light/dark SVG card generation, and README replacement |
| `scripts/render_header.py` | Deterministic light/dark profile header SVG generator (`assets/header.svg` and `assets/header-dark.svg`) |
| `assets/header.svg`, `assets/header-dark.svg` | Light and dark 820 × 160 profile header cards |
| `assets/contrib-*.svg`, `assets/contrib-*-dark.svg` | Paired compact light and dark cards per featured project |
| `assets/contributions-summary.svg`, `assets/contributions-summary-dark.svg` | Paired light and dark totals across the selected projects |
| `README.md` | Profile markup including `<picture>` theme wrappers and the generated section between the contribution markers |

Both scripts use only the Python standard library. Python 3.10 or newer is required.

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

Only the content between these markers is replaced. Each featured project card links to the author's merged PRs in that repository; the 2-column collapsible table lists every selected project with its merged-PR filter link and direct links to representative PRs. The footer reports the snapshot time in UTC.

## Render the profile header

```bash
python3 scripts/render_header.py
```

This deterministically regenerates `assets/header.svg` (light) and `assets/header-dark.svg` (dark) at `820 × 160` (`rx="18"`) with no external dependencies.

## Visual behavior

- **Header (`820 × 160`, `rx="18"`)**: Rendered by `scripts/render_header.py` in paired light (`#FAF7FE` → `#FFFDFC` → `#F3F8FC`) and dark (`#191D2B` → `#141824` → `#121A28`, calibrated for GitHub `#0D1117`) themes.
- **Featured project cards (`820 × 92`, `rx="14"`)**: Compact, summary-free cards with a left purple-to-blue gradient bar, hierarchical `owner/repo` title (`20.5px`), representative PR numbers (`14.5px`), and a vertically centered merged-PR pill badge (`32px` height). Per-project summaries are kept in `data/contributions.json` and image `alt` text rather than rendered inside the SVG cards or the 2-column collapsible table.
- **Overview card (`820 × 94`, `rx="16"`)**: Three-column summary displaying total merged pull requests, selected public project count, and contribution scope.
- **Theme adaptation**: `README.md` wraps the header, overview card, and every featured project card in GitHub-native `<picture>` elements switching between `*-dark.svg` (`prefers-color-scheme: dark`) and `*.svg` (`prefers-color-scheme: light`). Light cards use `#FFFDFC` / `#E8E2EE` / `#78629E` / `#6D8FA8` / `#404457` / `#73788B`; dark cards use `#151923` / `#2A2F42` / `#C4B0EE` / `#8EB8D8` / `#E6E8F0` / `#939BB2` (with `#A8B1C7` for PR reference numbers).

There are no external fonts, scripts, image dependencies, star counts, or remote card services. Variable text is XML-escaped and clipped to bounded regions. Each SVG includes a `<title>` and `<desc>`, and each README image has descriptive alternative text.

After changing the selection, inspect the generated README and images before committing. Obsolete `contrib-*.svg` files are not deleted automatically; remove unused assets explicitly after reviewing the change. A daily scheduled refresh plus a manual workflow trigger is sufficient for this profile.
