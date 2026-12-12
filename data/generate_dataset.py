#!/usr/bin/env python3
"""Synthetic insurance claims dataset for the Acme Seguros demo.

Deterministic (fixed seed). No real data of any kind.
    python data/generate_dataset.py [--rows 50000] [--out data/out]
"""
import argparse
import csv
import datetime as dt
import os
import random

PRODUCTS = [
    # key, line, name, avg claim, spread
    (1, "Auto", "Auto Todo Riesgo", 2400, 0.9),
    (2, "Auto", "Auto Terceros", 900, 0.7),
    (3, "Hogar", "Hogar Completo", 1500, 0.8),
    (4, "Hogar", "Hogar Básico", 700, 0.6),
    (5, "Salud", "Salud Familiar", 1100, 0.7),
    (6, "Salud", "Salud Individual", 650, 0.6),
    (7, "Vida", "Vida Protección", 5200, 1.1),
    (8, "Comercio", "Comercio Pyme", 3100, 1.0),
]
REGIONS = [(1, "Norte"), (2, "Centro"), (3, "Sur"), (4, "Este"), (5, "Oeste"), (6, "Capital")]
CHANNELS = [(1, "Agente"), (2, "Broker"), (3, "Online"), (4, "Telefónico")]
STATUS = ["Pagado", "Abierto", "Rechazado"]


def date_key(d):
    return d.year * 10000 + d.month * 100 + d.day


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=50000)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rnd = random.Random(a.seed)

    start, end = dt.date(2024, 1, 1), dt.date(2025, 12, 31)
    days = (end - start).days + 1
    # 2026: datos hasta el cierre de noviembre; el calendario cubre el año entero.
    start26, end26, cal_end = dt.date(2026, 1, 1), dt.date(2026, 11, 30), dt.date(2026, 12, 31)
    days26 = (end26 - start26).days + 1
    with open(os.path.join(a.out, "DimDate.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["DateKey", "Date", "Year", "Quarter", "MonthNumber", "Month"])
        meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
        for i in range((cal_end - start).days + 1):
            d = start + dt.timedelta(days=i)
            w.writerow([date_key(d), d.isoformat(), d.year, f"T{(d.month - 1)//3 + 1}", d.month, meses[d.month - 1]])

    with open(os.path.join(a.out, "DimProduct.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ProductKey", "ProductLine", "ProductName"])
        for k, line, name, _, _ in PRODUCTS:
            w.writerow([k, line, name])
    with open(os.path.join(a.out, "DimRegion.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["RegionKey", "Region"])
        w.writerows(REGIONS)
    with open(os.path.join(a.out, "DimChannel.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ChannelKey", "Channel"])
        w.writerows(CHANNELS)

    # Seasonality: winter bump for Auto/Hogar, steady for others.
    with open(os.path.join(a.out, "FactClaim.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["ClaimID", "DateKey", "ProductKey", "RegionKey", "ChannelKey",
                    "Status", "ClaimedAmount", "PaidAmount", "DaysToClose"])
        for cid in range(1, a.rows + 1):
            p = rnd.choices(PRODUCTS, weights=[22, 12, 16, 10, 14, 9, 4, 13])[0]
            d = start + dt.timedelta(days=rnd.randrange(days))
            if p[1] in ("Auto", "Hogar") and d.month in (11, 12, 1, 2) and rnd.random() < 0.25:
                d = start + dt.timedelta(days=rnd.randrange(days))
            claimed = max(50.0, rnd.lognormvariate(0, p[4]) * p[3] / 1.4)
            st = rnd.choices(STATUS, weights=[68, 20, 12])[0]
            paid = round(claimed * rnd.uniform(0.7, 1.0), 2) if st == "Pagado" else 0.0
            days_close = rnd.randint(3, 75) if st != "Abierto" else ""
            w.writerow([cid, date_key(d), p[0], rnd.choice(REGIONS)[0], rnd.choice(CHANNELS)[0],
                        st, round(claimed, 2), paid, days_close])

        # 2026 (semilla propia: 2024-2025 no cambian). Algo más de volumen,
        # menos rechazos, cierres más rápidos y más abiertos en los últimos meses.
        r26 = random.Random(a.seed + 2026)
        n26 = round(a.rows / 2 * 1.07 * days26 / 365)
        for i in range(n26):
            cid = a.rows + 1 + i
            p = r26.choices(PRODUCTS, weights=[24, 12, 17, 9, 15, 9, 4, 12])[0]
            d = start26 + dt.timedelta(days=r26.randrange(days26))
            if p[1] in ("Auto", "Hogar") and d.month in (11, 1, 2) and r26.random() < 0.25:
                d = start26 + dt.timedelta(days=r26.randrange(days26))
            claimed = max(50.0, r26.lognormvariate(0, p[4]) * p[3] * 1.04 / 1.4)
            open_w = 20 + (25 if d.month >= 10 else 0)
            st = r26.choices(STATUS, weights=[70, open_w, 10])[0]
            paid = round(claimed * r26.uniform(0.72, 1.0), 2) if st == "Pagado" else 0.0
            days_close = r26.randint(3, 62) if st != "Abierto" else ""
            w.writerow([cid, date_key(d), p[0], r26.choice(REGIONS)[0], r26.choice(CHANNELS)[0],
                        st, round(claimed, 2), paid, days_close])
    print(f"wrote {a.rows + n26} claims to {a.out}")


if __name__ == "__main__":
    main()
