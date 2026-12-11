# -*- coding: utf-8 -*-
"""Cobertura por funcao e por arquivo (C0/C1) do qBittorrent 5.3.1.

Le o JSON do `gcov -j` e agrupa linhas e branches pela faixa de linhas de cada
funcao, para apoiar a escolha do alvo e a comparacao antes/depois da Etapa 7.

Uso:
    python testes/cobertura_por_funcao.py src/base/utils/misc.cpp \
        build-cov/src/base/CMakeFiles/qbt_base.dir/utils/misc.cpp.obj \
        --csv testes/cobertura_funcoes_antes_misc.csv \
        --file-csv testes/cobertura_arquivo_antes_misc.csv
"""
import argparse
import csv
import json
import subprocess
from pathlib import Path

GCOV = r"C:\msys64\ucrt64\bin\gcov.exe"
ROOT = Path(r"Q:/")


def gcov_json(src_rel: str, obj_rel: str) -> dict:
    proc = subprocess.run(
        [GCOV, "-j", "-t", "-b", "-c", "-o", str(ROOT / obj_rel), src_rel],
        cwd=str(ROOT), capture_output=True,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise SystemExit(f"gcov falhou: {proc.stderr.decode('utf-8', 'replace')[:400]}")
    return json.loads(proc.stdout.decode("utf-8", "replace"))


def target_entry(data: dict, src_rel: str) -> dict:
    normalized = src_rel.replace("/", "\\")
    entries = [f for f in data["files"] if f["file"].replace("/", "\\").endswith(normalized)]
    if not entries:
        raise SystemExit(f"{src_rel} nao apareceu no JSON do gcov")
    return entries[0]


def per_function(entry: dict) -> list[dict]:
    lines = {line["line_number"]: line for line in entry["lines"]}
    rows = []
    for fn in sorted(entry["functions"], key=lambda item: item["start_line"]):
        own_lines = [line for number, line in lines.items()
                     if fn["start_line"] <= number <= fn["end_line"]]
        covered_lines = sum(1 for line in own_lines if line["count"] > 0)
        branches = [branch for line in own_lines for branch in line.get("branches", [])]
        covered_branches = sum(1 for branch in branches if branch["count"] > 0)

        rows.append({
            "funcao": fn["demangled_name"] or fn["name"],
            "linha_inicial": fn["start_line"],
            "linha_final": fn["end_line"],
            "execucoes": fn["execution_count"],
            "linhas_cobertas": covered_lines,
            "linhas_total": len(own_lines),
            "linhas_pct": round(100.0 * covered_lines / len(own_lines), 2) if own_lines else None,
            "branches_cobertos": covered_branches,
            "branches_total": len(branches),
            "branches_pct": round(100.0 * covered_branches / len(branches), 2) if branches else None,
        })

    return rows


def file_summary(entry: dict) -> dict:
    # Deduplica por (linha) e (linha, indice-do-branch), mantendo a maior
    # contagem -- mesmo criterio usado no relatorio da Etapa 3.
    lines = {}
    for line in entry["lines"]:
        number = line["line_number"]
        lines[number] = max(lines.get(number, 0), line["count"])

    branches = {}
    for line in entry["lines"]:
        for index, branch in enumerate(line.get("branches", [])):
            key = (line["line_number"], index)
            branches[key] = max(branches.get(key, 0), branch["count"])

    covered_lines = sum(1 for count in lines.values() if count > 0)
    covered_branches = sum(1 for count in branches.values() if count > 0)
    return {
        "arquivo": entry["file"],
        "linhas_cobertas": covered_lines,
        "linhas_total": len(lines),
        "linhas_pct": round(100.0 * covered_lines / len(lines), 2) if lines else None,
        "branches_cobertos": covered_branches,
        "branches_total": len(branches),
        "branches_pct": round(100.0 * covered_branches / len(branches), 2) if branches else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("src", help="caminho relativo do .cpp (ex.: src/base/utils/misc.cpp)")
    parser.add_argument("obj", help="caminho do .obj no build instrumentado")
    parser.add_argument("--csv", help="grava a tabela por funcao nesse CSV")
    parser.add_argument("--file-csv", help="grava o resumo do arquivo nesse CSV")
    args = parser.parse_args()

    entry = target_entry(gcov_json(args.src, args.obj), args.src)
    rows = per_function(entry)
    rows.sort(key=lambda row: (row["linhas_pct"] is None, row["linhas_pct"] or 0, row["funcao"]))

    summary = file_summary(entry)
    print(f"{summary['arquivo']}: C0 {summary['linhas_cobertas']}/{summary['linhas_total']} "
          f"({summary['linhas_pct']}%) | C1 {summary['branches_cobertos']}/"
          f"{summary['branches_total']} ({summary['branches_pct']}%)")

    print(f"\n{'funcao':55} {'linhas':>12} {'branches':>12} {'exec':>5}")
    for row in rows:
        print(f"{row['funcao'][:55]:55} "
              f"{str(row['linhas_cobertas']) + '/' + str(row['linhas_total']):>12} "
              f"{str(row['branches_cobertos']) + '/' + str(row['branches_total']):>12} "
              f"{row['execucoes']:>5}")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"CSV: {args.csv}")

    if args.file_csv:
        with open(args.file_csv, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(summary.keys()))
            writer.writeheader()
            writer.writerow(summary)
        print(f"CSV: {args.file_csv}")


if __name__ == "__main__":
    main()
