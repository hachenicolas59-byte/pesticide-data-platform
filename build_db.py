"""Build SQLite database from pesticide registration JSON data."""
import json
import sqlite3
import os
import sys

DB_PATH = os.path.join(os.path.dirname(__file__), "pesticide.db")
JSON_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reg_details_all.json")

def build_database():
    print("Loading JSON data...")
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"  Loaded {len(data)} records")

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Create main table
    c.execute("""
        CREATE TABLE pesticide (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reg_no TEXT,
            approval_date TEXT,
            valid_until TEXT,
            product_name TEXT,
            toxicity TEXT,
            formulation TEXT,
            holder TEXT,
            category TEXT,
            total_content TEXT,
            remarks TEXT,
            active_ingredient TEXT,
            active_ingredient_en TEXT,
            active_ingredient_content TEXT,
            dosage TEXT
        )
    """)

    # Insert data
    print("Inserting records...")
    batch = []
    for i, item in enumerate(data):
        batch.append((
            item.get("登记证号", ""),
            item.get("首次批准日期", ""),
            item.get("有效期至", ""),
            item.get("农药名称", ""),
            item.get("毒性", ""),
            item.get("剂型", ""),
            item.get("登记证持有人", ""),
            item.get("农药类别", ""),
            item.get("总有效成分含量", ""),
            item.get("备注", ""),
            item.get("有效成分", ""),
            item.get("有效成分英文名", ""),
            item.get("有效成分含量", ""),
            item.get("制剂用药量", ""),
        ))

        if len(batch) >= 5000:
            c.executemany("""
                INSERT INTO pesticide (
                    reg_no, approval_date, valid_until, product_name,
                    toxicity, formulation, holder, category,
                    total_content, remarks, active_ingredient,
                    active_ingredient_en, active_ingredient_content, dosage
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """, batch)
            conn.commit()
            print(f"  Inserted {i+1}/{len(data)}")
            batch = []

    if batch:
        c.executemany("""
            INSERT INTO pesticide (
                reg_no, approval_date, valid_until, product_name,
                toxicity, formulation, holder, category,
                total_content, remarks, active_ingredient,
                active_ingredient_en, active_ingredient_content, dosage
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, batch)
        conn.commit()
        print(f"  Inserted {len(data)}/{len(data)}")

    # Create indexes
    print("Creating indexes...")
    for col in ["reg_no", "product_name", "holder", "category", "formulation", "toxicity", "active_ingredient"]:
        c.execute(f"CREATE INDEX idx_{col} ON pesticide({col})")
        print(f"  Index: idx_{col}")

    conn.commit()
    conn.close()
    print(f"\nDatabase ready: {DB_PATH}")
    print(f"  Size: {os.path.getsize(DB_PATH) / 1024 / 1024:.1f} MB")

if __name__ == "__main__":
    build_database()
