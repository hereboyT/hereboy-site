#!/usr/bin/env python3
"""Build the public landing, privacy, support and licence pages for Piingpong.

    python3 piingpong/build.py            # writes piingpong/dist/
    python3 piingpong/build.py --check    # also fails if any {{PLACEHOLDER}} or [TODO] is left, or a link leads nowhere

Every page in piingpong/src/*.html is an HTML fragment. Its first line is a comment with the page title:
<!-- title: Privacy Policy -->. {{KEY}} is replaced from gameone/config.json, which holds the company facts, and then
piingpong/config.json. {{ENGINE_VERSION}}, {{COMPONENTS}} and {{LICENCE_TEXTS}} come from piingpong/notices/.
The pages share the studio site's ../styles.css, so preview them from docs/piingpong/, not from dist/.
To publish, see "Piingpong pages" in README.md.
"""
from __future__ import annotations

import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
DOCS = ROOT.parent / "docs"

NAV = [("privacy.html", "Privacy"), ("support.html", "Support"), ("licenses.html", "Licences")]

# Godot's names for licences that most people know by another.
LICENCE_NAMES = {"Expat": "MIT License (Expat)", "FTL": "FreeType License (FTL)", "cereal": "BSD-3-Clause, as worded by cereal"}


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _anchor(licence: str) -> str:
    return "licence-" + re.sub(r"[^a-z0-9]+", "-", licence.lower())


def notices() -> dict[str, str]:
    godot, extra = _json(ROOT / "notices" / "godot.json"), _json(ROOT / "notices" / "extra.json")
    texts = {**godot["licenses"], **extra["licenses"]}

    def component(c: dict) -> str:
        words = re.split(r"( and | or )", c["license"])
        for w in words[::2]:
            if w not in texts:
                raise SystemExit(f"no licence text for {w!r}, used by {c['name']}")
        links = "".join(w if i % 2 else f'<a href="#{_anchor(w)}">{html.escape(w)}</a>' for i, w in enumerate(words))
        lines = "<br>".join("Copyright (c) " + html.escape(line) for line in c["copyright"])
        return f"<tr><th>{html.escape(c['name'])}</th><td>{lines}<br>Licence: {links}</td></tr>"

    def text(name: str, body: str) -> str:
        return f'<h3 id="{_anchor(name)}">{html.escape(LICENCE_NAMES.get(name, name))}</h3>\n<pre>{html.escape(body.strip())}</pre>'

    return {
        "ENGINE_VERSION": godot["version"].split("-")[0],
        "ENGINE_LICENCE": html.escape(godot["license"].strip()),
        "EXTRA_COMPONENTS": "\n".join(map(component, extra["components"])),
        # The engine itself comes first in Godot's list and has its own place on the page.
        "COMPONENTS": "\n".join(component(c) for c in godot["components"] if c["name"] != "Godot Engine"),
        "LICENCE_TEXTS": "\n".join(text(k, v) for k, v in sorted(texts.items(), key=lambda kv: kv[0].lower())),
    }


def render() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "static", DIST / "static")
    layout = (ROOT / "layout.html").read_text(encoding="utf-8")
    cfg = {**_json(ROOT.parent / "gameone" / "config.json"), **_json(ROOT / "config.json")}
    values = {**{k: str(v) for k, v in cfg.items() if not k.startswith("_")}, **notices()}
    for page in sorted(SRC.glob("*.html")):
        frag = page.read_text(encoding="utf-8")
        title = re.match(r"<!--\s*title:\s*(.*?)\s*-->", frag).group(1)
        nav = "".join(
            f'<a href="{href}"{" aria-current=\"page\"" if href == page.name else ""}>{label}</a>' for href, label in NAV)
        doc = layout.replace("{{PAGE_TITLE}}", title).replace("{{NAV}}", nav).replace("{{CONTENT}}", frag)
        doc = doc.replace("{{PAGE_PATH}}", "" if page.name == "index.html" else page.name)
        for k, v in values.items():
            doc = doc.replace("{{" + k + "}}", v)
        (DIST / page.name).write_text(doc, encoding="utf-8")


def check() -> int:
    problems = []
    for f in sorted(DIST.glob("*.html")):
        t = f.read_text(encoding="utf-8")
        problems += [f"{f.name}: {m}" for m in sorted(set(re.findall(r"\{\{\w+\}\}|\[TODO[^\]]*\]", t)))]
        for link in sorted(set(re.findall(r'(?:href|src)="([^"]+)"', t))):
            if re.match(r"https?:|mailto:", link):
                continue
            path, _, anchor = link.partition("#")
            # ../ leads to the rest of the site.
            target = (DOCS / path[3:] if path.startswith("../") else DIST / path) if path else f
            if not target.is_file():
                problems.append(f"{f.name}: {link} leads nowhere")
            elif anchor and f'id="{anchor}"' not in target.read_text(encoding="utf-8"):
                problems.append(f"{f.name}: {link} has no such place on the page")
    for p in problems:
        print("TODO", p)
    print(f"{len(problems)} problem(s) left" if problems else "pages ready: no placeholders left, all links lead somewhere")
    return 1 if problems else 0


def main() -> int:
    render()
    print(f"built {DIST}")
    return check() if "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
