import os
import random
from datetime import date, timedelta

from dotenv import load_dotenv
import psycopg
from psycopg.rows import tuple_row
from faker import Faker

load_dotenv()
fake = Faker()

HOST = os.getenv("PG_HOST", "127.0.0.1")
PORT = os.getenv("PG_PORT", "5432")
DB   = os.getenv("PG_DB", "supply_chain_db")
USER = os.getenv("PG_USER", "postgres")
PWD  = os.getenv("PG_PASSWORD")
SCHEMA = os.getenv("PG_SCHEMA", "sc")


def conn():
    if not PWD:
        raise ValueError("PG_PASSWORD is missing in .env")
    conn_str = f"host={HOST} port={PORT} dbname={DB} user={USER} password={PWD}"
    c = psycopg.connect(conn_str)
    c.execute(f"SET search_path TO {SCHEMA};")
    return c


def truncate_all(c):
    # order matters because of foreign keys
    c.execute("TRUNCATE TABLE purchase_order_items RESTART IDENTITY CASCADE;")
    c.execute("TRUNCATE TABLE purchase_orders RESTART IDENTITY CASCADE;")
    c.execute("TRUNCATE TABLE sales RESTART IDENTITY CASCADE;")
    c.execute("TRUNCATE TABLE inventory RESTART IDENTITY CASCADE;")
    c.execute("TRUNCATE TABLE products RESTART IDENTITY CASCADE;")
    c.execute("TRUNCATE TABLE suppliers RESTART IDENTITY CASCADE;")


def insert_suppliers(c, n=20):
    countries = ["Germany", "Poland", "Czech Republic", "Netherlands", "France", "Italy", "Spain"]
    ids = []
    for _ in range(n):
        supplier_name = fake.company()
        country = random.choice(countries)
        lead_time_days = random.randint(3, 21)
        row = c.execute(
            """
            INSERT INTO suppliers (supplier_name, country, lead_time_days)
            VALUES (%s, %s, %s)
            RETURNING supplier_id;
            """,
            (supplier_name, country, lead_time_days),
        ).fetchone()
        ids.append(row[0])
    return ids


def insert_products(c, supplier_ids, n=120):
    categories = ["Electronics", "Home", "Office", "Sports", "Beauty", "Toys", "Automotive"]
    used_skus = set()
    product_ids = []
    cost_map = {}

    for _ in range(n):
        supplier_id = random.choice(supplier_ids)
        category = random.choice(categories)

        while True:
            sku = f"SKU-{random.randint(100000, 999999)}"
            if sku not in used_skus:
                used_skus.add(sku)
                break

        product_name = f"{fake.word().capitalize()} {fake.word().capitalize()}"
        unit_cost = round(random.uniform(2.0, 250.0), 2)

        pid, cost = c.execute(
            """
            INSERT INTO products (sku, product_name, category, unit_cost, supplier_id)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING product_id, unit_cost;
            """,
            (sku, product_name, category, unit_cost, supplier_id),
        ).fetchone()

        product_ids.append(pid)
        cost_map[pid] = float(cost)

    return product_ids, cost_map


def insert_inventory(c, product_ids):
    for pid in product_ids:
        safety_stock = random.randint(5, 60)
        reorder_point = safety_stock + random.randint(10, 150)
        stock_on_hand = max(0, reorder_point + random.randint(-80, 220))

        c.execute(
            """
            INSERT INTO inventory (product_id, stock_on_hand, reorder_point, safety_stock)
            VALUES (%s, %s, %s, %s);
            """,
            (pid, stock_on_hand, reorder_point, safety_stock),
        )


def insert_sales(c, product_ids, cost_map, days=365, avg_tx_per_day=80):
    start = date.today() - timedelta(days=days)

    for d in range(days):
        day = start + timedelta(days=d)
        tx = max(10, int(random.gauss(mu=avg_tx_per_day, sigma=15)))

        for _ in range(tx):
            pid = random.choice(product_ids)
            qty = random.randint(1, 6)

            cost = cost_map[pid]
            markup = random.uniform(1.15, 1.65)
            unit_price = round(cost * markup, 2)

            c.execute(
                """
                INSERT INTO sales (sale_date, product_id, quantity, unit_price)
                VALUES (%s, %s, %s, %s);
                """,
                (day, pid, qty, unit_price),
            )


def insert_purchase_orders(c, supplier_ids, cost_map, n_pos=300):
    # Build supplier -> products map for realism
    rows = c.execute("SELECT product_id, supplier_id, unit_cost FROM products;").fetchall()
    supplier_to_products = {}
    uc_map = {}
    for pid, sid, uc in rows:
        supplier_to_products.setdefault(sid, []).append(pid)
        uc_map[pid] = float(uc)

    po_info = []
    for _ in range(n_pos):
        sid = random.choice(supplier_ids)
        order_date = date.today() - timedelta(days=random.randint(1, 365))
        lead = random.randint(3, 21)
        expected_date = order_date + timedelta(days=lead)

        # 8% POs not delivered yet, else delivered with some delay
        if random.random() < 0.08:
            delivered_date = None
        else:
            delay = max(0, int(random.gauss(mu=1.5, sigma=3.0)))
            delivered_date = expected_date + timedelta(days=delay)

        po_id = c.execute(
            """
            INSERT INTO purchase_orders (order_date, expected_date, delivered_date, supplier_id)
            VALUES (%s, %s, %s, %s)
            RETURNING po_id;
            """,
            (order_date, expected_date, delivered_date, sid),
        ).fetchone()[0]

        po_info.append((po_id, sid))

    # Items for each PO
    for po_id, sid in po_info:
        possible_products = supplier_to_products.get(sid, [])
        if not possible_products:
            continue

        num_items = random.randint(1, 6)
        chosen = random.sample(possible_products, k=min(num_items, len(possible_products)))

        for pid in chosen:
            qty = random.randint(10, 250)
            unit_cost = round(uc_map.get(pid, cost_map.get(pid, 10.0)), 2)

            c.execute(
                """
                INSERT INTO purchase_order_items (po_id, product_id, quantity, unit_cost)
                VALUES (%s, %s, %s, %s);
                """,
                (po_id, pid, qty, unit_cost),
            )


def print_counts(c):
    tables = [
        "suppliers",
        "products",
        "inventory",
        "sales",
        "purchase_orders",
        "purchase_order_items",
    ]
    for t in tables:
        n = c.execute(f"SELECT COUNT(*) FROM {t};").fetchone()[0]
        print(f"{t:22s} -> {n}")


def main():
    print("⚠️ This will DELETE existing rows in sc.* tables and reload fresh synthetic data.")

    with conn() as c:
        c.row_factory = tuple_row

        truncate_all(c)

        supplier_ids = insert_suppliers(c, n=20)
        product_ids, cost_map = insert_products(c, supplier_ids, n=120)
        insert_inventory(c, product_ids)
        insert_sales(c, product_ids, cost_map, days=365, avg_tx_per_day=80)
        insert_purchase_orders(c, supplier_ids, cost_map, n_pos=300)

        c.commit()
        print("✅ Data loaded successfully. Row counts:")
        print_counts(c)


if __name__ == "__main__":
    main()