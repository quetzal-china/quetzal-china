#!/usr/bin/env python3
"""Refresh selected public contributions and render light and dark SVG cards."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import html
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
START = "<!-- CONTRIBUTIONS:START -->"
END = "<!-- CONTRIBUTIONS:END -->"
PALETTES = {
    "light": {
        "background": "#FFFDFC",
        "border": "#E8E2EE",
        "purple": "#78629E",
        "blue": "#6D8FA8",
        "text": "#404457",
        "muted": "#73788B",
        "badge": "#F0EBF7",
        "badge_border": "#E3D9F0",
        "badge_text": "#78629E",
        "owner": "#87809B",
        "divider": "#E8E2EE",
    },
    "dark": {
        "background": "#151923",
        "border": "#2A2F42",
        "purple": "#C4B0EE",
        "blue": "#8EB8D8",
        "text": "#E6E8F0",
        "muted": "#939BB2",
        "badge": "#231F36",
        "badge_border": "#3B3459",
        "badge_text": "#D2C2F4",
        "owner": "#8E97B0",
        "divider": "#282E40",
    },
}
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif"


class UpdateError(ValueError):
    """An incomplete or inconsistent update that must not be published."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise UpdateError(message)


def nonempty_text(value: object, label: str) -> str:
    require(isinstance(value, str) and bool(value.strip()), f"{label} must be nonempty text")
    require(not any(ord(char) < 32 and char not in "\t\n\r" for char in value),
            f"{label} contains control characters")
    return value


def positive_number(value: object, label: str) -> int:
    require(type(value) is int and value > 0, f"{label} must be a positive integer")
    return value


def timestamp(value: object, label: str) -> datetime:
    text = nonempty_text(value, label)
    require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", text)),
            f"{label} must be an ISO timestamp with a timezone")
    try:
        result = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise UpdateError(f"{label} is not a valid timestamp") from exc
    return result


def read_json(path: Path) -> dict:
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise UpdateError(f"Cannot read valid JSON from {path.name}") from exc
    require(isinstance(result, dict), f"{path.name} must contain a JSON object")
    return result


def validate_config(config: dict) -> None:
    username = nonempty_text(config.get("username"), "username")
    require(bool(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username)),
            "username is not a valid GitHub login")
    projects = config.get("projects")
    require(isinstance(projects, list) and bool(projects), "projects must be a nonempty list")
    seen_repos, seen_slugs = set(), set()
    for project in projects:
        require(isinstance(project, dict), "Each project must be an object")
        repo = nonempty_text(project.get("repo"), "project.repo")
        require(bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", repo)),
                f"Invalid repository name: {repo}")
        require(repo.casefold() not in seen_repos, f"Duplicate repository: {repo}")
        seen_repos.add(repo.casefold())
        slug = nonempty_text(project.get("slug"), f"{repo}.slug")
        require(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug)), f"Invalid asset slug: {slug}")
        require(slug not in seen_slugs, f"Duplicate asset slug: {slug}")
        seen_slugs.add(slug)
        nonempty_text(project.get("summary"), f"{repo}.summary")
        featured = project.get("featured", True)
        require(isinstance(featured, bool), f"{repo}.featured must be a boolean")
        representatives = project.get("representatives")
        require(isinstance(representatives, list), f"{repo}.representatives must be a list")
        for number in representatives:
            positive_number(number, f"{repo} representative PR number")
        require(len(representatives) == len(set(representatives)), f"Duplicate representative PR in {repo}")
    require(any(project.get("featured", True) for project in projects),
            "At least one project must be featured")


