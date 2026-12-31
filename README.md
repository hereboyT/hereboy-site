# Hereboy Studios website

The company website for Hereboy Studios, at [hereboy.co.za](https://hereboy.co.za).

It is a static site. Everything that gets published is in `docs/`, and the studio pages there have no build step.

| Path | What it is |
|---|---|
| `docs/index.html` | Home page: games, about us, contact |
| `docs/privacy.html` | Privacy policy |
| `docs/styles.css` | All styling |
| `docs/assets/img`, `docs/assets/video` | Logo and footage captured from the games |
| `docs/CNAME` | Custom domain for GitHub Pages |
| `docs/gameone/` | Space Odyssey legal and support pages, copied from `gameone/dist/`; do not edit here |
| `gameone/` | Source for those pages |
| `docs/piingpong/` | Piingpong pages, copied from `piingpong/dist/`; do not edit here |
| `piingpong/` | Source for those pages |
| `docs/tabletoptanks/` | Tabletop Tanks pages, copied from `docs/launch/site/` in the game repo (`hereboyT/tabletop-tanks`); edit them there |
| `HOSTING.md` | How to put the site live on the domain |

## Preview locally

```bash
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000.

## When a game launches

In `docs/index.html` (and `gameone/src/index.html` for Space Odyssey, `piingpong/src/index.html` for Piingpong), replace the "Coming soon" boxes in that game's `.stores` list with links to its store pages. Add a privacy policy for each game before submitting it, as both stores ask for one.

## Space Odyssey pages

`gameone/` builds the game's privacy, terms, support, odds, company, PAIA and licence pages. They live at `https://hereboy.co.za/gameone/`, beside the studio site, never in place of it, and share its `docs/styles.css`.

The odds page is generated from the game's code, so keep the game repo (`hereboyT/hereboy-gameone`) next to this one in a folder called `GameOne`, or set `GAMEONE_DIR` to its path.

1. Keep the company facts in `gameone/config.json` current, and update `EFFECTIVE_DATE` when a policy changes.
2. Run `python3 gameone/build.py --check`. VAT and EU/UK representative lines stay off the pages until those values are filled in. Everything it lists must be settled before the game goes on sale.
3. Copy the contents of `gameone/dist/` into `docs/gameone/`, except `app-ads.txt` and `.nojekyll`.
4. Once `ADMOB_PUBLISHER_ID` is real, merge the line from `gameone/dist/app-ads.txt` into `docs/app-ads.txt`. Ad networks only read it at the domain root.
5. If a page was added, list it in `docs/sitemap.xml`. Then push to `main`.

Rebuild and republish whenever the game's odds, data use or purchases change.

## Piingpong pages

`piingpong/` builds the game's landing, privacy, support and licence pages for `https://hereboy.co.za/piingpong/`. The game's Settings and its App Store forms link to these addresses, so never move them. Company facts come from `gameone/config.json`; `piingpong/config.json` holds only the game's name and `EFFECTIVE_DATE`. The company and PAIA pages are the ones in `docs/gameone/`.

1. Edit `piingpong/src/`, and update `EFFECTIVE_DATE` when the policy changes. The policy must keep agreeing with the game and with `docs/launch/STORE_FORMS.md` in its repo.
2. Run `python3 piingpong/build.py --check`, which also checks the links.
3. Replace `docs/piingpong/` with the contents of `piingpong/dist/`. Then push to `main`.

When the game moves to another version of Godot, write its notices again with the command at the top of `piingpong/notices/dump_godot.gd`, and check `piingpong/notices/extra.json` against the libraries in that version's iOS export template.

## Credits

Headings use [Silkscreen](https://github.com/googlefonts/silkscreen) under the SIL Open Font License (`docs/assets/fonts/OFL.txt`).
