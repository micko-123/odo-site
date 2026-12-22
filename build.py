"""Builds the Odo website and checks it before you push.

    python build.py

1. Copies docs/PRIVACY_POLICY.md and docs/TERMS_OF_SERVICE.md from the app
   repository next to this one (../odo) into legal-src/, so the app repo
   stays the single source of the legal text. Without ../odo it builds from
   the copies already in legal-src/.
2. Turns them into privacy/index.html and terms/index.html. The privacy
   policy's private notes for the Play Data safety form (everything after
   the first "---" line) are left out of the page.
3. Stops if anything is still to fill in: a [PLACEHOLDER] or DRAFT.

Odo has no config.json: the app makes no network calls except AdMob
(CLAUDE.md), so nothing on this site is read by the app.

Only Python's standard library is used: nothing to install.
"""

import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
APP_DOCS = ROOT.parent / "odo" / "docs"
SOURCES = {
    "privacy": ("PRIVACY_POLICY.md", "Odo · Privacy Policy"),
    "terms": ("TERMS_OF_SERVICE.md", "Odo · Terms of Service"),
}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<main>
<p class="back"><a href="../">&larr; Odo</a></p>
{body}
</main>
</body>
</html>
"""


def inline(text):
    """Bold, Markdown links and plain URLs, with everything else escaped."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(
        r'(?<!href=")(https?://[^\s)<]+[^\s)<.,;:])',
        lambda m: f'<a href="{m.group(1)}">{m.group(1)}</a>',
        text,
    )
    return text


def markdown_to_html(source):
    """The small part of Markdown the legal texts use: headings, paragraphs
    (one line each; consecutive lines get a line break), bullet lists,
    tables and bold."""
    out = []
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        heading = re.match(r"(#{1,3}) (.*)", line)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(set(c) <= set("-: ") for c in cells):
                    rows.append(cells)
                i += 1
            head, *body = rows
            out.append('<div class="table"><table>')
            out.append(
                "<thead><tr>"
                + "".join(f"<th>{inline(c)}</th>" for c in head)
                + "</tr></thead><tbody>"
            )
            for r in body:
                out.append(
                    "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
                )
            out.append("</tbody></table></div>")
        elif line.startswith("- "):
            items = []
            while i < len(lines) and (
                lines[i].startswith("- ") or lines[i].startswith("  ")
            ):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            out.append(
                "<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>"
            )
        else:
            para = []
            while (
                i < len(lines)
                and lines[i].strip()
                and not lines[i].startswith(("#", "|", "- "))
            ):
                para.append(inline(lines[i].strip()))
                i += 1
            out.append("<p>" + "<br>\n".join(para) + "</p>")
    return "\n".join(out)


def public_part(source):
    """Everything before the first "---" line."""
    kept = []
    for line in source.splitlines():
        if line.strip() == "---":
            break
        kept.append(line)
    return "\n".join(kept).rstrip() + "\n"


def build_page(name):
    file_name, title = SOURCES[name]
    src = ROOT / "legal-src" / file_name
    src.parent.mkdir(exist_ok=True)
    if (APP_DOCS / file_name).exists():
        shutil.copyfile(APP_DOCS / file_name, src)
    source = public_part(src.read_text(encoding="utf-8"))
    target = ROOT / name / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(
        PAGE.format(title=title, body=markdown_to_html(source)),
        encoding="utf-8",
        newline="\n",
    )
    problems = []
    if "DRAFT" in source:
        problems.append(f"{file_name}: the DRAFT line is still there")
    left = sorted(set(re.findall(r"\[[A-Z][A-Z ]+\]", source)))
    if left:
        problems.append(f"{file_name}: still to fill in: {', '.join(left)}")
    return problems


def main():
    problems = []
    for name in SOURCES:
        problems += build_page(name)
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    left = sorted(set(re.findall(r"\[[A-Z][A-Z ]+\]", index)))
    if left:
        problems.append(f"index.html: still to fill in: {', '.join(left)}")
    print("Built privacy/index.html and terms/index.html.")
    if problems:
        for p in problems:
            print(f"  STOP   {p}")
        print("Fill these in (in ../odo/docs), run again, then push.")
        sys.exit(1)
    print("Ready to push.")


if __name__ == "__main__":
    main()