def validate_cache(config: dict, cache: dict) -> dict[str, list[dict]]:
    cached_username = cache.get("username")
    require(isinstance(cached_username, str) and cached_username.casefold() == config["username"].casefold(),
            "Cache username does not match the configuration")
    fetched_at = timestamp(cache.get("fetched_at"), "cache.fetched_at")
    require(fetched_at.utcoffset().total_seconds() == 0, "cache.fetched_at must be UTC")
    rows = cache.get("projects")
    require(isinstance(rows, list), "cache.projects must be a list")
    expected = {item["repo"].casefold(): item for item in config["projects"]}
    result = {}
    for row in rows:
        require(isinstance(row, dict), "Each cached project must be an object")
        repo = nonempty_text(row.get("repo"), "cached project.repo")
        key = repo.casefold()
        require(key in expected, f"Cache contains an unselected repository: {repo}")
        require(key not in result, f"Duplicate cached repository: {repo}")
        prs = row.get("pull_requests")
        require(isinstance(prs, list), f"{repo}.pull_requests must be a list")
        seen = set()
        for pr in prs:
            require(isinstance(pr, dict), f"Invalid PR object in {repo}")
            number = positive_number(pr.get("number"), f"{repo} PR number")
            require(number not in seen, f"Duplicate PR #{number} in {repo}")
            seen.add(number)
            nonempty_text(pr.get("title"), f"{repo}#{number}.title")
            expected_url = f"https://github.com/{expected[key]['repo']}/pull/{number}"
            url = nonempty_text(pr.get("url"), f"{repo}#{number}.url")
            require(url.casefold() == expected_url.casefold(), f"Unexpected PR URL for {repo}#{number}")
            require(pr.get("state") == "closed", f"{repo}#{number} is not closed")
            timestamp(pr.get("merged_at"), f"{repo}#{number}.merged_at")
            require(pr.get("draft") is False, f"{repo}#{number}.draft must explicitly be false")
        for number in expected[key]["representatives"]:
            require(number in seen, f"Representative {repo}#{number} is not a verified merged PR")
        result[key] = sorted(prs, key=lambda pr: pr["number"])
    require(set(result) == set(expected), "Cache does not contain every selected repository")
    return result


