#!/usr/bin/env python3
"""Build the public legal / support pages for Space Odyssey (repo: hereboyT/hereboy-gameone).

    python3 gameone/build.py            # writes gameone/dist/
    python3 gameone/build.py --check    # also fails if any {{PLACEHOLDER}} or [TODO] is left

Every page in gameone/src/*.html is an HTML fragment. Its first line is a comment with the page
title:  <!-- title: Privacy Policy -->. {{KEY}} is replaced from gameone/config.json. {{ODDS_TABLES}}
is generated from the game's src/data/catalog.gd so the published odds always match the game. The game
repo is expected next to this one as GameOne/; set GAMEONE_DIR if it is somewhere else.
The pages share the studio site's ../styles.css, so preview them from docs/gameone/, not from dist/.
To publish, see "Space Odyssey pages" in README.md.
"""
from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
GAME = Path(os.environ.get("GAMEONE_DIR") or ROOT.parents[1] / "GameOne")
CATALOG = GAME / "src" / "data" / "catalog.gd"

# Lines using these are left out while the value is still a [TODO]; --check still reports them.
OPTIONAL = ("COMPANY_VAT_NO", "EU_REPRESENTATIVE", "UK_REPRESENTATIVE")

NAV = [
    ("privacy.html", "Privacy"),
    ("terms.html", "Terms"),
    ("support.html", "Support"),
    ("odds.html", "Odds"),
    ("legal.html", "Company"),
]


# ---------------------------------------------------------------- odds from catalog.gd
def _parse_table(body: str) -> list[tuple[int, dict]]:
    rows = []
    for m in re.finditer(r'\{"w":\s*(\d+),\s*"grant":\s*(\{[^}]*\})\}', body):
        rows.append((int(m.group(1)), json.loads(m.group(2))))
    return rows


def _grant_text(g: dict) -> str:
    parts = []
    for k, v in g.items():
        if k == "minerals":
            parts.append(f"{v} minerals")
        elif k == "gems":
            parts.append(f"{v} gems")
        elif k == "head_start":
            parts.append(f"{v} Head Start booster" + ("s" if v != 1 else ""))
        elif k == "crate":
            parts.append(f"1 {str(v).title()} Supply Crate")
        elif k == "skin":
            parts.append(f"a random {v} suit you don't own yet*")
        else:
            parts.append(f"{k}: {v}")
    return " + ".join(parts)


def odds_tables() -> str:
    if not CATALOG.is_file():
        raise SystemExit(f"game catalog not found: {CATALOG} (set GAMEONE_DIR to the game repo)")
    text = CATALOG.read_text(encoding="utf-8")
    out = []
    crates = re.search(r"const CRATES := \{(.*?)\n\}", text, re.S)
    if not crates:
        raise SystemExit("could not find CRATES in catalog.gd")
    for m in re.finditer(r'"(\w+)":\s*\{"title":\s*"([^"]+)".*?"table":\s*\[(.*?)\]\}', crates.group(1), re.S):
        out.append(_render_table(m.group(2).title(), _parse_table(m.group(3))))
    wheel = re.search(r"const WHEEL := \[(.*?)\n\]", text, re.S)
    if wheel:
        out.append(_render_table("Lucky Wheel (per spin)", _parse_table(wheel.group(1))))
    dup = re.search(r"const DUPLICATE_SKIN_GEMS := (\{[^}]*\})", text)
    if dup:
        d = json.loads(dup.group(1))
        out.append(
            "<p class=\"small\">* If you already own every suit of that rarity you receive gems instead: "
            + ", ".join(f"{k} {v} gems" for k, v in d.items())
            + ".</p>"
        )
    return "\n".join(out)


def _render_table(title: str, rows: list[tuple[int, dict]]) -> str:
    total = sum(w for w, _ in rows)
    body = "".join(
        f"<tr><td>{html.escape(_grant_text(g))}</td><td class=\"num\">{w * 100 / total:.1f}%</td></tr>"
        for w, g in rows
    )
    return (
        f"<h3>{html.escape(title)}</h3>"
        f"<table><thead><tr><th>Reward</th><th class=\"num\">Chance</th></tr></thead><tbody>{body}</tbody></table>"
    )


# ---------------------------------------------------------------- build
def render(cfg: dict) -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    shutil.copytree(ROOT / "static", DIST / "static")
    layout = (ROOT / "layout.html").read_text(encoding="utf-8")
    values = {k: str(v) for k, v in cfg.items() if not k.startswith("_")}
    values["ODDS_TABLES"] = odds_tables()
    for page in sorted(SRC.glob("*.html")):
        frag = page.read_text(encoding="utf-8")
        for k in OPTIONAL:
            if values.get(k, "").startswith("[TODO"):
                frag = "".join(ln for ln in frag.splitlines(True) if "{{" + k + "}}" not in ln)
        m = re.match(r"<!--\s*title:\s*(.*?)\s*-->", frag)
        title = m.group(1) if m else page.stem.title()
        nav = "".join(
            f'<a href="{href}"{" aria-current=\"page\"" if href == page.name else ""}>{label}</a>'
            for href, label in NAV
        )
        doc = layout.replace("{{PAGE_TITLE}}", title).replace("{{NAV}}", nav).replace("{{CONTENT}}", frag)
        doc = doc.replace("{{PAGE_PATH}}", "" if page.name == "index.html" else page.name)
        for _ in range(2):  # config values may themselves contain {{KEYS}}
            for k, v in values.items():
                doc = doc.replace("{{" + k + "}}", v)
        (DIST / page.name).write_text(doc, encoding="utf-8")
    ads = cfg.get("ADMOB_PUBLISHER_ID", "")
    (DIST / "app-ads.txt").write_text(f"google.com, {ads}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")


def check(cfg: dict) -> int:
    problems = [f"config.json: {k}: {cfg[k]}" for k in OPTIONAL if str(cfg.get(k, "")).startswith("[TODO")]
    for f in sorted(DIST.rglob("*")):
        if f.suffix not in (".html", ".txt"):
            continue
        t = f.read_text(encoding="utf-8")
        for m in sorted(set(re.findall(r"\{\{\w+\}\}|\[TODO[^\]]*\]", t))):
            problems.append(f"{f.relative_to(DIST)}: {m}")
    if "pub-0000000000000000" in (DIST / "app-ads.txt").read_text():
        problems.append("app-ads.txt: ADMOB_PUBLISHER_ID is still the placeholder")
    for p in problems:
        print("TODO", p)
    print(f"{len(problems)} placeholder(s) left" if problems else "site ready: no placeholders left")
    return 1 if problems else 0


def main() -> int:
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    render(cfg)
    print(f"built {DIST}")
    return check(cfg) if "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
