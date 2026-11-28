"""Low-level readers for xlsx / csv / sqlite using only the standard library.

The xlsx reader is deliberately independent of openpyxl/pandas so the final
offline container needs no third-party packages.
"""
from __future__ import annotations

import csv
import sqlite3
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

ENCODINGS = ("utf-8-sig", "utf-8", "cp1258", "cp1252", "latin-1")


def read_csv(path: Path) -> list[list[str]]:
    for enc in ENCODINGS:
        try:
            with open(path, encoding=enc, newline="") as fh:
                return [list(r) for r in csv.reader(fh)]
        except UnicodeDecodeError:
            continue
    return []


def xlsx_sheets(path: Path):
    """Yield (sheet_name, rows) with rows as lists of strings.

    Handles shared strings, inline strings, and sparse cells. Dates are kept as
    the raw Excel serial so the date parser can apply the documented epoch.
    """
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        shared = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.iter(M + "si"):
                shared.append("".join(t.text or "" for t in si.iter(M + "t")))

        rels = {}
        rel_path = "xl/_rels/workbook.xml.rels"
        if rel_path in names:
            root = ET.fromstring(z.read(rel_path))
            for rel in root.iter(PR + "Relationship"):
                rels[rel.get("Id")] = rel.get("Target").lstrip("/")
        wb = ET.fromstring(z.read("xl/workbook.xml"))

        for sh in wb.iter(M + "sheet"):
            target = rels.get(sh.get(RID + "id"), "")
            if not target.startswith("xl/"):
                target = "xl/" + target
            if target not in names:
                yield sh.get("name"), []
                continue
            rows = []
            with z.open(target) as fh:
                for _event, row in ET.iterparse(fh, events=("end",)):
                    if row.tag != M + "row":
                        continue
                    vals = {}
                    for cell in row.iter(M + "c"):
                        letters = "".join(ch for ch in (cell.get("r") or "") if ch.isalpha())
                        if not letters:
                            continue
                        idx = 0
                        for ch in letters:
                            idx = idx * 26 + ord(ch.upper()) - 64
                        typ = cell.get("t")
                        v = cell.find(M + "v")
                        if typ == "s" and v is not None:
                            try:
                                val = shared[int(v.text)]
                            except (ValueError, IndexError):
                                val = ""
                        elif typ == "inlineStr":
                            val = "".join(t.text or "" for t in cell.iter(M + "t"))
                        elif typ == "str":
                            val = v.text if v is not None else ""
                        elif typ == "b":
                            val = "TRUE" if (v is not None and v.text == "1") else "FALSE"
                        else:
                            val = v.text if v is not None else ""
                        vals[idx - 1] = val
                    width = max(vals) + 1 if vals else 0
                    rows.append([vals.get(i, "") for i in range(width)])
                    row.clear()
            yield sh.get("name"), rows


def read_sqlite(path: Path):
    """Return list of (table_name, header, rows)."""
    out = []
    uri = "file:" + str(path).replace("\\", "/") + "?mode=ro&immutable=1"
    con = sqlite3.connect(uri, uri=True)
    try:
        tables = [r[0] for r in con.execute(
            "select name from sqlite_master where type='table' order by name")]
        for t in tables:
            cols = [r[1] for r in con.execute(f"pragma table_info('{t}')")]
            raw = con.execute(f"select * from [{t}]").fetchall()
            rows = [["" if x is None else str(x) for x in r] for r in raw]
            out.append((t, cols, rows))
    finally:
        con.close()
    return out


def load_files(store_dir: Path):
    """Yield (file_name, table_name, header, data_rows) for every table."""
    for path in sorted(store_dir.iterdir()):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        try:
            if ext == ".csv":
                rows = read_csv(path)
                yield path.name, "", rows, None
            elif ext == ".xlsx":
                for sheet, rows in xlsx_sheets(path):
                    yield path.name, sheet, rows, None
            elif ext in (".sqlite", ".db"):
                for table, cols, rows in read_sqlite(path):
                    yield path.name, table, [cols] + rows, None
        except Exception as exc:  # report, never silently skip
            yield path.name, "", [], f"{type(exc).__name__}: {exc}"