def github_get(path: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "selected-contributions-profile/1.0",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(f"https://api.github.com{path}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        raise UpdateError(f"GitHub request failed with HTTP {exc.code}; previous cards were kept") from exc
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, UnicodeError) as exc:
        raise UpdateError("GitHub request failed or returned invalid JSON; previous cards were kept") from exc
    require(isinstance(result, dict), "GitHub returned an unexpected response")
    return result


def fetch_project(repo: str, username: str) -> tuple[int, list[dict]]:
    metadata = github_get(f"/repos/{repo}")
    require(metadata.get("private") is False, f"{repo} is not verified as a public repository")
    require(str(metadata.get("full_name", "")).casefold() == repo.casefold(),
            f"{repo} was renamed; update its configured name before refreshing")
    items, seen = [], set()
    total = None
    page = 1
    while total is None or len(items) < total:
        query = urllib.parse.urlencode({
            "q": f"repo:{repo} author:{username} is:pr is:merged is:public",
            "per_page": 100,
            "page": page,
            "sort": "created",
            "order": "asc",
        })
        payload = github_get(f"/search/issues?{query}")
        require(payload.get("incomplete_results") is False, f"Incomplete search results for {repo}")
        count = payload.get("total_count")
        require(type(count) is int and 0 <= count <= 1000,
                f"Search count for {repo} is missing, invalid, or exceeds GitHub's 1,000-result limit")
        if total is None:
            total = count
        require(total == count, f"Search results changed while fetching {repo}; retry later")
        batch = payload.get("items")
        require(isinstance(batch, list), f"Missing search items for {repo}")
        expected_size = min(100, total - len(items))
        require(len(batch) == expected_size, f"Missing or unexpected search results for {repo}")
        for item in batch:
            require(isinstance(item, dict), f"Invalid search item for {repo}")
            number = positive_number(item.get("number"), f"{repo} PR number")
            require(number not in seen, f"Duplicate search result for {repo}#{number}")
            seen.add(number)
            require(str(item.get("repository_url", "")).casefold() == f"https://api.github.com/repos/{repo}".casefold(),
                    f"Unexpected repository in search results for {repo}")
            require(isinstance(item.get("user"), dict)
                    and str(item["user"].get("login", "")).casefold() == username.casefold(),
                    f"Unexpected author for {repo}#{number}")
            pull = item.get("pull_request")
            require(isinstance(pull, dict), f"Search result {repo}#{number} is not a PR")
            # Search responses can omit merge metadata. Read the PR itself when necessary.
            if "merged_at" not in pull or type(item.get("draft")) is not bool:
                detail = github_get(f"/repos/{repo}/pulls/{number}")
                require(detail.get("number") == number, f"Unexpected PR returned for {repo}#{number}")
                require(isinstance(detail.get("user"), dict)
                        and str(detail["user"].get("login", "")).casefold() == username.casefold(),
                        f"Unexpected author in PR details for {repo}#{number}")
                require(detail.get("merged") is True, f"{repo}#{number} is not confirmed merged")
                source, merged_at = detail, detail.get("merged_at")
            else:
                source, merged_at = item, pull.get("merged_at")
            items.append({
                "number": number,
                "title": source.get("title"),
                "url": source.get("html_url"),
                "state": source.get("state"),
                "merged_at": merged_at,
                "draft": source.get("draft"),
            })
        page += 1
    stars = metadata.get("stargazers_count")
    require(type(stars) is int and stars >= 0, f"Missing star count for {repo}")
    return stars, items


def fetch_cache(config: dict) -> dict:
    # Cache rank only so daily star fluctuations do not create commits.
    ranked = []
    for project in config["projects"]:
        repo = project["repo"]
        stars, prs = fetch_project(repo, config["username"])
        ranked.append((-stars, repo, prs))
    projects = [{"repo": repo, "pull_requests": prs} for _, repo, prs in sorted(ranked)]
    return {
        "username": config["username"],
        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "projects": projects,
    }


def text_width(text: str, font_size: float) -> float:
    """Conservative layout estimate; clipping also bounds every variable text area."""
    total = 0.0
    for char in text:
        if unicodedata.combining(char):
            continue
        if unicodedata.east_asian_width(char) in ("W", "F"):
            factor = 1.05
        elif char in " ilI.,:;!'`|":
            factor = 0.36
        elif char in "MWmw@%&":
            factor = 0.95
        elif char.isupper():
            factor = 0.75
        else:
            factor = 0.61
        total += font_size * factor
    return total


def normalized(text: str) -> str:
    return " ".join(text.split())


def ellipsize(text: str, width: float, size: float) -> str:
    text = normalized(text)
    if text_width(text, size) <= width:
        return text
    while text and text_width(text.rstrip() + "…", size) > width:
        text = text[:-1]
    return text.rstrip() + "…"


def wrap_lines(text: str, width: float, size: float, limit: int = 2) -> list[str]:
    remaining = normalized(text)
    lines = []
    while remaining and len(lines) < limit:
        if len(lines) == limit - 1:
            lines.append(ellipsize(remaining, width, size))
            break
        if text_width(remaining, size) <= width:
            lines.append(remaining)
            break
        end = 1
        while end <= len(remaining) and text_width(remaining[:end], size) <= width:
            end += 1
        end = max(1, end - 1)
        space = remaining.rfind(" ", 0, end + 1)
        if space >= end // 2:
            end = space
        lines.append(remaining[:end].rstrip())
        remaining = remaining[end:].lstrip()
    return lines


def escaped(value: object) -> str:
    return html.escape(str(value), quote=True)


def svg_text(x: float, y: float, text: str, size: float, color: str, weight: int = 400,
             extra: str = "") -> str:
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{weight}" '
            f'fill="{color}" {extra}>{escaped(text)}</text>')


