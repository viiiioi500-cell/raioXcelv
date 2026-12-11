# -*- coding: utf-8 -*-
"""Agrega cobertura C0/C1 do qBittorrent a partir do gcov (GCC 16, JSON v2).

Para cada .gcda de src/ roda `gcov -j -t -b -c`, soma linhas e branches,
deduplicando por (arquivo, linha) e (arquivo, linha, indice-do-branch).
"""
import html
import json
import subprocess
from collections import defaultdict
from pathlib import Path

WORK = Path(r"C:/qbcov")
OBJDIR = WORK / "objcov"
OUT = WORK / "out"
GCOV = r"C:\msys64\ucrt64\bin\gcov.exe"
MARKER = "qBittorrent-release-5.3.1/"

OUT.mkdir(exist_ok=True)

lines = defaultdict(dict)     # arquivo -> linha -> maior contagem
branches = defaultdict(dict)  # arquivo -> (linha, idx) -> {"count", "throw"}
errors = []


def rel_source(gcno: Path):
    parts = list(gcno.relative_to(OBJDIR).parts)
    if "CMakeFiles" not in parts:
        return None
    i = parts.index("CMakeFiles")
    parts = parts[:i] + parts[i + 2:]
    parts[-1] = parts[-1][:-len(".gcno")]
    src = "/".join(parts)
    # inclui tambem os TU de teste: eles executam cabecalhos de src/
    return src if src.startswith(("src/", "test/")) else None


def normalize(path: str):
    path = path.replace("\\", "/")
    if MARKER in path:
        path = path.split(MARKER, 1)[1]
    else:
        # cabecalhos podem aparecer relativos ("../src/base/...") porque o
        # compilador os abriu por -I../src; normaliza para "src/..."
        idx = path.rfind("/src/")
        if idx >= 0:
            path = path[idx + 1:]
    return path if path.startswith("src/") else None


