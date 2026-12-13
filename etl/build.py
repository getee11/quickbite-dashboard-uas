"""Bangun rilis data QuickBite pada direktori baru menggunakan pustaka standar."""
import argparse
import csv
import logging
import os
import sqlite3
import tempfile
from contextlib import closing
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "orders": ("order_date", "sales_qty", "sales_amount", "currency", "customer_key", "r_id"),
    "customer_profiles": ("customer_key", "age", "gender"),
    "restaurant_catalog": ("restaurant_id", "name", "city", "rating"),
}


def stage(db, folder):
    for name, fields in SOURCES.items():
        with (folder / f"{name}.csv").open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file, strict=True)
            if next(reader, []) != list(fields):
                raise ValueError(f"Header tidak sesuai pada {name}.csv")
            db.execute(f"CREATE TEMP TABLE stage_{name} ({', '.join(fields)})")
            db.executemany(f"INSERT INTO stage_{name} VALUES ({','.join('?' for _ in fields)})", reader)
        count = db.execute(f"SELECT COUNT(*) FROM stage_{name}").fetchone()[0]
        logging.info("EXTRACT/STAGING %s: %d baris", name, count)


def load(db):
    db.execute("""INSERT INTO dim_users_uas SELECT customer_key, age, trim(gender)
                  FROM stage_customer_profiles""")
    db.execute("""INSERT INTO dim_restaurants_uas SELECT restaurant_id, nullif(trim(name),''),
                  nullif(trim(city),''), nullif(trim(rating),'') FROM stage_restaurant_catalog""")
    for i, (day, qty, amount, currency, customer, restaurant) in enumerate(db.execute("SELECT * FROM stage_orders"), 1):
        try:
            key = Decimal(restaurant) if restaurant.strip() else None
            if key is not None and (not key.is_finite() or key != int(key)):
                raise ValueError("ID restoran tidak valid")
            row = (date.fromisoformat(day).isoformat(), int(qty), int(amount), currency.strip(),
                   int(customer), int(key) if key is not None else None)
            db.execute("INSERT INTO fact_orders_uas VALUES (?,?,?,?,?,?)", row)
        except (ValueError, ArithmeticError, sqlite3.Error) as exc:
            raise ValueError(f"Transaksi pada baris data {i} gagal diproses") from exc
    logging.info("TRANSFORM/LOAD fakta pesanan dan dua dimensi selesai")


def build(source, target):
    if target.exists():
        raise FileExistsError(f"Folder tujuan sudah ada: {target}. Pilih folder keluaran baru.")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        release = Path(tmp) / "data"
        marts = release / "quickbite_marts"
        marts.mkdir(parents=True)
        with closing(sqlite3.connect(release / "food_delivery_dw.db")) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript((HERE / "sql/schema.sql").read_text())
            stage(db, source)
            load(db)
            db.executescript((HERE / "sql/marts.sql").read_text())
            for name, actual, expected in db.execute((HERE / "sql/validate.sql").read_text()):
                if actual != expected:
                    raise ValueError(f"Validasi {name} gagal: aktual {actual}, acuan {expected}")
                logging.info("VALIDASI %s = %s", name, actual)
            for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='view' ORDER BY name"):
                result = db.execute(f"SELECT * FROM {name} ORDER BY 1,2")
                with (marts / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
                    writer = csv.writer(file)
                    writer.writerow([column[0] for column in result.description])
                    writer.writerows(result)
        os.rename(release, target)
    logging.info("SELESAI %s", target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "input")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    logging.basicConfig(format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO)
    try:
        build(args.input, args.output)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        logging.error("%s", error)
        raise SystemExit(1)
