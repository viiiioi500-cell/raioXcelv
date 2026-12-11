#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Variante de LCOM do livro-texto da disciplina.

LCOM = P (pares de metodos que nao usam nenhum atributo em comum), sem
subtrair Q. Construtores, destrutor e operadores continuam fora; getters e
setters de um unico atributo tambem ficam fora, como manda o livro.

Reaproveita o parser de metricas/analisar_metricas.py e imprime uma tabela
com P, Q, LCOM do livro e LCOM1 de Chidamber & Kemerer (max(0, P - Q)).
"""

import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "am", os.path.join(ROOT, "metricas", "analisar_metricas.py"))
am = importlib.util.module_from_spec(spec)
spec.loader.exec_module(am)

GETTER = re.compile(r"^return\s+m_[A-Za-z0-9_]+\s*;$")
SETTER = re.compile(r"^m_[A-Za-z0-9_]+\s*=\s*[^;]+;$")
ACCESSOR = re.compile(r"^(get|set|is|has)[A-Z0-9_]")


def is_accessor(name, body):
    flat = " ".join(body.split())
    if GETTER.match(flat) or SETTER.match(flat):
        return True
    return bool(ACCESSOR.match(name)) and flat.count(";") <= 1


def pairs(method_sets):
    p = q = 0
    for i in range(len(method_sets)):
        for j in range(i + 1, len(method_sets)):
            if method_sets[i] & method_sets[j]:
                q += 1
            else:
                p += 1
    return p, q


def run(entry):
    label, simple, _category, header_path, sources = entry
    header = am.strip_comments(am.read_text(header_path))
    _bases, body, rest = am.extract_class(header, simple)
    stmts, inline_methods = am.split_body(body)
    attrs = []
    for stmt in stmts:
        for part in am.split_top_level(stmt):
            attribute = am.parse_attribute(part)
            if attribute and not attribute["static"]:
                attrs.append(attribute)

    bodies = {}
    statics = set()
    for decl in (stmt for stmt in stmts if "(" in stmt):
        signature = am.parse_signature(decl)
        if signature is None:
            continue
        bodies.setdefault(signature["name"], [])
        if signature["static"]:
            statics.add(signature["name"])
    for decl, inline_body in inline_methods:
        signature = am.parse_signature(decl)
        if signature is None:
            continue
        bodies.setdefault(signature["name"], []).append(inline_body)
    external = am.find_bodies(rest, simple)
    for source in sources:
        external = am.merge_bodies(
            external, am.find_bodies(am.strip_comments(am.read_text(source)), simple))
    for name, found in external.items():
        bodies.setdefault(name, []).extend(found)

    sets, accessors, removed = [], [], []
    for name, found in bodies.items():
        joined = "\n".join(found)
        if not joined or name == simple or name == "~" + simple:
            continue
        if name.startswith("operator") or name in statics:
            continue
        used = {a["name"] for a in attrs
                if re.search(r"\b" + re.escape(a["name"]) + r"\b", joined)}
        if is_accessor(name, found[0]):
            accessors.append(name)
            continue
        if not used:
            removed.append(name)
        sets.append(used)

    p, q = pairs(sets)
    return {
        "classe": label,
        "metodos": len(sets),
        "acessores": len(accessors),
        "sem_atributo": len(removed),
        "P": p,
        "Q": q,
        "lcom_livro": p,
        "lcom1": max(0, p - q),
    }


def main():
    rows = [run(entry) for entry in am.CLASSES]
    print("| Classe | m | Acessores fora | Sem atributo | P | Q | LCOM (livro) | LCOM1 |")
    print("| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in rows:
        print(f"| {r['classe']} | {r['metodos']} | {r['acessores']} | "
              f"{r['sem_atributo']} | {r['P']} | {r['Q']} | **{r['lcom_livro']}** | "
              f"{r['lcom1']} |")
    print()
    print("soma P =", sum(r["P"] for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
