#!/usr/bin/env python3
"""Genera el modelo de la presentacion: datavizsummit/presentacion/AcmePresentacion.SemanticModel.

Solo contiene el contenido de la charla (tablas Capas, Limpiador, Decisiones y Pasos) y
las medidas HTML (tabla Presentacion). No usa Tokens, ni Lakehouse, ni credenciales:
los datos van incrustados y los colores se toman del Design System al generar.

Uso:  python3 scripts/build_presentation_model.py
Requiere: pip install openpyxl   (ya lo pide design-system/requirements.txt)
"""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_model as bm  # noqa: E402  (helpers TMDL compartidos)
import presentation_content as pc  # noqa: E402

ROOT = bm.ROOT
MODEL_DIR = os.path.join(ROOT, "datavizsummit", "presentacion", "AcmePresentacion.SemanticModel")
DEF = os.path.join(MODEL_DIR, "definition")
ACME = os.path.join(ROOT, "design-system", "out", "acme")


def main():
    pc.load_palette(os.path.join(ACME, "tokens_measures.tmdl"), os.path.join(ACME, "Tokens.xlsx"))
    tables = pc.build_tables(bm)
    for name, text in tables.items():
        bm.write(os.path.join(DEF, "tables", name + ".tmdl"), text)
    bm.write(os.path.join(DEF, "database.tmdl"), "database AcmePresentacion\n\tcompatibilityLevel: 1702\n")
    bm.write(os.path.join(DEF, "model.tmdl"),
             "model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\n"
             + "".join("ref table %s\n" % bm.q(n) for n in pc.TABLE_NAMES))
    bm.write(os.path.join(MODEL_DIR, "definition.pbism"),
             json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
                         "version": "4.2", "settings": {"qnaEnabled": False}}, indent=2) + "\n")
    bm.write(os.path.join(MODEL_DIR, ".platform"),
             json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                         "metadata": {"type": "SemanticModel", "displayName": "AcmePresentacion"},
                         "config": {"version": "2.0",
                                    "logicalId": str(uuid.uuid5(uuid.NAMESPACE_URL, "datavizsummit/AcmePresentacion.SemanticModel"))}},
                        indent=2) + "\n")
    print("model written to", os.path.relpath(MODEL_DIR, ROOT))
    for name in tables:
        print("  %-13s %7d bytes" % (name, os.path.getsize(os.path.join(DEF, "tables", name + ".tmdl"))))


if __name__ == "__main__":
    main()
