#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 4 - LCOM, CBO e complexidade ciclomatica (qBittorrent 5.3.1).

Calcula, para uma amostra de classes de producao:

  LCOM  - variante LCOM1 de Chidamber & Kemerer (1991):
          P = pares de metodos sem atributo em comum
          Q = pares de metodos com ao menos um atributo em comum
          LCOM1 = max(0, P - Q)
          complementos rotulados a parte: LCOM2 (Chidamber & Kemerer 1994)
          e LCOM4 (componentes conexos, Hitz & Montazeri).

  CBO   - Chidamber & Kemerer: numero de classes distintas das quais a
          classe depende (classes base, tipos de atributos, tipos de
          parametros/retorno, tipos de variaveis locais e chamadas
          qualificadas Classe::metodo).  Includes NAO contam.

  V(G)  - complexidade ciclomatica na convencao da disciplina:
          V(G) = D + 1, com D = if, for, while, case, catch e ?:.

Uso:  python metricas/analisar_metricas.py
Saidas em metricas/: resultados.json, lcom.csv, cbo.csv,
complexidade.csv, resumo_complexidade.csv, resumo.txt, *.svg
"""

import csv
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "metricas")

# (classe qualificada, nome simples, categoria, cabecalho, fontes .cpp)
CLASSES = [
    ("BitTorrent::TorrentDescriptor", "TorrentDescriptor", "Gerenciamento de torrents",
     "src/base/bittorrent/torrentdescriptor.h", ["src/base/bittorrent/torrentdescriptor.cpp"]),
    ("BitTorrent::TorrentInfo", "TorrentInfo", "Gerenciamento de torrents",
     "src/base/bittorrent/torrentinfo.h", ["src/base/bittorrent/torrentinfo.cpp"]),
    ("Preferences", "Preferences", "Configuracoes",
     "src/base/preferences.h", ["src/base/preferences.cpp"]),
    ("SettingsStorage", "SettingsStorage", "Configuracoes",
     "src/base/settingsstorage.h", ["src/base/settingsstorage.cpp"]),
    ("Application", "Application", "Configuracoes",
     "src/app/application.h", ["src/app/application.cpp"]),
    ("TransferListModel", "TransferListModel", "Interface",
     "src/gui/transferlistmodel.h", ["src/gui/transferlistmodel.cpp"]),
    ("MainWindow", "MainWindow", "Interface",
     "src/gui/mainwindow.h", ["src/gui/mainwindow.cpp"]),
    ("TorrentsController", "TorrentsController", "Comunicacao/integracao",
     "src/webui/api/torrentscontroller.h", ["src/webui/api/torrentscontroller.cpp"]),
    ("Net::DownloadManager", "DownloadManager", "Comunicacao/integracao",
     "src/base/net/downloadmanager.h", ["src/base/net/downloadmanager.cpp"]),
]

PRIMITIVES = {
    "void", "bool", "char", "wchar_t", "char8_t", "char16_t", "char32_t",
    "short", "int", "long", "float", "double", "signed", "unsigned", "auto",
    "size_t", "ssize_t", "ptrdiff_t", "intptr_t", "uintptr_t", "nullptr_t",
    "uint", "ulong", "ushort", "uchar", "qint64", "quint64", "qint32",
    "quint32", "qint16", "quint16", "qint8", "quint8", "nullptr", "true",
    "false", "const", "constexpr", "mutable", "static", "inline", "virtual",
    "explicit", "friend", "typename", "template", "class", "struct", "enum",
    "union", "namespace", "using", "typedef", "operator", "return", "new",
    "delete", "default", "noexcept", "override", "final", "volatile",
    "register", "extern", "this", "if", "else", "for", "while", "do",
    "switch", "case", "break", "continue", "goto", "try", "catch", "throw",
    "public", "private", "protected", "slots", "signals", "const_cast",
    "static_cast", "dynamic_cast", "reinterpret_cast", "decltype", "alignof",
    "sizeof", "and", "or", "not", "std", "boost", "lt",
}

EXT_PREFIXES = {"std", "boost", "lt", "nonstd"}
TEMPLATE_PARAMS = set()

ACCESS_STRIP = re.compile(
    r"\b(public|protected|private|signals|public\s+slots|private\s+slots|"
    r"protected\s+slots)\s*:")
MACRO_STRIP = re.compile(
    r"\bQ_(OBJECT|GADGET|DISABLE_COPY_MOVE|DISABLE_COPY|DISABLE_MOVE|PROPERTY|"
    r"ENUM_NS|ENUM|FLAG|DECLARE_METATYPE|DECLARE_FLAGS|"
    r"DECLARE_OPERATORS_FOR_FLAGS|INVOKABLE)\b\s*(\((?:[^()]|\([^()]*\))*\))?")
TYPE_TOKEN_RE = re.compile(r"[A-Za-z_]\w*(?:::?[A-Za-z_]\w*)*")
STATIC_CALL_RE = re.compile(r"\b([A-Z]\w*(?:::[A-Z]\w*)*)::[a-z_]\w*\s*\(")
LOCAL_RE = re.compile(
    r"(?:^|[;{}(,])\s*(?:const\s+|static\s+|constexpr\s+|mutable\s+)*"
    r"(?P<type>(?:[A-Za-z_]\w*::)*[A-Z]\w*(?:\s*<[^;{}()]*>)?)"
    r"[\s*&]+(?:const\s+)?"
    r"(?P<name>[a-zA-Z_]\w*)\s*(?:=|;|\{|\(|,|\[)",
    re.M)
IF_RE = re.compile(r"\bif\b\s*(?:constexpr\s*)?\(")
FOR_RE = re.compile(r"\bfor\s*\(")
WHILE_RE = re.compile(r"\bwhile\s*\(")
CASE_RE = re.compile(r"\bcase\s+")
CATCH_RE = re.compile(r"\bcatch\s*\(")
TERNARY_RE = re.compile(r"(?<![?!])\?(?![?:])")


# --------------------------------------------------------------------------
# leitura / limpeza
# --------------------------------------------------------------------------
def read_text(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding="utf-8") as handle:
        return handle.read()


def strip_comments(code):
    """Troca comentarios e conteudo de literais por espacos (mantem offsets)."""
    out = list(code)
    i, n = 0, len(code)
    while i < n:
        if code.startswith("//", i):
            j = code.find("\n", i)
            j = n if j == -1 else j
            for k in range(i, j):
                out[k] = " "
            i = j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2)
            j = n if j == -1 else j + 2
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        elif code[i] in "\"'":
            quote = code[i]
            j = i + 1
            while j < n:
                if code[j] == "\\":
                    j += 2
                    continue
                if code[j] == quote:
                    j += 1
                    break
                j += 1
            for k in range(i + 1, min(j, n) - 1):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def match_brace(text, start):
    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return i
    return len(text) - 1


def split_top_level(text, sep=","):
    parts, buf = [], []
    depth_angle = depth_paren = depth_brack = 0
    for ch in text:
        if ch == "<":
            depth_angle += 1
        elif ch == ">":
            depth_angle = max(0, depth_angle - 1)
        elif ch == "(":
            depth_paren += 1
        elif ch == ")":
            depth_paren = max(0, depth_paren - 1)
        elif ch == "[":
            depth_brack += 1
        elif ch == "]":
            depth_brack = max(0, depth_brack - 1)
        if (ch == sep and depth_angle == 0 and depth_paren == 0
                and depth_brack == 0):
            parts.append("".join(buf))
            buf = []
            continue
        buf.append(ch)
    parts.append("".join(buf))
    return [p.strip() for p in parts if p.strip()]


# --------------------------------------------------------------------------
# extracao da classe
# --------------------------------------------------------------------------
def extract_class(text, simple):
    pattern = re.compile(r"\b(?:class|struct)\s+" + re.escape(simple)
                         + r"\b([^;{]*)\{", re.S)
    match = None
    for candidate in pattern.finditer(text):
        match = candidate
        break
    if match is None:
        raise SystemExit("classe nao encontrada: " + simple)
    start = match.end() - 1
    end = match_brace(text, start)
    bases = []
    header = match.group(1)
    if ":" in header:
        header = header.split(":", 1)[1]
        for base in split_top_level(header):
            base = re.sub(r"\b(public|protected|private|virtual)\b", " ", base)
            bases.append(base.strip())
    body = text[start + 1:end]
    rest = text[:match.start()] + "\n" + text[end + 1:]
    return bases, body, rest


def split_body(body):
    body = re.sub(r"(?m)^\s*#.*$", " ", body)
    body = ACCESS_STRIP.sub(" ", body)
    body = MACRO_STRIP.sub(" ", body)
    stmts, methods = [], []
    buf = []
    i, n = 0, len(body)
    paren = 0
    while i < n:
        ch = body[i]
        if ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        if paren == 0 and ch == "{":
            decl = "".join(buf).strip()
            end = match_brace(body, i)
            if "(" in decl:
                methods.append((decl, body[i + 1:end]))
            buf = []
            i = end + 1
            continue
        if paren == 0 and ch == ";":
            decl = "".join(buf).strip()
            if decl:
                stmts.append(decl)
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        stmts.append(tail)
    return stmts, methods


def parse_signature(decl):
    flat = " ".join(re.sub(r"\btemplate\s*<[^;()]*?>", " ", decl).split())
    paren = flat.find("(")
    if paren == -1:
        return None
    head = flat[:paren]
    match = re.search(r"(~?[A-Za-z_]\w*|operator\s*[^\s(]+)\s*$", head)
    if match is None:
        return None
    name = re.sub(r"\s+", "", match.group(1))
    is_static = bool(re.search(r"\bstatic\b", head[:match.start()]))
    ret = head[:match.start()]
    ret = re.sub(r"\b(virtual|inline|static|explicit|friend|constexpr|extern)\b",
                 " ", ret)
    ret = " ".join(ret.split())
    depth, i, end = 0, paren, -1
    while i < len(flat):
        if flat[i] == "(":
            depth += 1
        elif flat[i] == ")":
            depth -= 1
            if depth == 0:
                end = i
                break
        i += 1
    params_text = flat[paren + 1:end] if end != -1 else ""
    params = []
    for param in split_top_level(params_text):
        if param in ("void",):
            continue
        param = re.sub(r"=[^,]*$", "", param).strip()
        if param:
            params.append(param)
    return {"name": name, "return": ret or None, "params": params,
            "static": is_static}


def parse_attribute(decl):
    flat = " ".join(decl.split())
    if re.match(r"^(using|typedef|friend|static_assert|enum|struct|class|"
                r"public|private|protected|template)\b", flat):
        return None
    if "(" in flat:
        return None
    static = bool(re.search(r"\b(static|constexpr)\b", flat))
    core = re.sub(r"=[^=]*$", " ", flat)
    core = re.sub(r"\{[^{}]*\}\s*$", " ", core)
    core = re.sub(r"\[[^\]]*\]", "", core)
    ids = list(re.finditer(r"[A-Za-z_]\w*", core))
    if not ids:
        return None
    name = ids[-1].group(0)
    type_expr = core[:ids[-1].start()].strip()
    if not type_expr or name in PRIMITIVES:
        return None
    return {"name": name, "type": type_expr, "static": static}


BODY_PATTERN = lambda simple: re.compile(
    r"\b" + re.escape(simple) + r"::(~?\w+|operator\s*\S+?)\s*\(")


def find_bodies(text, simple):
    found = {}
    for match in BODY_PATTERN(simple).finditer(text):
        name = re.sub(r"\s+", "", match.group(1))
        i, depth = match.end() - 1, 0
        while i < len(text):
            if text[i] == "(":
                depth += 1
            elif text[i] == ")":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        j, body = i + 1, None
        while j < len(text):
            ch = text[j]
            if ch == "{":
                body = text[j + 1:match_brace(text, j)]
                break
            if ch == ";":
                break
            j += 1
        if body is not None:
            found.setdefault(name, []).append(body)
    return found


# --------------------------------------------------------------------------
# nomes de classes do projeto / namespaces (para o CBO)
# --------------------------------------------------------------------------
def scan_project_symbols():
    project, namespaces = set(), set()
    class_re = re.compile(r"\b(?:class|struct)\s+([A-Za-z_]\w*)\s*(?:final\s*)?"
                          r"(?::[^;{]*)?\{")
    ns_re = re.compile(r"\bnamespace\s+([A-Za-z_]\w*)\s*(?:::\s*([A-Za-z_]\w*))?\s*\{")
    for base, _, files in os.walk(os.path.join(ROOT, "src")):
        for filename in files:
            if not filename.endswith((".h", ".hpp")):
                continue
            try:
                text = strip_comments(read_text(os.path.relpath(
                    os.path.join(base, filename), ROOT)))
            except OSError:
                continue
            for match in class_re.finditer(text):
                project.add(match.group(1))
            for match in re.finditer(r"\busing\s+([A-Z]\w*)\s*=", text):
                project.add(match.group(1))
            for match in re.finditer(r"\btypedef\b[^;]*?\b([A-Z]\w*)\s*;", text):
                project.add(match.group(1))
            for match in ns_re.finditer(text):
                namespaces.add(match.group(1))
                if match.group(2):
                    namespaces.add(match.group(2))
            for match in re.finditer(r"\btemplate\s*<([^<>]*)>", text):
                for param in match.group(1).split(","):
                    tokens = re.findall(r"[A-Za-z_]\w*", param)
                    if tokens:
                        TEMPLATE_PARAMS.add(tokens[-1])
    return project, namespaces


def is_class_like(part):
    return len(part) > 1 and part[0].isupper() and not part.isupper()


def type_names(expr, project, namespaces, exclude):
    names = set()
    if not expr:
        return names
    for match in TYPE_TOKEN_RE.finditer(expr):
        token = match.group(0)
        parts = token.split("::")
        for index, part in enumerate(parts):
            if (part in PRIMITIVES or part in namespaces or part in exclude
                    or part in TEMPLATE_PARAMS):
                continue
            if part in project:
                names.add(part)
            elif is_class_like(part):
                names.add(part)
            elif index > 0 and parts[0] in EXT_PREFIXES and not part.isupper():
                names.add(part)
    return names


# --------------------------------------------------------------------------
# metricas
# --------------------------------------------------------------------------
def lcom_values(methods, attrs):
    total = len(methods)
    attr_names = [a["name"] for a in attrs]
    used_sets = [set(method["attrs"]) for method in methods]
    attr_count = len(attr_names)
    pairs_p = pairs_q = 0
    for i in range(total):
        for j in range(i + 1, total):
            if used_sets[i] & used_sets[j]:
                pairs_q += 1
            else:
                pairs_p += 1
    lcom1 = max(0, pairs_p - pairs_q)
    lcom2 = None
    if total and attr_count:
        mu = [sum(1 for used in used_sets if attr in used)
              for attr in attr_names]
        lcom2 = 1 - (sum(mu) / (total * attr_count))
    parent = list(range(total))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for i in range(total):
        for j in range(i + 1, total):
            shares_attr = bool(used_sets[i] & used_sets[j])
            calls = (methods[j]["name"] in methods[i]["calls"]
                     or methods[i]["name"] in methods[j]["calls"])
            if shares_attr or calls:
                parent[find(i)] = find(j)
    components = {}
    for index in range(total):
        components.setdefault(find(index), []).append(index)
    sizes = sorted((len(group) for group in components.values()), reverse=True)
    return {
        "metodos": total,
        "atributos": attr_count,
        "P": pairs_p,
        "Q": pairs_q,
        "LCOM1": lcom1,
        "LCOM2": lcom2,
        "LCOM4": len(components),
        "maior_componente": sizes[0] if sizes else 0,
    }


def complexity_values(body):
    decisions = {
        "if": len(IF_RE.findall(body)),
        "for": len(FOR_RE.findall(body)),
        "while": len(WHILE_RE.findall(body)),
        "case": len(CASE_RE.findall(body)),
        "catch": len(CATCH_RE.findall(body)),
        "ternario": len(TERNARY_RE.findall(body)),
    }
    total = sum(decisions.values())
    return 1 + total, decisions


def lizard_functions(paths):
    result = {}
    for path in paths:
        full = os.path.join(ROOT, path)
        try:
            output = subprocess.run(
                [sys.executable, "-m", "lizard", full, "-l", "cpp", "--csv"],
                check=True, capture_output=True, text=True).stdout
        except subprocess.CalledProcessError:
            continue
        for row in csv.reader(output.splitlines()):
            if len(row) < 5:
                continue
            try:
                ccn = int(row[1])
            except ValueError:
                continue
            function = row[7]
            result.setdefault(function, []).append(ccn)
    return result


def analyze(entry, project, namespaces):
    label, simple, category, header_path, sources = entry
    header = strip_comments(read_text(header_path))
    bases, body, rest = extract_class(header, simple)
    stmts, inline_methods = split_body(body)
    attributes = []
    for stmt in stmts:
        for part in split_top_level(stmt):
            attribute = parse_attribute(part)
            if attribute:
                attributes.append(attribute)
    methods = {}
    method_order = []
    for decl in (stmt for stmt in stmts if "(" in stmt):
        signature = parse_signature(decl)
        if signature is None:
            continue
        methods[signature["name"]] = {"params": signature["params"],
                                      "return": signature["return"],
                                      "static": signature["static"],
                                      "bodies": []}
        method_order.append(signature["name"])
    for decl, inline_body in inline_methods:
        signature = parse_signature(decl)
        if signature is None:
            continue
        if signature["name"] not in methods:
            methods[signature["name"]] = {"params": signature["params"],
                                          "return": signature["return"],
                                          "static": signature["static"],
                                          "bodies": []}
            method_order.append(signature["name"])
        methods[signature["name"]]["bodies"].append(inline_body)
    for decl in (stmt for stmt in stmts if "(" in stmt):
        signature = parse_signature(decl)
        if signature is None:
            continue
        methods[signature["name"]]["params"] = signature["params"]
        methods[signature["name"]]["return"] = signature["return"]
    external_bodies = find_bodies(rest, simple)
    for source in sources:
        external_bodies = merge_bodies(external_bodies,
                                       find_bodies(strip_comments(read_text(source)), simple))
    for name, bodies in external_bodies.items():
        if name not in methods:
            methods[name] = {"params": [], "return": None, "static": False,
                             "bodies": []}
            method_order.append(name)
        methods[name]["bodies"].extend(bodies)

    instance_attrs = [a for a in attributes if not a["static"]]
    analyzed = []
    for name in dict.fromkeys(method_order):
        record = methods[name]
        joined = "\n".join(record["bodies"])
        if not joined or name in (simple, "~" + simple) or name.startswith("operator"):
            continue
        used = {a["name"] for a in instance_attrs
                if re.search(r"\b" + re.escape(a["name"]) + r"\b", joined)}
        calls = {other for other in methods
                 if re.search(r"\b" + re.escape(other) + r"\s*\(", joined)}
        value, decisions = complexity_values(joined)
        analyzed.append({"name": name, "attrs": sorted(used),
                         "calls": sorted(calls), "V": value,
                         "static": record["static"],
                         "linhas": joined.count("\n") + 1,
                         "decisoes": decisions})
    lcom_methods = [m for m in analyzed if not m["static"]]
    lcom = lcom_values(lcom_methods, instance_attrs)
    lcom["metodos_total"] = len(analyzed)
    lcom["estaticos"] = sorted(m["name"] for m in analyzed if m["static"])

    project_deps, external_deps = set(), set()

    def add(expr, excluded):
        for name in type_names(expr, project, namespaces, excluded):
            if name == simple:
                continue
            if name in project:
                project_deps.add(name)
            else:
                external_deps.add(name)

    excluded = {a["name"] for a in attributes} | set(methods)
    for base in bases:
        add(base, excluded)
    for attribute in attributes:
        add(attribute["type"], excluded)
    for record in methods.values():
        if record["return"]:
            add(record["return"], excluded)
        for param in record["params"]:
            add(param, excluded)
    for record in analyzed:
        body_text = "\n".join(methods[record["name"]]["bodies"])
        for match in LOCAL_RE.finditer(body_text):
            add(match.group("type"), excluded)
        for match in STATIC_CALL_RE.finditer(body_text):
            add(match.group(1), excluded)

    lizard = lizard_functions([header_path] + sources)
    comparison = []
    grouped = {}
    for record in analyzed:
        grouped.setdefault(record["name"], []).append(record)
    for name, records in grouped.items():
        own = sum(record["V"] for record in records)
        tool_values = lizard.get(name)
        if tool_values is None:
            for function, values in lizard.items():
                if function.endswith("::" + name):
                    tool_values = values
                    break
        tool_sum = sum(tool_values) if tool_values else None
        comparison.append({"name": name, "V_curso": own,
                            "lizard": tool_sum, "soma_decisoes": own - len(records)})

    return {
        "classe": label,
        "simple": simple,
        "categoria": category,
        "cabecalho": header_path,
        "fontes": sources,
        "bases": bases,
        "linhas_cabecalho": len(read_text(header_path).splitlines()),
        "atributos": [{"nome": a["name"], "tipo": a["type"]}
                      for a in instance_attrs],
        "atributos_estaticos": [a["name"] for a in attributes if a["static"]],
        "metodos_nao_analisados": [name for name in method_order
                                    if name not in {r["name"] for r in analyzed}],
        "lcom": lcom,
        "metodos": analyzed,
        "cbo": {"projeto": sorted(project_deps),
                "externas": sorted(external_deps)},
        "comparacao_lizard": comparison,
    }


def merge_bodies(first, second):
    result = dict(first)
    for name, bodies in second.items():
        result.setdefault(name, []).extend(bodies)
    return result


# --------------------------------------------------------------------------
# relatorios
# --------------------------------------------------------------------------
def write_csv(path, header, rows):
    with open(os.path.join(OUT, path), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def fmt_percent(value):
    return "n/d" if value is None else f"{100 * value:.2f}%"


def bar_svg(title, items, path, color, width=760):
    rows = len(items)
    height = 70 + 26 * rows
    max_value = max((value for _, value in items), default=1) or 1
    bars = []
    for index, (label, value) in enumerate(items):
        y = 50 + 26 * index
        bar = 420 * value / max_value
        text = f"{value:.2f}" if isinstance(value, float) else str(value)
        bars.append(f'<text x="240" y="{y + 13}" text-anchor="end" '
                    f'font-family="Segoe UI, Arial" font-size="12">{label}</text>')
        bars.append(f'<rect x="250" y="{y}" width="{bar:.1f}" height="18" '
                    f'fill="{color}" rx="2"/>')
        bars.append(f'<text x="{258 + bar:.1f}" y="{y + 13}" '
                    f'font-family="Segoe UI, Arial" font-size="12">{text}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" '
           f'height="{height}" viewBox="0 0 {width} {height}">\n'
           f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
           f'<text x="20" y="28" font-family="Segoe UI, Arial" font-size="16" '
           f'font-weight="bold">{title}</text>\n' + "\n".join(bars) + "\n</svg>\n")
    with open(os.path.join(OUT, path), "w", encoding="utf-8") as handle:
        handle.write(svg)


def main():
    os.makedirs(OUT, exist_ok=True)
    project, namespaces = scan_project_symbols()
    results = []
    for entry in CLASSES:
        print("analisando", entry[0], "...")
        results.append(analyze(entry, project, namespaces))
    with open(os.path.join(OUT, "resultados.json"), "w", encoding="utf-8") as handle:
        json.dump({"classes": results,
                   "classes_do_projeto": len(project),
                   "namespaces": len(namespaces)}, handle, ensure_ascii=False,
                  indent=1)

    write_csv("lcom.csv",
              ["classe", "categoria", "metodos", "metodos_total", "atributos",
               "P", "Q", "LCOM1", "LCOM2", "LCOM4", "maior_componente"],
              [[r["classe"], r["categoria"], r["lcom"]["metodos"],
                r["lcom"]["metodos_total"], r["lcom"]["atributos"],
                r["lcom"]["P"], r["lcom"]["Q"],
                r["lcom"]["LCOM1"], fmt_percent(r["lcom"]["LCOM2"]),
                r["lcom"]["LCOM4"], r["lcom"]["maior_componente"]]
               for r in results])
    write_csv("cbo.csv", ["classe", "CBO_projeto", "CBO_total", "projeto", "externas"],
              [[r["classe"], len(r["cbo"]["projeto"]),
                len(r["cbo"]["projeto"]) + len(r["cbo"]["externas"]),
                "; ".join(r["cbo"]["projeto"]), "; ".join(r["cbo"]["externas"])]
               for r in results])
    complexity_rows = []
    summary_rows = []
    for r in results:
        methods = r["metodos"]
        total = sum(m["V"] for m in methods)
        lizard_total = sum(m["lizard"] for m in r["comparacao_lizard"]
                           if m["lizard"]) if r["comparacao_lizard"] else 0
        maximum = max(methods, key=lambda m: m["V"]) if methods else None
        summary_rows.append([r["classe"], len(methods), total,
                             f"{total / len(methods):.2f}" if methods else "0",
                             maximum["V"] if maximum else 0,
                             maximum["name"] if maximum else "",
                             lizard_total])
        for method in methods:
            lizard = next((c["lizard"] for c in r["comparacao_lizard"]
                           if c["name"] == method["name"]), None)
            complexity_rows.append([r["classe"], method["name"], method["V"],
                                    "" if lizard is None else lizard,
                                    method["linhas"]])
    write_csv("complexidade.csv",
              ["classe", "metodo", "V_curso", "lizard", "linhas"], complexity_rows)
    write_csv("resumo_complexidade.csv",
              ["classe", "metodos", "total_V", "media_V", "max_V", "metodo_max",
               "total_lizard"], summary_rows)

    lines = []
    for r in results:
        lines.append(f'{r["classe"]}: LCOM1={r["lcom"]["LCOM1"]} '
                     f'(P={r["lcom"]["P"]}, Q={r["lcom"]["Q"]}, '
                     f'm={r["lcom"]["metodos"]}, a={r["lcom"]["atributos"]}, '
                     f'LCOM2={fmt_percent(r["lcom"]["LCOM2"])}, '
                     f'LCOM4={r["lcom"]["LCOM4"]}); '
                     f'CBO={len(r["cbo"]["projeto"])} projeto + '
                     f'{len(r["cbo"]["externas"])} externas; '
                     f'metodos com corpo={len(r["metodos"])}; '
                     f'nao analisados={len(r["metodos_nao_analisados"])}')
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "resumo.txt"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text)
    bar_svg("LCOM1 (quanto menor, mais coesa)",
            [(r["simple"], r["lcom"]["LCOM1"]) for r in results],
            "grafico-lcom.svg", "#2f6fb5")
    bar_svg("CBO (classes das quais depende)",
            [(r["simple"], len(r["cbo"]["projeto"]) + len(r["cbo"]["externas"]))
             for r in results], "grafico-cbo.svg", "#c47f2a")
    bar_svg("Complexidade ciclomatica media por classe",
            [(r["simple"], round(sum(m["V"] for m in r["metodos"])
                                 / max(1, len(r["metodos"])), 2))
             for r in results], "grafico-complexidade.svg", "#3f8f5a")
    print("ok:", len(results), "classes")


if __name__ == "__main__":
    main()
