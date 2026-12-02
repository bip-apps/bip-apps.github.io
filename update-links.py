#!/usr/bin/env python3
"""Rewrite the download links, versions and sizes on this site from the GitHub releases.

Why: release files have the version in their name (BipPlay-TV-0.22.1.apk), so a
".../releases/latest/download/<name>" link would break at the next release. The pages
link to the exact file of the current stable release instead, and this script keeps
those links up to date.

Usage (needs the GitHub CLI `gh`, read-only):
    python update-links.py            # rewrite the pages from the newest releases
    python update-links.py --dry-run  # only show what would change
    python update-links.py --check    # also check every download link answers (HEAD)

What it changes, in every .html file (nothing else is touched):
    <a data-dl="BipPlay:phone" href="...">       phone APK of the latest stable release
    <a data-dl="BipPlay:tv" href="...">          TV APK of the latest stable release
    <a data-dl="BipPlay:release" href="...">     release page of the latest stable release
    <a data-dl="BipPlay:preview" href="...">     release page of the newest preview
    <span data-ver="BipPlay">0.22.1</span>       stable version
    <span data-ver="BipPlay:preview">...</span>  preview version ("0.23.0 preview 2")
    <span data-size="BipPlay:tv">64 MB</span>    file size
    <div data-preview="BipPlay">                 hidden when there is no preview newer than stable

It also reads (never changes) the "Preview" labels on features that are only in a preview:
    <span class="tag preview" data-preview-of="BipPic">   (several apps: "BipPic BipPlay")
When an app has no preview newer than its stable release any more, those features have probably
shipped (or been dropped): the script prints a reminder listing the pages to check by hand.
Text that says which version the screenshots were taken from is plain text on purpose.
"""
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ORG = "bip-apps"
REPOS = ["BipPlay", "BipPic", "bip-home"]
ROOT = Path(__file__).resolve().parent


def gh(*args):
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8")
    return json.loads(out.stdout)


def preview_label(tag):
    # v0.23.0-preview.2 -> 0.23.0 preview 2
    return tag.lstrip("v").replace("-preview.", " preview ").replace("-", " ")


def collect():
    links, texts, previews = {}, {}, {}
    for repo in REPOS:
        full = f"{ORG}/{repo}"
        stable = gh("release", "view", "-R", full, "--json", "tagName,publishedAt,assets")
        tag = stable["tagName"]
        base = f"https://github.com/{full}/releases"
        links[f"{repo}:release"] = f"{base}/tag/{tag}"
        texts[f"ver:{repo}"] = tag.lstrip("v")
        for asset in stable["assets"]:
            name = asset["name"]
            kind = None
            if re.fullmatch(rf"{re.escape(repo)}-TV-[\w.\-]+\.apk", name):
                kind = "tv"
            elif re.fullmatch(rf"{re.escape(repo)}-\d[\w.\-]*\.apk", name):
                kind = "phone"
            if kind:
                links[f"{repo}:{kind}"] = f"{base}/download/{tag}/{name}"
                texts[f"size:{repo}:{kind}"] = f"{round(asset['size'] / 1_000_000)} MB"
        releases = gh("release", "list", "-R", full, "--limit", "30",
                      "--json", "tagName,isPrerelease,isDraft,publishedAt")
        newer = [r for r in releases
                 if r["isPrerelease"] and not r["isDraft"] and r["publishedAt"] > stable["publishedAt"]]
        newer.sort(key=lambda r: r["publishedAt"], reverse=True)
        previews[repo] = bool(newer)
        if newer:
            ptag = newer[0]["tagName"]
            links[f"{repo}:preview"] = f"{base}/tag/{ptag}"
            texts[f"ver:{repo}:preview"] = preview_label(ptag)
    return links, texts, previews


def rewrite(html, links, texts, previews, errors, where):
    def fix_link(m):
        tag, key = m.group(0), m.group(1)
        if key not in links:
            if key.endswith(":preview"):
                return tag  # block is hidden anyway; keep the old link
            errors.append(f"{where}: no value for data-dl={key}")
            return tag
        return re.sub(r'href="[^"]*"', f'href="{links[key]}"', tag, count=1)

    def fix_text(m):
        kind, key = m.group(2), m.group(3)
        value = texts.get(f"{kind}:{key}")
        if value is None:
            if key.endswith(":preview"):
                return m.group(0)
            errors.append(f"{where}: no value for data-{kind}={key}")
            return m.group(0)
        return m.group(1) + value + m.group(5)

    def fix_preview(m):
        tag, key = m.group(0), m.group(1)
        if key not in previews:
            errors.append(f"{where}: unknown data-preview={key}")
            return tag
        tag = re.sub(r"\s+hidden(?=[\s>])", "", tag)
        return tag if previews[key] else tag[:-1] + " hidden>"

    html = re.sub(r'<a\b[^>]*\bdata-dl="([^"]+)"[^>]*>', fix_link, html)
    html = re.sub(r'(<span\b[^>]*\bdata-(ver|size)="([^"]+)"[^>]*>)([^<]*)(</span>)', fix_text, html)
    html = re.sub(r'<\w+\b[^>]*\bdata-preview="([^"]+)"[^>]*>', fix_preview, html)
    return html


def stale_preview_labels(previews):
    """Pages that still carry data-preview-of labels for an app that has no newer preview."""
    stale = {}
    for path in sorted(ROOT.rglob("*.html")):
        html = path.read_text(encoding="utf-8")
        for m in re.finditer(r'\bdata-preview-of="([^"]+)"', html):
            for repo in m.group(1).split():
                if not previews.get(repo, False):
                    page = path.relative_to(ROOT).as_posix()
                    stale.setdefault(repo, {}).setdefault(page, 0)
                    stale[repo][page] += 1
    return stale


def head(url):
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "bip-site-link-check"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except OSError as e:
        return f"error: {e}"


def main():
    dry = "--dry-run" in sys.argv
    check = "--check" in sys.argv
    links, texts, previews = collect()
    for repo in REPOS:
        state = texts.get(f"ver:{repo}:preview", "none")
        print(f"{repo}: stable {texts[f'ver:{repo}']}, preview: {state}")
    errors, changed = [], []
    for path in sorted(ROOT.rglob("*.html")):
        old = path.read_text(encoding="utf-8")
        new = rewrite(old, links, texts, previews, errors, path.relative_to(ROOT).as_posix())
        if new != old:
            changed.append((path, new))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print("Nothing written.", file=sys.stderr)
        return 1
    for path, new in changed:
        print(("would update " if dry else "updated ") + path.relative_to(ROOT).as_posix())
        if not dry:
            path.write_text(new, encoding="utf-8", newline="\n")
    if not changed:
        print("Already up to date.")
    stale = stale_preview_labels(previews)
    for repo, pages in sorted(stale.items()):
        where = ", ".join(f"{page} ({n})" for page, n in sorted(pages.items()))
        print(f"Reminder: {repo} has no preview newer than its stable release, "
              f"but these pages still label features as Preview: {where}. Check them by hand.")
    if check:
        bad = 0
        for key, url in sorted(links.items()):
            status = head(url)
            ok = status in (200, 302)
            bad += not ok
            print(f"{'ok ' if ok else 'BAD'} {status} {url}")
        if bad:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