def svg_open(height: int, title: str, description: str, theme: str = "light", radius: int = 16) -> str:
    palette = PALETTES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{height}" '
            f'viewBox="0 0 820 {height}" role="img" aria-labelledby="title description">\n'
            f'<title id="title">{escaped(title)}</title>\n'
            f'<desc id="description">{escaped(description)}</desc>\n'
            f'<g font-family="{escaped(FONT)}">\n'
            f'<rect x="0.5" y="0.5" width="819" height="{height - 1}" rx="{radius}" '
            f'fill="{palette["background"]}" stroke="{palette["border"]}"/>')


def render_card(project: dict, prs: list[dict], theme: str = "light") -> str:
    palette = PALETTES[theme]
    count = len(prs)
    metric = f"{count} merged PR" + ("" if count == 1 else "s")
    representatives = " · ".join(f"#{number}" for number in project["representatives"])
    pr_text = representatives if representatives else "Merged contributions"
    description = f"{project['repo']}: {metric}. Representative pull requests: {pr_text}."
    badge_width = max(142.0, round(text_width(metric, 14.5) + 40.0))
    badge_x = 796.0 - badge_width
    title_width = badge_x - 52.0
    parts = [svg_open(92, f"{project['repo']} — {metric}", description, theme=theme, radius=14)]
    parts.append(
        '<defs>'
        '<linearGradient id="accent-bar" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{palette["purple"]}"/>'
        f'<stop offset="100%" stop-color="{palette["blue"]}"/>'
        '</linearGradient>'
        f'<clipPath id="heading"><rect x="34" y="16" width="{title_width:g}" height="34"/></clipPath>'
        f'<clipPath id="pr-line"><rect x="34" y="50" width="{title_width:g}" height="28"/></clipPath>'
        '</defs>'
    )
    parts.append('<rect x="16" y="18" width="3.5" height="56" rx="1.75" fill="url(#accent-bar)"/>')
    full_label = ellipsize(project["repo"], title_width, 20.5)
    if full_label == project["repo"] and "/" in full_label:
        owner, repo_name = full_label.split("/", 1)
        parts.append(
            f'<text x="34" y="42" font-size="20.5" clip-path="url(#heading)">'
            f'<tspan fill="{palette["owner"]}" font-weight="500">{escaped(owner + "/")}</tspan>'
            f'<tspan fill="{palette["purple"]}" font-weight="650">{escaped(repo_name)}</tspan>'
            '</text>'
        )
    else:
        parts.append(svg_text(34, 42, full_label, 20.5, palette["purple"], 650, 'clip-path="url(#heading)"'))
    parts.append(svg_text(34, 68, ellipsize(pr_text, title_width, 14.5), 14.5, palette["muted"], 400,
                          'clip-path="url(#pr-line)"'))
    parts.append(
        f'<rect x="{badge_x:g}" y="30" width="{badge_width:g}" height="32" rx="16" '
        f'fill="{palette["badge"]}" stroke="{palette["badge_border"]}" stroke-width="1"/>'
    )
    parts.append(f'<circle cx="{badge_x + 20:g}" cy="46" r="3.2" fill="{palette["purple"]}"/>')
    parts.append(svg_text(badge_x + (badge_width + 12.0) / 2.0, 51, metric, 14.5, palette["badge_text"], 600,
                          'text-anchor="middle"'))
    parts.append('</g></svg>\n')
    return "\n".join(parts)


def render_summary(total: int, project_count: int, theme: str = "light") -> str:
    palette = PALETTES[theme]
    description = (f"{total} merged pull requests across {project_count} selected public projects. "
                   "Counts cover the selected projects, not all GitHub contributions. Scope: code and documentation.")
    parts = [svg_open(94, "Selected open source contributions", description, theme=theme, radius=16)]
    parts.append(f'<path d="M285 23V71 M550 23V71" stroke="{palette["divider"]}"/>')
    parts.extend([
        svg_text(24, 44, str(total), 30, palette["purple"], 600),
        svg_text(24, 68, "merged pull request" + ("" if total == 1 else "s"), 16, palette["muted"]),
        svg_text(310, 44, str(project_count), 30, palette["purple"], 600),
        svg_text(310, 68, "selected public project" + ("" if project_count == 1 else "s"), 16, palette["muted"]),
        svg_text(575, 44, "Code & docs", 23, palette["blue"], 600),
        svg_text(575, 68, "Contribution scope", 16, palette["muted"]),
        '</g></svg>\n',
    ])
    return "\n".join(parts)


