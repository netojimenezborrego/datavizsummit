#!/usr/bin/env python3
"""Build the AcmeSeguros semantic model (TMDL) from the synthetic dataset.

    python scripts/build_model.py

Writes datavizsummit/bueno/AcmeSeguros.SemanticModel/ and tests/expected.json.
The data is embedded and compressed inside Power Query (the same pattern as
"Enter data"), so the model needs no gateway and no credentials. Only the
Tokens table reads from the Lakehouse.
"""
import base64
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.path.join(ROOT, "datavizsummit", "bueno", "AcmeSeguros.SemanticModel")
DEF = os.path.join(MODEL_DIR, "definition")
TOKENS_TMDL = os.path.join(ROOT, "design-system", "out", "acme", "tokens_measures.tmdl")

# Fabric trial workspace / lakehouse that hold Tokens.xlsx
WORKSPACE_ID = "6a214ec1-6251-49ca-b372-202f54fa0979"
LAKEHOUSE_ID = "378fb4ca-94a9-443e-bb84-5f713128ef8d"


# ---------------------------------------------------------------- data ----
def generate_csvs(tmp):
    subprocess.run([sys.executable, os.path.join(ROOT, "data", "generate_dataset.py"), "--out", tmp],
                   check=True, stdout=subprocess.DEVNULL)


def read_rows(path, casts):
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        header = next(r)
        rows = []
        for row in r:
            rows.append([None if v == "" else c(v) for v, c in zip(row, casts)])
    return header, rows


