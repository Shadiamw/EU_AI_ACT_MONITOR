"""Build docs/models/exports/phase6_models.pdf from the Phase 6 model documents and diagrams.

The documents are converted with a small Markdown subset (headings, paragraphs, lists, tables,
block quotes, fenced code, images, links, bold and inline code), which is all the Phase 6 model
files use, so no package beyond the standard library is needed. An appendix repeats every
diagram on a page of its own, at full page width. Chromium prints the page to PDF:

    python3 docs/models/build_pdf.py            # CHROME names the binary, default `chromium`

Run by docs/models/build_exports.sh after the diagrams are rendered.
"""

from __future__ import annotations

import html
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MODELS = Path(__file__).resolve().parent
OUTPUT = MODELS / "exports" / "phase6_models.pdf"
DOCUMENTS = (
    "phase6_models.md",
    "phase6_context_model.md",
    "phase6_architecture_model.md",
    "phase6_deployment_model.md",
    "phase6_interface_model.md",
    "phase6_data_model.md",
    "phase6_behaviour_models.md",
    "phase6_invariants_and_examples.md",
    "phase6_security_model.md",
    "phase6_monitoring_model.md",
)
STYLE = """
@page { size: A4 landscape; margin: 12mm; }
body { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 9pt; line-height: 1.35; }
h1 { font-size: 16pt; page-break-before: always; margin-top: 0; }
h1.first { page-break-before: avoid; }
h2 { font-size: 12.5pt; margin-top: 14pt; }
h3 { font-size: 10.5pt; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; page-break-inside: auto; }
tr { page-break-inside: avoid; }
th, td { border: 1px solid #999; padding: 2pt 4pt; vertical-align: top; text-align: left; }
th { background: #eef; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8pt; background: #f4f4f4; }
pre { background: #f4f4f4; padding: 4pt; white-space: pre-wrap; font-size: 8pt; }
blockquote { border-left: 3px solid #999; margin: 4pt 0; padding-left: 8pt; color: #333; }
img { max-width: 100%; max-height: 165mm; display: block; margin: 6pt auto; }
.diagram { page-break-before: always; text-align: center; }
.diagram img { max-height: 170mm; }
"""


def inline(text: str) -> str:
    """Inline Markdown to HTML: code spans first, so nothing inside them is touched."""
    parts = re.split(r"(`[^`]*`)", text)
    out: list[str] = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
            continue
        part = html.escape(part, quote=False)
        part = re.sub(
            r"!\[([^\]]*)\]\(([^)]+)\)",
            lambda m: f'<img alt="{m.group(1)}" src="{m.group(2)}">',
            part,
        )
        part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', part)
        part = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", part)
        out.append(part)
    return "".join(out)


def _cells(line: str) -> list[str]:
    cells = line.replace("\\|", "\0").strip().strip("|").split("|")
    return [cell.strip().replace("\0", "|") for cell in cells]


def convert(markdown: str, *, first: bool) -> str:
    lines = markdown.splitlines()
    out: list[str] = []
    paragraph: list[str] = []
    list_stack: list[int] = []
    i = 0

    def flush() -> None:
        if paragraph:
            out.append(f"<p>{inline(' '.join(paragraph))}</p>")
            paragraph.clear()

    def close_lists(indent: int = -1) -> None:
        while list_stack and list_stack[-1] > indent:
            list_stack.pop()
            out.append("</li></ul>")

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            flush()
            close_lists()
            block: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            out.append(f"<pre>{html.escape(chr(10).join(block))}</pre>")
            i += 1
            continue
        heading = re.match(r"^(#{1,4}) (.*)$", line)
        if heading:
            flush()
            close_lists()
            level = len(heading.group(1))
            css = ' class="first"' if level == 1 and first else ""
            out.append(f"<h{level}{css}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue
        if stripped.startswith("|"):
            flush()
            close_lists()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            body = [row for row in rows[1:] if not all(set(c) <= set("-: ") for c in row)]
            head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            cells = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in body
            )
            out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{cells}</tbody></table>")
            continue
        if stripped.startswith(">"):
            flush()
            close_lists()
            quoted = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quoted.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{inline(' '.join(quoted))}</blockquote>")
            continue
        item = re.match(r"^(\s*)(?:[-*]|\d+\.) (.*)$", line)
        if item:
            flush()
            indent = len(item.group(1))
            if not list_stack or indent > list_stack[-1]:
                list_stack.append(indent)
                out.append("<ul><li>")
            else:
                close_lists(indent)
                out.append("</li><li>")
            out.append(inline(item.group(2)))
            i += 1
            continue
        if not stripped:
            flush()
            if list_stack and i + 1 < len(lines) and re.match(r"^\s*(?:[-*]|\d+\.) ", lines[i + 1]):
                i += 1
                continue
            close_lists()
            i += 1
            continue
        if list_stack and line.startswith(" "):
            out.append(" " + inline(stripped))
        else:
            close_lists()
            paragraph.append(stripped)
        i += 1
    flush()
    close_lists()
    return "\n".join(out)


def build() -> int:
    sections = [
        convert((MODELS / name).read_text(encoding="utf-8"), first=index == 0)
        for index, name in enumerate(DOCUMENTS)
    ]
    diagrams = sorted(MODELS.glob("phase6_*.png")) + [MODELS / "model3-timeline-phase4-source.png"]
    appendix = ["<h1>Appendix: every diagram at full page width</h1>"]
    for path in diagrams:
        appendix.append(
            f'<div class="diagram"><h3>{html.escape(path.stem)} (source {path.stem}.mmd)</h3>'
            f'<img src="{path.name}"></div>'
        )
    document = (
        f'<!DOCTYPE html><html><head><meta charset="utf-8"><base href="{MODELS.as_uri()}/">'
        f"<title>Phase 6 final models</title><style>{STYLE}</style></head><body>"
        + "\n".join(sections)
        + "\n".join(appendix)
        + "</body></html>"
    )
    OUTPUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "phase6_models.html"
        page.write_text(document, encoding="utf-8")
        chrome = os.environ.get("CHROME", "chromium")
        subprocess.run(
            [
                chrome,
                "--headless",
                "--no-sandbox",
                "--disable-gpu",
                "--allow-file-access-from-files",
                "--no-pdf-header-footer",
                f"--print-to-pdf={OUTPUT}",
                page.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    print(
        f"wrote {OUTPUT.relative_to(MODELS.parents[1])}: {len(DOCUMENTS)} documents, "
        f"{len(diagrams)} diagrams"
    )
    return 0


if __name__ == "__main__":
    sys.exit(build())
