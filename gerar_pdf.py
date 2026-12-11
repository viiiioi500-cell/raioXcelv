#!/usr/bin/env python3
"""Converte RELATORIO-FINAL.md em HTML e imprime em PDF com o Chrome/Edge."""
import html
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "RELATORIO-FINAL.md")
HTML = ROOT / (SRC.stem + ".html")
PDF = ROOT / (SRC.stem + ".pdf")

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10.5pt; line-height: 1.45;
       color: #1f2933; }
h1 { font-size: 20pt; margin: 0 0 6pt; color: #102a43; border-bottom: 2pt solid #2e7d32;
     padding-bottom: 4pt; }
h2 { font-size: 14pt; margin: 16pt 0 6pt; color: #102a43; page-break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; color: #243b53; page-break-after: avoid; }
p { margin: 0 0 6pt; text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9.2pt; }
.tblwrap { page-break-inside: avoid; }
th { background: #e8f0ea; text-align: left; border: 0.6pt solid #9fb3a6; padding: 3pt 4pt; }
td { border: 0.6pt solid #c6d3cb; padding: 3pt 4pt; vertical-align: top; overflow-wrap: break-word; }
img { max-width: 100%; display: block; margin: 8pt auto 2pt; page-break-inside: avoid; }
.fig svg { width: 100%; height: auto; display: block; margin: 8pt 0 2pt; page-break-inside: avoid; }
figcaption, .cap { font-size: 9pt; color: #52606d; text-align: center; }
ul, ol { margin: 0 0 6pt 16pt; padding: 0; }
li { margin-bottom: 2pt; }
blockquote { margin: 6pt 0; padding: 5pt 8pt; background: #f5f7fa; border-left: 3pt solid #9fb3a6;
             font-size: 9.5pt; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9pt; background: #f0f4f8;
       padding: 0 2pt; }
pre { background: #f5f7fa; border: 0.6pt solid #d9e2ec; padding: 6pt; font-size: 8.8pt;
      white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
hr { border: 0; border-top: 0.6pt solid #d9e2ec; margin: 10pt 0; }
em { color: #52606d; }
"""


def inline(text: str) -> str:
    # \binom{n}{k} -> C(n, k)
    text = re.sub(r"\\binom\{(\d+)\}\{(\d+)\}", r"C(\1, \2)", text)
    # $C_0$ / $V(G)$ -> texto simples
    text = re.sub(r"\$([^$]+)\$", lambda m: m.group(1).replace("\\", "").replace("_", "").replace("{", "").replace("}", ""), text)
    text = text.replace("\\ge", "≥").replace("\\mu", "μ")
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)
    return text


def convert(md: str) -> str:
    out = []
    lines = md.splitlines()
    i = 0
    in_list = None
    while i < len(lines):
        line = lines[i]
        s = line.strip()

        if s.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(html.escape(lines[i]))
                i += 1
            out.append("<pre><code>" + "\n".join(block) + "</code></pre>")
            i += 1
            continue

        if in_list and not (s.startswith("- ") or s.startswith("* ") or re.match(r"^\d+\. ", s)):
            out.append(f"</{in_list}>")
            in_list = None

        if not s:
            i += 1
            continue

        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            head = rows[0]
            body = [r for r in rows[1:] if not re.match(r"^:?-{2,}:?$", r[0].replace(" ", ""))]
            t = ["<table><thead><tr>"]
            t += [f"<th>{inline(c)}</th>" for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            html_table = "".join(t)
            # Tabelas curtas ficam inteiras; as longas podem quebrar entre páginas.
            if len(body) <= 12:
                html_table = '<div class="tblwrap">' + html_table + "</div>"
            out.append(html_table)
            continue

        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue

        if s == "---":
            out.append("<hr/>")
            i += 1
            continue

        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if m:
            rel = m.group(2)
            if rel.lower().endswith(".svg"):
                svg = (ROOT / rel).read_text(encoding="utf-8")
                svg = svg.replace('width="820"', 'width="100%"').replace('width="820" height="560"', 'width="100%"')
                out.append(f'<div class="fig">{svg}</div>')
            else:
                out.append(f'<img src="{html.escape(rel)}" alt="{html.escape(m.group(1))}"/>')
            i += 1
            continue

        if s.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            out.append("<blockquote>" + inline(" ".join(buf)) + "</blockquote>")
            continue

        if s.startswith("- ") or (s.startswith("* ") and not s.startswith("**")):
            if in_list != "ul":
                out.append("<ul>")
                in_list = "ul"
            item = s[2:]
            i += 1
            while (i < len(lines) and lines[i].startswith("  ") and lines[i].strip()
                   and not lines[i].strip().startswith("- ")
                   and not lines[i].strip().startswith("* ")):
                item += " " + lines[i].strip()
                i += 1
            out.append(f"<li>{inline(item)}</li>")
            continue

        m = re.match(r"^\d+\.\s+(.*)$", s)
        if m:
            if in_list != "ol":
                out.append("<ol>")
                in_list = "ol"
            out.append(f"<li>{inline(m.group(1))}</li>")
            i += 1
            continue

        buf = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||- |\* |\d+\. |```|>|---)", lines[i].strip()) and not lines[i].strip().startswith("!["):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")

    if in_list:
        out.append(f"</{in_list}>")
    return "\n".join(out)


def main() -> int:
    body = convert(SRC.read_text(encoding="utf-8"))
    doc = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Raio-X do qBittorrent 5.3.1</title><style>{CSS}</style></head>
<body>{body}</body></html>"""
    HTML.write_text(doc, encoding="utf-8")

    browsers = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    exe = next((b for b in browsers if Path(b).exists()), None)
    if not exe:
        print("Navegador não encontrado; HTML gerado em", HTML)
        return 1
    cmd = [exe, "--headless", "--disable-gpu", "--no-sandbox",
           "--allow-file-access-from-files", "--no-pdf-header-footer",
           f"--print-to-pdf={PDF}", HTML.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not PDF.exists():
        print("Falha ao gerar PDF:", r.stderr[-800:])
        return 1
    print(f"PDF gerado: {PDF} ({PDF.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