def render_outputs(root: Path, config: dict, cache: dict, projects: dict[str, list[dict]]) -> dict[Path, bytes]:
    readme_path = root / "README.md"
    try:
        readme = readme_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise UpdateError("Cannot read README.md; no files were changed") from exc
    require(readme.count(START) == readme.count(END) == 1,
            "README.md must contain exactly one CONTRIBUTIONS:START and CONTRIBUTIONS:END marker")
    start, end = readme.index(START) + len(START), readme.index(END)
    require(start <= end, "README contribution markers are out of order")
    total = sum(len(prs) for prs in projects.values())
    count = len(config["projects"])
    output = {
        root / "assets/contributions-summary.svg": render_summary(total, count, theme="light").encode("utf-8"),
        root / "assets/contributions-summary-dark.svg": render_summary(total, count, theme="dark").encode("utf-8"),
    }
    overview_alt = f"{total} merged pull requests across {count} selected public projects. Code and documentation."
    lines = [
        '<p align="left">',
        '  <picture>',
        '    <source media="(prefers-color-scheme: dark)" srcset="./assets/contributions-summary-dark.svg" />',
        '    <source media="(prefers-color-scheme: light)" srcset="./assets/contributions-summary.svg" />',
        f'    <img src="./assets/contributions-summary.svg" width="820" alt="{escaped(overview_alt)}" />',
        '  </picture>',
        '</p>',
        '',
    ]
    for project in config["projects"]:
        if not project.get("featured", True):
            continue
        repo, slug = project["repo"], project["slug"]
        prs = projects[repo.casefold()]
        output[root / f"assets/contrib-{slug}.svg"] = render_card(project, prs, theme="light").encode("utf-8")
        output[root / f"assets/contrib-{slug}-dark.svg"] = render_card(project, prs, theme="dark").encode("utf-8")
        query = urllib.parse.urlencode({"q": f"is:pr is:merged author:{config['username']}"})
        link = f"https://github.com/{repo}/pulls?{query}"
        pr_label = "merged PR" + ("" if len(prs) == 1 else "s")
        alt = f"{repo}: {len(prs)} {pr_label}. {project['summary']}"
        lines.extend([
            '<p align="left">',
            f'  <a href="{escaped(link)}">',
            '    <picture>',
            f'      <source media="(prefers-color-scheme: dark)" srcset="./assets/contrib-{slug}-dark.svg" />',
            f'      <source media="(prefers-color-scheme: light)" srcset="./assets/contrib-{slug}.svg" />',
            f'      <img src="./assets/contrib-{slug}.svg" width="820" alt="{escaped(alt)}" />',
            '    </picture>',
            '  </a>',
            '</p>',
            '',
        ])
    lines.extend(['<details>',
                  f'<summary><samp>All {count} selected projects &amp; representative pull requests →</samp></summary>', '',
                  '| Project | Summary | Merged pull requests |', '| :--- | :--- | :--- |'])
    for project in config["projects"]:
        repo = project["repo"]
        query = urllib.parse.urlencode({"q": f"is:pr is:merged author:{config['username']}"})
        link = f"https://github.com/{repo}/pulls?{query}"
        by_number = {pr["number"]: pr for pr in projects[repo.casefold()]}
        references = " · ".join(f"[#{number}]({by_number[number]['url']})" for number in project["representatives"])
        summary_cell = normalized(project["summary"]).replace("|", "\\|")
        lines.append(f"| [{repo}]({link}) | {summary_cell} | {references or 'See project card'} |")
    lines.extend(['', '</details>', ''])
    snapshot = timestamp(cache["fetched_at"], "cache.fetched_at").strftime("%Y-%m-%d %H:%M UTC")
    lines.append(f"<sub>Counts cover these {count} selected public projects only. Snapshot: {snapshot}.</sub>")
    body = "\n" + "\n".join(lines) + "\n"
    output[readme_path] = (readme[:start] + body + readme[end:]).encode("utf-8")
    return output


