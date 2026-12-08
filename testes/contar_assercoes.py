#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Etapa 5 - contagem de assercoes dos 20 metodos de teste analisados.

Le cada metodo de teste selecionado, remove comentarios e literais e conta
as macros de assercao do Qt Test:

  QCOMPARE, QCOMPARE_EQ/NE/LT/LE/GT/GE, QVERIFY, QVERIFY2,
  QVERIFY_THROWS_EXCEPTION, QEXPECT_FAIL

Conta tambem `static_assert` (verificacao em tempo de compilacao), detecta
lacos (`for`/`while`) no corpo do metodo e conta as linhas de dados
(`QTest::newRow`) do provedor `_data` correspondente.

Uso:  python testes/contar_assercoes.py
Saida: testes/assercoes.csv (e resumo no terminal)
"""

import csv
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "testes")

# (arquivo, classe, metodo) - 20 metodos em 16 arquivos
SELECTED = [
    ("test/testalgorithm.cpp", "TestAlgorithm", "testHasMappedType"),
    ("test/testbittorrentpeeraddress.cpp", "TestBittorrentPeerAddress", "testParse"),
    ("test/testbittorrentpeeraddress.cpp", "TestBittorrentPeerAddress", "testOperatorLessThan"),
    ("test/testbittorrenttorrentdescriptor.cpp", "TestBittorrentTorrentDescriptor",
     "testParseMagnetFiltersUnsupportedTrackers"),
    ("test/testbittorrenttrackerentry.cpp", "TestBittorrentTrackerEntry",
     "testParseTrackerEntries"),
    ("test/testconceptsexplicitlyconvertibleto.cpp", "TestExplicitlyConvertibleTo",
     "testExplicitlyConvertibleTo"),
    ("test/testconceptsstringable.cpp", "TestConceptsStringable", "testStringable"),
    ("test/testglobal.cpp", "TestGlobal", "testAsConst"),
    ("test/testhttprequestparser.cpp", "TestHttpRequestParser", "testQueryParameters"),
    ("test/testorderedset.cpp", "TestOrderedSet", "testRemove"),
    ("test/testpath.cpp", "TestPath", "testIsValid"),
    ("test/testutilsbytearray.cpp", "TestUtilsByteArray", "testSplitToViews"),
    ("test/testutilsbytearray.cpp", "TestUtilsByteArray", "testUnquote"),
    ("test/testutilscompare.cpp", "TestUtilsCompare", "testNaturalCompareCaseInsensitive"),
    ("test/testutilsdict.cpp", "TestUtilsDict", "testDictTake"),
    ("test/testutilsfs.cpp", "TestUtilsFs", "testToValidFileName"),
    ("test/testutilsgzip.cpp", "TestUtilsGzip", "testDecompress"),
    ("test/testutilsio.cpp", "TestUtilsIO", "testReadFile"),
    ("test/testutilsmisc.cpp", "TestUtilsMisc", "testfriendlyUnitCompact"),
    ("test/testutilsnet.cpp", "TestUtilsNet", "testResolveForwardedClientAddress"),
]

ASSERTIONS = [
    "QCOMPARE_GE", "QCOMPARE_GT", "QCOMPARE_LE", "QCOMPARE_LT", "QCOMPARE_NE",
    "QCOMPARE_EQ", "QCOMPARE", "QVERIFY_THROWS_EXCEPTION", "QVERIFY2", "QVERIFY",
    "QEXPECT_FAIL",
]


def read_text(rel_path):
    with open(os.path.join(ROOT, rel_path), encoding="utf-8") as handle:
        return handle.read()


def strip_comments(code):
    """Troca comentarios e conteudo de literais por espacos."""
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
        elif code[i] == '"':
            j = i + 1
            while j < n:
                if code[j] == "\\":
                    j += 2
                    continue
                if code[j] == '"':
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


def slot_body(text, method):
    match = re.search(r"\bvoid\s+" + re.escape(method) + r"\s*\(", text)
    if match is None:
        return None
    i, depth = match.end() - 1, 0
    while i < len(text):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                break
        i += 1
    j = text.find("{", i)
    if j == -1:
        return None
    return text[j + 1:match_brace(text, j)]


def count_macros(body):
    counts = {}
    for macro in ASSERTIONS:
        found = len(re.findall(r"\b" + macro + r"\s*\(", body))
        if found:
            counts[macro] = found
    return counts


def helper_function(code, body):
    """Funcao auxiliar chamada pelo slot que contem assercoes."""
    for name in dict.fromkeys(re.findall(r"\b([a-zA-Z_]\w*)\s*\(", body)):
        helper = slot_body(code, name)
        if helper is None:
            continue
        found = count_macros(helper)
        if found:
            return name, sum(found.values()), found
    return None, 0, {}


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    total_code = 0
    total_static = 0
    for path, cls, method in SELECTED:
        code = strip_comments(read_text(path))
        body = slot_body(code, method)
        if body is None:
            print("NAO ENCONTRADO:", path, method)
            continue
        counts = count_macros(body)
        assertions = sum(counts.values())
        static_asserts = len(re.findall(r"\bstatic_assert\s*\(", body))
        loops = len(re.findall(r"\b(for|while)\s*\(", body))
        data_match = slot_body(code, method + "_data")
        provider = strip_comments(data_match) if data_match else ""
        new_row_calls = len(re.findall(r"\bnewRow\s*\(", provider))
        add_row_calls = len(re.findall(r"\baddRow\s*\(", provider))
        data_rows = add_row_calls or new_row_calls
        helper, helper_asserts, helper_counts = (None, 0, {})
        if assertions == 0:
            helper, helper_asserts, helper_counts = helper_function(code, body)
        cases = len(re.findall(r"(?m)^\s*\{u\"", code)) if helper else 0
        total_code += assertions + (helper_asserts if helper else 0)
        total_static += static_asserts
        rows.append([path, cls, method, assertions, static_asserts, loops,
                     data_rows, helper or "", helper_asserts, cases,
                     " ".join(f"{k}+{v}" for k, v in counts.items())])

    with open(os.path.join(OUT, "assercoes.csv"), "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["arquivo", "classe", "metodo", "assercoes_runtime",
                         "static_assert", "lacos", "linhas_de_dados", "auxiliar",
                         "assercoes_auxiliar", "casos", "macros"])
        writer.writerows(rows)

    for row in rows:
        extra = f" auxiliar={row[7]}({row[8]}x{row[9]})" if row[7] else ""
        print(f"{row[2]:45s} assercoes={row[3]:3d} static_assert={row[4]:2d} "
              f"lacos={row[5]} linhas_dados={row[6]:2d}{extra}")
    print(f"\nmetodos={len(rows)} assercoes_runtime={total_code} "
          f"static_assert={total_static}")


if __name__ == "__main__":
    main()