def run_gcov(obj: str, src: str):
    proc = subprocess.run(
        [GCOV, "-j", "-t", "-b", "-c", "-o", obj, src],
        cwd=str(WORK), capture_output=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        errors.append((src, proc.stderr.decode("utf-8", "replace").strip()[:200]))
        return None
    return json.loads(proc.stdout.decode("utf-8", "replace"))


def collect():
    # Todos os arquivos instrumentados (.gcno). Os que nao possuem .gcda
    # correspondente contam com 0% de cobertura (nunca executados).
    gcno_files = sorted(OBJDIR.rglob("*.gcno"))
    for gcno in gcno_files:
        src = rel_source(gcno)
        if not src:
            continue
        obj = str(gcno)[:-len(".gcno")] + ".obj"
        data = run_gcov(obj, src)
        if data is None:
            continue
        for entry in data["files"]:
            rel = normalize(entry["file"])
            if not rel or rel.startswith("test/"):
                continue
            for line in entry["lines"]:
                n = line["line_number"]
                lines[rel][n] = max(lines[rel].get(n, 0), line["count"])
                for idx, br in enumerate(line.get("branches") or []):
                    key = (n, idx)
                    prev = branches[rel].get(key)
                    if prev is None or br["count"] > prev["count"]:
                        branches[rel][key] = {
                            "count": br["count"],
                            "throw": br.get("throw", False),
                        }


def stats(names):
    lt = le = bt = be = bt_no_throw = be_no_throw = 0
    for name in names:
        for count in lines[name].values():
            lt += 1
            le += count > 0
        for br in branches[name].values():
            bt += 1
            be += br["count"] > 0
            if not br["throw"]:
                bt_no_throw += 1
                be_no_throw += br["count"] > 0
    return {
        "lines_total": lt, "lines_exec": le,
        "branches_total": bt, "branches_exec": be,
        "branches_total_no_throw": bt_no_throw, "branches_exec_no_throw": be_no_throw,
    }


def pct(part, total):
    return (100.0 * part / total) if total else 0.0


def main():
    collect()
    names = sorted(lines)

    official = [n for n in names if not n.startswith("src/base/3rdparty/")]
    thirdparty = [n for n in names if n.startswith("src/base/3rdparty/")]
    everything = names

    s_all = stats(everything)
    s_off = stats(official)
    s_3rd = stats(thirdparty)

    c0_all = pct(s_all["lines_exec"], s_all["lines_total"])
    c1_all = pct(s_all["branches_exec"], s_all["branches_total"])
    c1_all_nt = pct(s_all["branches_exec_no_throw"], s_all["branches_total_no_throw"])
    c0_off = pct(s_off["lines_exec"], s_off["lines_total"])
    c1_off = pct(s_off["branches_exec"], s_off["branches_total"])
    c1_off_nt = pct(s_off["branches_exec_no_throw"], s_off["branches_total_no_throw"])

    # ---------- resumo ----------
    summary = []
    summary.append("# Resumo de cobertura (gcov / GCC 16.2.0)\n")
    summary.append("## Todo o src/ (inclui src/base/3rdparty)\n")
    summary.append(f"C0 = {s_all['lines_exec']}/{s_all['lines_total']} = {c0_all:.2f}% linhas")
    summary.append(f"C1 = {s_all['branches_exec']}/{s_all['branches_total']} = {c1_all:.2f}% branches")
    summary.append(f"C1 (sem branches 'throw', estilo gcovr --exclude-unreachable-branches) = "
                   f"{s_all['branches_exec_no_throw']}/{s_all['branches_total_no_throw']} = {c1_all_nt:.2f}%")
    summary.append("")
    summary.append("## src/ sem src/base/3rdparty (codigo de producao do projeto)\n")
    summary.append(f"C0 = {s_off['lines_exec']}/{s_off['lines_total']} = {c0_off:.2f}% linhas")
    summary.append(f"C1 = {s_off['branches_exec']}/{s_off['branches_total']} = {c1_off:.2f}% branches")
    summary.append(f"C1 (sem branches 'throw') = "
                   f"{s_off['branches_exec_no_throw']}/{s_off['branches_total_no_throw']} = {c1_off_nt:.2f}%")
    summary.append("")
    summary.append("## src/base/3rdparty (dependencias embutidas, tratadas separadamente)\n")
    summary.append(f"C0 = {s_3rd['lines_exec']}/{s_3rd['lines_total']} = "
                   f"{pct(s_3rd['lines_exec'], s_3rd['lines_total']):.2f}% linhas")
    summary.append(f"C1 = {s_3rd['branches_exec']}/{s_3rd['branches_total']} = "
                   f"{pct(s_3rd['branches_exec'], s_3rd['branches_total']):.2f}% branches")
    summary.append("")
    if errors:
        summary.append(f"## Erros do gcov ({len(errors)})\n")
        for src, err in errors[:10]:
            summary.append(f"- {src}: {err}")
        summary.append("")
    summary.append(f"## Arquivos com dados de cobertura: {len(names)}\n")
    (OUT / "resumo.txt").write_text("\n".join(summary), encoding="utf-8")

    # ---------- csv por arquivo ----------
    rows = []
    for name in names:
        st = stats([name])
        rows.append({
            "arquivo": name,
            "linhas_total": st["lines_total"],
            "linhas_exec": st["lines_exec"],
            "c0": round(pct(st["lines_exec"], st["lines_total"]), 2),
            "branches_total": st["branches_total"],
            "branches_exec": st["branches_exec"],
            "c1": round(pct(st["branches_exec"], st["branches_total"]), 2),
            "c1_sem_throw": round(pct(st["branches_exec_no_throw"],
                                      st["branches_total_no_throw"]), 2),
        })
    rows.sort(key=lambda r: (r["linhas_total"] - r["linhas_exec"]), reverse=True)
    with (OUT / "por_arquivo.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = __import__("csv").DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    # ---------- csv por diretorio ----------
    dirs = defaultdict(list)
    for name in names:
        dirs[name.rsplit("/", 1)[0]].append(name)
    dir_rows = []
    for d, group in dirs.items():
        st = stats(group)
        dir_rows.append({
            "diretorio": d,
            "arquivos": len(group),
            "linhas_total": st["lines_total"],
            "linhas_exec": st["lines_exec"],
            "c0": round(pct(st["lines_exec"], st["lines_total"]), 2),
            "branches_total": st["branches_total"],
            "branches_exec": st["branches_exec"],
            "c1": round(pct(st["branches_exec"], st["branches_total"]), 2),
        })
    dir_rows.sort(key=lambda r: r["linhas_total"], reverse=True)
    import csv as _csv
    with (OUT / "por_diretorio.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = _csv.DictWriter(fh, fieldnames=list(dir_rows[0].keys()))
        writer.writeheader()
        writer.writerows(dir_rows)

    # ---------- SVG: resumo ----------
    def bar_chart(path, title, bars, width=760, bar_h=46, gap=18, max_value=100.0):
        height = 90 + len(bars) * (bar_h + gap)
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
               f'font-family="Segoe UI, Arial, sans-serif" font-size="14">']
        out.append(f'<text x="16" y="30" font-size="17" font-weight="bold">{html.escape(title)}</text>')
        scale = (width - 220) / max_value
        y = 60
        for label, value, total in bars:
            color = "#2e7d32" if value >= 60 else ("#f9a825" if value >= 30 else "#c62828")
            out.append(f'<text x="16" y="{y + bar_h * 0.68}" font-size="13">{html.escape(label)}</text>')
            out.append(f'<rect x="180" y="{y}" width="{width - 260}" height="{bar_h}" fill="#e8e8e8"/>')
            out.append(f'<rect x="180" y="{y}" width="{max(1, value * scale):.1f}" height="{bar_h}" fill="{color}"/>')
            out.append(f'<text x="{186 + value * scale:.1f}" y="{y + bar_h * 0.68}" font-size="13" '
                       f'fill="#222">{value:.2f}% {total}</text>')
            y += bar_h + gap
        out.append('</svg>')
        Path(path).write_text("\n".join(out), encoding="utf-8")

    bar_chart(
        OUT / "grafico-resumo.svg",
        "Cobertura da suite de testes (src/)",
        [
            ("C0 - comandos/linhas", c0_off, f"({s_off['lines_exec']}/{s_off['lines_total']})"),
            ("C1 - branches", c1_off, f"({s_off['branches_exec']}/{s_off['branches_total']})"),
            ("C1 - branches (sem throw)", c1_off_nt,
             f"({s_off['branches_exec_no_throw']}/{s_off['branches_total_no_throw']})"),
            ("C0 - com 3rdparty", c0_all, f"({s_all['lines_exec']}/{s_all['lines_total']})"),
            ("C1 - com 3rdparty", c1_all, f"({s_all['branches_exec']}/{s_all['branches_total']})"),
        ],
    )

    # ---------- SVG: maiores diretorios ----------
    top_dirs = [r for r in dir_rows if not r["diretorio"].startswith("src/base/3rdparty")][:12]
    bars = [(f"{r['diretorio']}  ({r['arquivos']})", r["c1"], f"({r['branches_exec']}/{r['branches_total']})")
            for r in top_dirs]
    bars.sort(key=lambda b: b[1])
    bar_chart(OUT / "grafico-pastas.svg",
              "C1 por diretorio (src/, sem 3rdparty)", bars)

    # ---------- anotado: piores arquivos ----------
    worst = rows[:8]
    ann = OUT / "anotados"
    ann.mkdir(exist_ok=True)
    for r in worst:
        name = r["arquivo"]
        obj = None
        for gcno in OBJDIR.rglob("*.gcno"):
            if rel_source(gcno) == name:
                obj = str(gcno)[:-len(".gcno")] + ".obj"
                break
        if not obj:
            continue
        subprocess.run([GCOV, "-b", "-c", "-o", obj, name], cwd=str(WORK), capture_output=True)
        gcov_file = WORK / (name.rsplit("/", 1)[-1] + ".gcov")
        if not gcov_file.exists():
            continue
        body = []
        for raw in gcov_file.read_text(encoding="utf-8", errors="replace").splitlines():
            if raw.startswith("branch"):
                body.append(f'<span class="br">{html.escape(raw)}</span>')
                continue
            parts = raw.split(":", 2)
            if len(parts) == 3:
                label, lineno, text = parts
                label_s = label.strip()
                if label_s in ("#####", "====="):
                    cls = "miss"
                elif label_s == "0":
                    cls = "zero"
                elif label_s in ("-", ""):
                    cls = "none"
                else:
                    cls = "hit"
                body.append(
                    f'<span class="{cls}">{html.escape(label.rjust(9))}:{html.escape(lineno.rjust(6))}:'
                    f'{html.escape(text)}</span>'
                )
            else:
                body.append(html.escape(raw))
        page = ("<!doctype html><meta charset='utf-8'><style>"
                "body{font:13px/1.35 Consolas,monospace;background:#fafafa;margin:16px}"
                ".hit{color:#1b5e20}.zero{color:#b71c1c}.miss{color:#b71c1c}.none{color:#888}"
                ".br{color:#6a1b9a;font-style:italic}"
                "h1{font:600 16px 'Segoe UI',Arial}</style>"
                f"<h1>{html.escape(name)} - C0 {r['c0']:.2f}% | C1 {r['c1']:.2f}%</h1>"
                "<pre>" + "\n".join(body) + "</pre>")
        (ann / (name.replace("/", "_") + ".html")).write_text(page, encoding="utf-8")
        gcov_file.unlink(missing_ok=True)

    # ---------- index html ----------
    def table(headers, data):
        out = ["<table><thead><tr>"]
        out += [f"<th>{html.escape(str(h))}</th>" for h in headers]
        out.append("</tr></thead><tbody>")
        for row in data:
            out.append("<tr>" + "".join(
                f"<td class='{'num' if isinstance(v, (int, float)) else ''}'>{html.escape(str(v))}</td>"
                for v in row) + "</tr>")
        out.append("</tbody></table>")
        return "".join(out)

    index = ["<!doctype html><meta charset='utf-8'><title>Cobertura qBittorrent 5.3.1</title>",
             "<style>body{font:14px/1.4 'Segoe UI',Arial;margin:24px;color:#222}"
             "table{border-collapse:collapse;margin:10px 0 22px}th,td{border:1px solid #ccc;"
             "padding:4px 8px;font-size:12px}th{background:#eee;text-align:left}"
             "td.num{text-align:right}code{background:#f2f2f2;padding:1px 4px}"
             "h1{font-size:20px}h2{font-size:16px;margin-top:28px}</style>",
             "<h1>Cobertura da suite de testes - qBittorrent 5.3.1</h1>",
             f"<p>gcov (GCC 16.2.0) + gcovr-style aggregation; C0 = "
             f"<b>{c0_off:.2f}%</b> ({s_off['lines_exec']}/{s_off['lines_total']}); "
             f"C1 = <b>{c1_off:.2f}%</b> ({s_off['branches_exec']}/{s_off['branches_total']}); "
             f"C1 sem throw = <b>{c1_off_nt:.2f}%</b>.</p>",
             "<h2>Resumo</h2><img src='grafico-resumo.svg' alt='resumo'/>",
             "<h2>C1 por diretorio</h2><img src='grafico-pastas.svg' alt='pastas'/>",
             "<h2>Arquivos</h2>",
             table(["arquivo", "C0 %", "linhas", "C1 %", "branches"],
                   [[r["arquivo"], f"{r['c0']:.2f}", f"{r['linhas_exec']}/{r['linhas_total']}",
                     f"{r['c1']:.2f}", f"{r['branches_exec']}/{r['branches_total']}"]
                    for r in rows]),
             "<h2>Diretorios</h2>",
             table(["diretorio", "arquivos", "C0 %", "C1 %"],
                   [[r["diretorio"], r["arquivos"], f"{r['c0']:.2f}", f"{r['c1']:.2f}"]
                    for r in dir_rows]),
             "<h2>Linhas nao executadas (piores arquivos)</h2><ul>"]
    for r in worst:
        page = r["arquivo"].replace("/", "_") + ".html"
        if (ann / page).exists():
            index.append(f"<li><a href='anotados/{page}'>{html.escape(r['arquivo'])}</a> "
                         f"(C0 {r['c0']:.2f}%)</li>")
    index.append("<h2>HTML gerado pelo próprio gcovr</h2>")
    index.append("<p>Relatórios por diretório: <a href='gcovr/index.html'>cobertura/gcovr/index.html</a>.</p>")
    index.append("</ul>")
    (OUT / "index.html").write_text("\n".join(index), encoding="utf-8")

    print("\n".join(summary))
    print(f"\nSaidas em: {OUT}")


if __name__ == "__main__":
    main()