def commit_outputs(output: dict[Path, bytes]) -> int:
    """Stage every changed file, then replace; roll back if a filesystem write fails."""
    changed = {}
    previous = {}
    staged = {}
    replaced = []
    try:
        for path, content in output.items():
            previous[path] = path.read_bytes() if path.exists() else None
            if previous[path] != content:
                changed[path] = content
        for path, content in changed.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
                staged[path] = Path(handle.name)
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(staged[path], 0o644)
        for path, temporary in staged.items():
            os.replace(temporary, path)
            replaced.append(path)
    except OSError as exc:
        rollback_errors = []
        for path in reversed(replaced):
            try:
                if previous[path] is None:
                    path.unlink(missing_ok=True)
                else:
                    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".contribution-rollback.", delete=False) as handle:
                        handle.write(previous[path])
                        rollback = Path(handle.name)
                    os.chmod(rollback, 0o644)
                    os.replace(rollback, path)
            except OSError:
                rollback_errors.append(str(path))
        suffix = f" Restore these files manually: {', '.join(rollback_errors)}" if rollback_errors else " Previous content was restored."
        raise UpdateError("Could not save the complete update." + suffix) from exc
    finally:
        for temporary in staged.values():
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass
    return len(changed)


def comparable_data(config: dict, projects: dict[str, list[dict]]) -> dict:
    """Ignore timestamps and ordering so unchanged data does not create daily commits."""
    return {
        "username": config["username"].casefold(),
        "projects": {
            repo: [{
                "number": pr["number"],
                "title": pr["title"],
                "url": pr["url"].casefold(),
                "state": pr["state"],
                "merged_at": timestamp(pr["merged_at"], "merged_at").astimezone(timezone.utc).isoformat(),
                "draft": pr["draft"],
            } for pr in prs]
            for repo, prs in sorted(projects.items())
        },
    }


def project_order(cache: dict) -> list[str]:
    return [entry["repo"].casefold() for entry in cache["projects"]]


def run(*, from_cache: bool, root: Path = ROOT) -> int:
    config = read_json(root / "data/contributions.json")
    validate_config(config)
    cache = read_json(root / "data/contributions-cache.json") if from_cache else fetch_cache(config)
    projects = validate_cache(config, cache)
    save_cache = not from_cache
    if not from_cache and (root / "data/contributions-cache.json").exists():
        try:
            old_cache = read_json(root / "data/contributions-cache.json")
            old_projects = validate_cache(config, old_cache)
        except UpdateError:
            pass  # A complete fresh fetch can replace an invalid or obsolete cache.
        else:
            if (project_order(cache) == project_order(old_cache)
                    and comparable_data(config, projects) == comparable_data(config, old_projects)):
                cache, projects = old_cache, old_projects
                save_cache = False
    order = project_order(cache)
    config["projects"].sort(key=lambda p: order.index(p["repo"].casefold()))
    output = render_outputs(root, config, cache, projects)
    if save_cache:
        output[root / "data/contributions-cache.json"] = (json.dumps(cache, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    changed = commit_outputs(output)
    total = sum(len(prs) for prs in projects.values())
    print(f"Rendered {total} merged PRs across {len(projects)} selected public projects; {changed} file(s) changed.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--from-cache", action="store_true", help="Render the verified cache without network calls or changing its timestamp")
    args = parser.parse_args()
    try:
        return run(from_cache=args.from_cache)
    except (UpdateError, OSError) as exc:
        print(f"Contribution refresh failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
