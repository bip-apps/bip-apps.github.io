# bip-apps.github.io

The public website of the Bip apps (BipPlay, BipPic, bip-home), served by GitHub Pages at
<https://bip-apps.github.io>.

Plain HTML and one CSS file. No build step, no JavaScript, no frameworks, no external fonts,
no cookies, no analytics. Keep it that way.

| Path | Page |
|---|---|
| `index.html` | Home: the three apps, "Is it safe?", installing an APK, questions |
| `tv/` | For Fire TV's Downloader app (`bip-apps.github.io/tv`): two big download links |
| `play/`, `pic/`, `home/` | One page per project |
| `legal/` | Short summary, links to each repo's LEGAL / PRIVACY / SECURITY |
| `404.html`, `robots.txt`, `.nojekyll`, `favicon.ico`, `apple-touch-icon.png`, `img/` | The rest |

## After every release: update the download links

Release files have the version in their name (`BipPlay-TV-0.22.1.apk`), so a
`releases/latest/download/<name>` link would break at the next release. The pages link to the exact
files of the current stable release instead. One command updates every link, version number, file
size and "Try the preview" box (it reads the releases with the GitHub CLI and changes nothing else):

```sh
python update-links.py --check     # rewrite from the newest releases, then check each download link
git diff                           # look
git commit -am "Links: BipPlay 0.23.0" && git push
```

`--dry-run` shows what would change without writing. A "preview" box is shown only while a
pre-release newer than the stable release exists. The links it manages carry `data-dl`,
`data-ver`, `data-size` and `data-preview` attributes (see the top of `update-links.py`).

## Editing text

Write for families who are not technical: short sentences, plain words, no promises we can't keep
("safe", "legal": say what we do and link to LEGAL instead). No personal data of any kind: no names,
emails, home addresses, server addresses or places. The author is "the bip-apps contributors".
Mention YouTube, Google, Amazon or Immich only to say what the apps work with, and keep the
"not affiliated" note in the footer.

The header, navigation and footer are repeated in each page: change them everywhere.

## Publishing

The repository `bip-apps/bip-apps.github.io`, branch `main`, is published by GitHub Pages
(Settings > Pages > Deploy from a branch > `main` / root).