def embed(rows):
    """Raw DEFLATE + base64, readable by Binary.Decompress(..., Compression.Deflate)."""
    raw = json.dumps(rows, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    return base64.b64encode(co.compress(raw) + co.flush()).decode("ascii")


def m_table(header, rows, types):
    cols = ", ".join('"%s"' % h for h in header)
    typed = ", ".join('{"%s", %s}' % (h, t) for h, t in zip(header, types))
    return (
        "\t\t\t\tlet\n"
        '\t\t\t\t    Origen = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("%s", BinaryEncoding.Base64), Compression.Deflate)), {%s}),\n'
        '\t\t\t\t    Tipos = Table.TransformColumnTypes(Origen, {%s}, "en-US")\n'
        "\t\t\t\tin\n"
        "\t\t\t\t    Tipos\n"
    ) % (embed(rows), cols, typed)


# ---------------------------------------------------------------- TMDL ----
def col(name, dtype, fmt=None, hidden=False, summarize="none", sourcecol=None, sort_by=None,
        key=False, label=False, desc=None):
    out = []
    if desc:
        out.append("\t/// %s" % desc)
    out.append("\tcolumn %s" % q(name))
    out.append("\t\tdataType: %s" % dtype)
    if key:
        out.append("\t\tisKey")
    if hidden:
        out.append("\t\tisHidden")
    if label:
        out.append("\t\tisDefaultLabel")
    if fmt:
        out.append("\t\tformatString: %s" % fmt)
    out.append("\t\tsummarizeBy: %s" % summarize)
    out.append("\t\tsourceColumn: %s" % (sourcecol or name))
    if sort_by:
        out.append("\t\tsortByColumn: %s" % q(sort_by))
    return "\n".join(out) + "\n"


def q(name):
    return "'%s'" % name.replace("'", "''") if any(c in name for c in " %()-/&") else name


def measure(name, expr, fmt, folder, desc):
    return (
        "\t/// %s\n\tmeasure %s = %s\n\t\tformatString: %s\n\t\tdisplayFolder: %s\n"
        % (desc, q(name), expr, fmt, folder)
    )


def table_file(name, desc, body, partition, data_category=None):
    head = "/// %s\ntable %s\n" % (desc, q(name))
    if data_category:
        head += "\tdataCategory: %s\n" % data_category
    return head + "\n" + body + "\n" + partition


def partition(name, m_expr):
    return "\tpartition %s = m\n\t\tmode: import\n\t\tsource =\n%s" % (q(name), m_expr)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def build_tokens_table():
    src = open(TOKENS_TMDL, encoding="utf-8").read().split("\n")
    meas, started = [], False
    for line in src:
        if line.strip().startswith("ref table"):
            started = True
            continue
        if started and line.startswith("\t"):
            meas.append(line[1:])  # one level up: from script layout to table-file layout
    measures = "\n".join(meas).strip("\n") + "\n"
    cols = "".join(col(n, "string", sourcecol=n, desc=d) for n, d in [
        ("token_id", "Identifier of the design token, for example accent.100."),
        ("category", "Token family: accent, neutral, text, surface and so on."),
        ("value", "Token value: a hex colour or a size."),
        ("tier", "Seed, Derived or Exception."),
    ])
    m = (
        "\t\t\t\tlet\n"
        '\t\t\t\t    Origen = AzureStorage.DataLake("https://onelake.dfs.fabric.microsoft.com/" & WorkspaceId & "/" & LakehouseId & "/Files", [HierarchicalNavigation = false]),\n'
        '\t\t\t\t    Archivo = Table.SelectRows(Origen, each [Name] = "Tokens.xlsx"){0}[Content],\n'
        '\t\t\t\t    Libro = Excel.Workbook(Archivo, true, true),\n'
        '\t\t\t\t    Hoja = Libro{[Item = "Tokens_Import", Kind = "Sheet"]}[Data],\n'
        '\t\t\t\t    Tipos = Table.TransformColumnTypes(Hoja, {{"token_id", type text}, {"category", type text}, {"value", type text}, {"tier", type text}})\n'
        "\t\t\t\tin\n"
        "\t\t\t\t    Tipos\n"
    )
    return table_file(
        "Tokens",
        "Design tokens of the Acme Seguros design system, read from Tokens.xlsx in the lakehouse. One row per token.",
        measures + "\n" + cols,
        partition("Tokens", m),
    )


def main():
    if os.path.isdir(MODEL_DIR):
        shutil.rmtree(MODEL_DIR)
    tmp = tempfile.mkdtemp()
    generate_csvs(tmp)
    I, S, F = int, str, float

    # --- dimensions
    h, dd = read_rows(os.path.join(tmp, "DimDate.csv"), [I, S, I, S, I, S])
    h = h + ["MonthStart"]
    dd = [r + [r[1][:8] + "01"] for r in dd]
    h2, dp = read_rows(os.path.join(tmp, "DimProduct.csv"), [I, S, S])
    h3, dr = read_rows(os.path.join(tmp, "DimRegion.csv"), [I, S])
    h4, dc = read_rows(os.path.join(tmp, "DimChannel.csv"), [I, S])
    hf, ff = read_rows(os.path.join(tmp, "FactClaim.csv"), [I, I, I, I, I, S, F, F, I])

    tables = {}
    tables["DimDate"] = table_file(
        "DimDate",
        "Calendar at daily grain, one row per date from 2024-01-01 to 2025-12-31.",
        col("DateKey", "int64", hidden=True, fmt="0", desc="Date as yyyymmdd. Key used by FactClaim.")
        + "\n" + col("Date", "dateTime", fmt="dd/mm/yyyy", key=True)
        + "\n" + col("Year", "int64", fmt="0")
        + "\n" + col("Quarter", "string")
        + "\n" + col("MonthNumber", "int64", hidden=True, fmt="0", desc="Month 1 to 12. Sorts Month.")
        + "\n" + col("Month", "string", sort_by="MonthNumber")
        + "\n" + col("MonthStart", "dateTime", fmt="mmm yyyy", desc="First day of the month. Axis for monthly trends."),
        partition("DimDate", m_table(h, dd, ["Int64.Type", "type date", "Int64.Type", "type text", "Int64.Type", "type text", "type date"])),
        data_category="Time",
    )
    tables["DimProduct"] = table_file(
        "DimProduct", "One row per insurance product.",
        col("ProductKey", "int64", hidden=True, fmt="0") + "\n" + col("ProductLine", "string", desc="Line of business: Auto, Hogar, Salud, Vida or Comercio.")
        + "\n" + col("ProductName", "string", label=True),
        partition("DimProduct", m_table(h2, dp, ["Int64.Type", "type text", "type text"])))
    tables["DimRegion"] = table_file(
        "DimRegion", "One row per sales region.",
        col("RegionKey", "int64", hidden=True, fmt="0") + "\n" + col("Region", "string", label=True),
        partition("DimRegion", m_table(h3, dr, ["Int64.Type", "type text"])))
    tables["DimChannel"] = table_file(
        "DimChannel", "One row per distribution channel.",
        col("ChannelKey", "int64", hidden=True, fmt="0") + "\n" + col("Channel", "string", label=True),
        partition("DimChannel", m_table(h4, dc, ["Int64.Type", "type text"])))

    # --- fact
    tables["FactClaim"] = table_file(
        "FactClaim", "Insurance claims. One row is one claim; 50,000 synthetic claims over 2024-2025.",
        col("ClaimID", "int64", hidden=True, fmt="0", desc="Claim identifier.")
        + "\n" + col("DateKey", "int64", hidden=True, fmt="0", desc="Claim date as yyyymmdd.")
        + "\n" + col("ProductKey", "int64", hidden=True, fmt="0")
        + "\n" + col("RegionKey", "int64", hidden=True, fmt="0")
        + "\n" + col("ChannelKey", "int64", hidden=True, fmt="0")
        + "\n" + col("Status", "string", desc="Pagado, Abierto or Rechazado.")
        + "\n" + col("ClaimedAmount", "decimal", hidden=True, fmt="#,##0.00", summarize="sum", desc="Amount claimed. Use the Importe reclamado measure.")
        + "\n" + col("PaidAmount", "decimal", hidden=True, fmt="#,##0.00", summarize="sum", desc="Amount paid; 0 unless the claim is Pagado. Use the Importe pagado measure.")
        + "\n" + col("DaysToClose", "int64", hidden=True, fmt="0", summarize="none", desc="Days from claim to close. Blank while the claim is Abierto."),
        partition("FactClaim", m_table(hf, ff, ["Int64.Type", "Int64.Type", "Int64.Type", "Int64.Type", "Int64.Type", "type text", "Currency.Type", "Currency.Type", "Int64.Type"])))

    # --- measures
    M = []
    f = "'FactClaim'"
    M.append(measure("Siniestros", "COUNTROWS ( %s )" % f, "#,##0", "Volumen", "Number of claims. One claim is one row of FactClaim."))
    M.append(measure("Siniestros pagados", "CALCULATE ( [Siniestros], %s[Status] = \"Pagado\" )" % f, "#,##0", "Volumen", "Claims whose status is Pagado."))
    M.append(measure("Siniestros rechazados", "CALCULATE ( [Siniestros], %s[Status] = \"Rechazado\" )" % f, "#,##0", "Volumen", "Claims whose status is Rechazado."))
    M.append(measure("Siniestros abiertos", "CALCULATE ( [Siniestros], %s[Status] = \"Abierto\" )" % f, "#,##0", "Volumen", "Claims still Abierto."))
    M.append(measure("Importe reclamado", "SUM ( %s[ClaimedAmount] )" % f, "#,##0", "Importes", "Sum of the amount claimed, whatever the status."))
    M.append(measure("Importe pagado", "SUM ( %s[PaidAmount] )" % f, "#,##0", "Importes", "Sum of the amount paid. Only Pagado claims carry an amount."))
    M.append(measure("% Cobertura", "DIVIDE ( [Importe pagado], [Importe reclamado] )", "0.0%", "Importes", "Paid amount over claimed amount. Includes open and rejected claims in the denominator by design."))
    M.append(measure("% Pagado", "DIVIDE ( [Siniestros pagados], [Siniestros] )", "0.0%", "Ratios", "Share of claims that are Pagado, by number of claims."))
    M.append(measure("% Rechazado", "DIVIDE ( [Siniestros rechazados], [Siniestros] )", "0.0%", "Ratios", "Share of claims that are Rechazado, by number of claims."))
    M.append(measure("% Abierto", "DIVIDE ( [Siniestros abiertos], [Siniestros] )", "0.0%", "Ratios", "Share of claims still Abierto, by number of claims."))
    M.append(measure("Días medios de cierre", "AVERAGE ( %s[DaysToClose] )" % f, "0.0", "Tiempos", "Average days to close. Open claims have no value and are left out."))
    M.append(measure("Días medios de cierre (pagados)", "CALCULATE ( [Días medios de cierre], %s[Status] = \"Pagado\" )" % f, "0.0", "Tiempos", "Average days to close for claims that ended Pagado."))
    ref = "SELECTEDVALUE ( DimDate[Year], CALCULATE ( MAX ( DimDate[Year] ), ALLSELECTED ( DimDate ) ) )"
    M.append(measure("Año de referencia", ref, "0", "Comparativa", "Year selected in the slicer; with no selection, the latest year in the data."))
    M.append(measure("Siniestros año actual",
        "VAR y = [Año de referencia] RETURN CALCULATE ( [Siniestros], REMOVEFILTERS ( DimDate[Year] ), DimDate[Year] = y )",
        "#,##0", "Comparativa", "Claims in the reference year, keeping the month on the axis."))
    M.append(measure("Siniestros año anterior",
        "VAR y = [Año de referencia] RETURN CALCULATE ( [Siniestros], REMOVEFILTERS ( DimDate[Year] ), DimDate[Year] = y - 1 )",
        "#,##0", "Comparativa", "Claims in the year before the reference year, same month."))
    M.append(measure("Var. % vs año anterior",
        "DIVIDE ( [Siniestros año actual] - [Siniestros año anterior], [Siniestros año anterior] )",
        "+0.0%;-0.0%;0.0%", "Comparativa", "Change in claims against the previous year. Blank when there is no previous year."))
    tables["Medidas"] = table_file(
        "Medidas", "Measures of the claims model. It holds no data.",
        "\n".join(M) + "\n" + col("Columna", "int64", hidden=True, fmt="0", desc="Placeholder column so the table can exist."),
        partition("Medidas", "\t\t\t\tlet\n\t\t\t\t    Origen = #table(type table [Columna = Int64.Type], {{1}})\n\t\t\t\tin\n\t\t\t\t    Origen\n"))
    tables["Tokens"] = build_tokens_table()

    for name, text in tables.items():
        write(os.path.join(DEF, "tables", name + ".tmdl"), text)

    write(os.path.join(DEF, "database.tmdl"), "database AcmeSeguros\n\tcompatibilityLevel: 1702\n")
    write(os.path.join(DEF, "model.tmdl"),
          "model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\n"
          + "".join("ref table %s\n" % q(n) for n in ["FactClaim", "DimDate", "DimProduct", "DimRegion", "DimChannel", "Medidas", "Tokens"]))
    write(os.path.join(DEF, "expressions.tmdl"),
          "/// Fabric workspace that holds the lakehouse with Tokens.xlsx.\n"
          'expression WorkspaceId = "%s" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n\n'
          "/// Lakehouse that holds Tokens.xlsx in its Files folder.\n"
          'expression LakehouseId = "%s" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n' % (WORKSPACE_ID, LAKEHOUSE_ID))
    rels = ""
    for dim, key in [("DimDate", "DateKey"), ("DimProduct", "ProductKey"), ("DimRegion", "RegionKey"), ("DimChannel", "ChannelKey")]:
        rels += "relationship 'FactClaim to %s'\n\tfromColumn: FactClaim.%s\n\ttoColumn: %s.%s\n\n" % (dim, key, dim, key)
    write(os.path.join(DEF, "relationships.tmdl"), rels.rstrip("\n") + "\n")

    write(os.path.join(MODEL_DIR, "definition.pbism"),
          json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                      "version": "4.2", "settings": {"qnaEnabled": True}}, indent=2) + "\n")
    write(os.path.join(MODEL_DIR, ".platform"),
          json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                      "metadata": {"type": "SemanticModel", "displayName": "AcmeSeguros"},
                      "config": {"version": "2.0", "logicalId": str(uuid.uuid5(uuid.NAMESPACE_URL, "datavizsummit/AcmeSeguros.SemanticModel"))}}, indent=2) + "\n")

    # --- expected values, computed independently from the source rows
    n = len(ff)
    st = lambda s: sum(1 for r in ff if r[5] == s)
    closed = [r[8] for r in ff if r[8] is not None]
    exp = {
        "rows": {"FactClaim": n, "DimDate": len(dd), "DimProduct": len(dp), "DimRegion": len(dr), "DimChannel": len(dc)},
        "Siniestros": n,
        "Siniestros pagados": st("Pagado"), "Siniestros rechazados": st("Rechazado"), "Siniestros abiertos": st("Abierto"),
        "Importe reclamado": round(sum(r[6] for r in ff), 2), "Importe pagado": round(sum(r[7] for r in ff), 2),
        "% Pagado": round(st("Pagado") / n, 6), "% Rechazado": round(st("Rechazado") / n, 6), "% Abierto": round(st("Abierto") / n, 6),
        "Días medios de cierre": round(sum(closed) / len(closed), 6),
        "by_product_line": {},
    }
    pl = {r[0]: r[1] for r in dp}
    for line in sorted(set(pl.values())):
        rows = [r for r in ff if pl[r[2]] == line]
        exp["by_product_line"][line] = {"Siniestros": len(rows), "Importe pagado": round(sum(r[7] for r in rows), 2),
                                        "% Rechazado": round(sum(1 for r in rows if r[5] == "Rechazado") / len(rows), 6)}
    os.makedirs(os.path.join(ROOT, "tests"), exist_ok=True)
    write(os.path.join(ROOT, "tests", "expected.json"), json.dumps(exp, indent=2, ensure_ascii=False) + "\n")
    shutil.rmtree(tmp)
    print("model written to", os.path.relpath(MODEL_DIR, ROOT))
    for name in tables:
        print("  %-11s %9d bytes" % (name, os.path.getsize(os.path.join(DEF, "tables", name + ".tmdl"))))


if __name__ == "__main__":
    main()
