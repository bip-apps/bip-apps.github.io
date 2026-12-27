# bip-apps.github.io

The public website of the Bip apps (BipPlay, BipPic, bip-home), served by GitHub Pages at
<https://bip-apps.github.io>.

Plain HTML and one CSS file. No build step, no JavaScript, no frameworks, no external fonts,
no cookies, no analytics. Icons are inline SVG drawn for this site. Keep it that way.

| Path | Page |
|---|---|
| `index.html` | Home: the three apps, "Is it safe?", installing an APK, questions |
| `tv/` | For Fire TV's Downloader app (`bip-apps.github.io/tv`): two big download links |
| `play/`, `pic/`, `home/` | One page per project |
| `legal/` | Short summary, links to each repo's LEGAL / PRIVACY / SECURITY |
| `404.html`, `robots.txt`, `.nojekyll`, `favicon.ico`, `apple-touch-icon.png`, `img/` | The rest |
| `img/shots/` | Real screenshots (WebP) |
| `img/illustration/` | Public-domain NASA photos used inside the illustrations; `img/credits.txt` lists them |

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

During the December 2026 signing-key transition, the fresh-install preview buttons, both certificate fingerprints, compatibility warnings, and checksums links are maintained explicitly in the home, play, pic and TV pages. Verify the exact release tag, asset names and certificate fingerprint before changing them. Never present a new signing key as an in-place update. Keep old stable downloads available until a verified migration is ready.

Features that exist only in a preview carry a label `<span class="tag preview" data-preview-of="BipPic">Preview</span>`.
The script never changes those, but when an app has no newer preview any more it prints a reminder with the
pages to check: remove the label if the feature shipped, or the text if it was dropped.

## Editing text

Write for families who are not technical: short sentences, plain words, no promises we can't keep
("safe", "legal": say what we do and link to LEGAL instead). No personal data of any kind: no names,
emails, home addresses, server addresses or places. The author is "the bip-apps contributors".
Mention YouTube, Google, Amazon or Immich only to say what the apps work with, and keep the
"not affiliated" note in the footer.

The header, navigation and footer are repeated in each page: change them everywhere.

## Screenshots and illustrations

Every picture is labelled **Real screenshot** or **Illustration**, and the two are never mixed up.

- **Real screenshots** (`img/shots/`) were taken on 2026-12-02 from the public preview builds on GitHub
  (BipPlay `0.23.0-preview.2`, BipPic `0.11.0-preview.2`), installed on an Android emulator (Medium Phone,
  API 36.1) with no account, no home server and no personal data. Captured with
  `adb -s emulator-5554 exec-out screencap -p`, with the emulator's demo mode for a clean status bar, then the
  status bar and gesture bar were cut off and the images converted to WebP (max 1080 px tall). Only NASA videos
  (public domain) are visible in them: no YouTube or other copyrighted thumbnails. Captions say which version and
  what the picture shows; screens from a preview carry the Preview label.
- **Illustrations** are drawn in HTML and CSS inside a phone or TV frame, for features that need a home server
  to show (BipPic's timeline, photo frames, sharing). They carry an "Illustration" label and a caption that says
  "Illustration, not a screenshot". The photos in them are NASA photos (public domain), listed with their NASA
  IDs in `img/credits.txt`. If you add Blender open-movie stills, credit
  "© Blender Foundation | www.blender.org" (CC BY) next to the picture and in `img/credits.txt`.

To retake screenshots, use a fresh emulator (never a real phone), the public release builds, and only
public-domain or openly licensed content on screen. Keep every page light: images get `width`, `height`, a real
`alt` text, and `loading="lazy"` below the first screen.

## Publishing

The repository `bip-apps/bip-apps.github.io`, branch `main`, is published by GitHub Pages
(Settings > Pages > Deploy from a branch > `main` / root).
