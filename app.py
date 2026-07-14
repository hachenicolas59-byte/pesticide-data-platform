"""Pesticide Registration Data Platform - Flask Backend"""
import os
import sys
import json
import sqlite3
import re
import shutil
from flask import Flask, request, jsonify, render_template, send_file
from werkzeug.utils import secure_filename

# Support both development and PyInstaller packaged mode
if getattr(sys, 'frozen', False):
    # Running as PyInstaller bundle
    # Templates/static are inside _MEIPASS (read-only bundle)
    # DB must be next to the exe (writable location)
    BASE_DIR = sys._MEIPASS
    DB_PATH = os.path.join(os.path.dirname(sys.executable), "pesticide.db")
    # On first run, copy the bundled database to the writable location
    BUNDLED_DB = os.path.join(BASE_DIR, "pesticide.db")
    if not os.path.exists(DB_PATH) and os.path.exists(BUNDLED_DB):
        shutil.copy2(BUNDLED_DB, DB_PATH)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, "pesticide.db")

TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

COLUMN_MAP = {
    "reg_no": "登记证号",
    "approval_date": "首次批准日期",
    "valid_until": "有效期至",
    "product_name": "农药名称",
    "toxicity": "毒性",
    "formulation": "剂型",
    "holder": "登记证持有人",
    "category": "农药类别",
    "total_content": "总有效成分含量",
    "active_ingredient": "有效成分",
    "active_ingredient_en": "有效成分英文名",
    "active_ingredient_content": "有效成分含量",
    "dosage": "制剂用药量",
    "remarks": "备注",
}

# ============ Page Routes ============

@app.route("/")
def index():
    return render_template("index.html")

# ============ API: Search ============

@app.route("/api/search")
def api_search():
    """Search and filter pesticide data with pagination."""
    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 20))
    offset = (page - 1) * per_page

    where_clause, params = build_filter_clause(request.args)

    conn = get_db()
    c = conn.cursor()

    # Count total
    c.execute(f"SELECT COUNT(*) FROM pesticide WHERE {where_clause}", params)
    total = c.fetchone()[0]

    # Get data
    c.execute(
        f"SELECT * FROM pesticide WHERE {where_clause} ORDER BY id LIMIT ? OFFSET ?",
        params + [per_page, offset]
    )
    rows = [dict(r) for r in c.fetchall()]
    conn.close()

    return jsonify({
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page,
        "data": rows,
    })

# ============ Shared filter builder ============

def build_filter_clause(args, exact_fields=None):
    """Build WHERE clause from request args.
    
    Standard params (q, category, toxicity, etc.) use LIKE matching.
    Params prefixed with 'f_' use exact matching (= ?) for dashboard drill-down.
    """
    conditions = []
    params = []

    # Text search (LIKE)
    keyword = args.get("q", "").strip()
    if keyword:
        conditions.append("""(
            reg_no LIKE ? OR product_name LIKE ? OR holder LIKE ?
            OR active_ingredient LIKE ? OR active_ingredient_en LIKE ?
        )""")
        kw = f"%{keyword}%"
        params.extend([kw, kw, kw, kw, kw])

    # LIKE filters (for search page)
    like_fields = ["category", "toxicity", "formulation", "product_name", "holder", "active_ingredient"]
    for field in like_fields:
        val = args.get(field, "").strip()
        if val:
            conditions.append(f"{field} LIKE ?")
            params.append(f"%{val}%")

    # Exact filters (for dashboard drill-down: f_category, f_toxicity, etc.)
    if exact_fields is None:
        exact_fields = ["category", "toxicity", "formulation", "holder", "active_ingredient"]
    for field in exact_fields:
        val = args.get(f"f_{field}", "").strip()
        if val:
            conditions.append(f"{field} = ?")
            params.append(val)

    # Date range
    date_from = args.get("date_from", "").strip()
    date_to = args.get("date_to", "").strip()
    if date_from:
        conditions.append("approval_date >= ?")
        params.append(date_from)
    if date_to:
        conditions.append("approval_date <= ?")
        params.append(date_to)

    where_clause = " AND ".join(conditions) if conditions else "1=1"
    return where_clause, params


# ============ API: Statistics ============

@app.route("/api/stats/overview")
def api_stats_overview():
    """Get overview statistics. Accepts optional filter params for dashboard drill-down."""
    where_clause, params = build_filter_clause(request.args)
    
    conn = get_db()
    c = conn.cursor()

    stats = {}

    # Total count (filtered)
    c.execute(f"SELECT COUNT(*) FROM pesticide WHERE {where_clause}", params)
    stats["total"] = c.fetchone()[0]

    # Category distribution
    c.execute(f"SELECT category, COUNT(*) as cnt FROM pesticide WHERE {where_clause} AND category != '' GROUP BY category ORDER BY cnt DESC", params)
    stats["category"] = [{"name": r["category"], "value": r["cnt"]} for r in c.fetchall()]

    # Toxicity distribution
    c.execute(f"SELECT toxicity, COUNT(*) as cnt FROM pesticide WHERE {where_clause} AND toxicity != '' GROUP BY toxicity ORDER BY cnt DESC", params)
    stats["toxicity"] = [{"name": r["toxicity"], "value": r["cnt"]} for r in c.fetchall()]

    # Top formulations
    c.execute(f"SELECT formulation, COUNT(*) as cnt FROM pesticide WHERE {where_clause} AND formulation != '' GROUP BY formulation ORDER BY cnt DESC LIMIT 15", params)
    stats["formulation"] = [{"name": r["formulation"], "value": r["cnt"]} for r in c.fetchall()]

    # Top holders
    c.execute(f"SELECT holder, COUNT(*) as cnt FROM pesticide WHERE {where_clause} AND holder != '' GROUP BY holder ORDER BY cnt DESC LIMIT 20", params)
    stats["holder"] = [{"name": r["holder"], "value": r["cnt"]} for r in c.fetchall()]

    # Top active ingredients
    c.execute(f"SELECT active_ingredient, COUNT(*) as cnt FROM pesticide WHERE {where_clause} AND active_ingredient != '' GROUP BY active_ingredient ORDER BY cnt DESC LIMIT 15", params)
    stats["ingredient"] = [{"name": r["active_ingredient"], "value": r["cnt"]} for r in c.fetchall()]

    # Timeline (by year)
    c.execute(f"""SELECT substr(approval_date, 1, 4) as year, COUNT(*) as cnt
                 FROM pesticide WHERE {where_clause} AND approval_date != '' AND length(approval_date) >= 4
                 GROUP BY year ORDER BY year""", params)
    stats["timeline"] = [{"year": r["year"], "count": r["cnt"]} for r in c.fetchall()]

    # Category x Toxicity cross
    c.execute(f"""SELECT category, toxicity, COUNT(*) as cnt FROM pesticide
                 WHERE {where_clause} AND category != '' AND toxicity != ''
                 GROUP BY category, toxicity ORDER BY cnt DESC LIMIT 30""", params)
    stats["cross"] = [{"category": r["category"], "toxicity": r["toxicity"], "count": r["cnt"]} for r in c.fetchall()]

    # Unique counts (filtered)
    c.execute(f"SELECT COUNT(DISTINCT holder) FROM pesticide WHERE {where_clause} AND holder != ''", params)
    stats["unique_holders"] = c.fetchone()[0]
    c.execute(f"SELECT COUNT(DISTINCT active_ingredient) FROM pesticide WHERE {where_clause} AND active_ingredient != ''", params)
    stats["unique_ingredients"] = c.fetchone()[0]

    conn.close()
    return jsonify(stats)


# ============ API: Filter options ============

@app.route("/api/filter_options")
def api_filter_options():
    """Get all unique values for filter dropdowns."""
    conn = get_db()
    c = conn.cursor()
    
    options = {}
    for field in ["category", "toxicity", "formulation"]:
        c.execute(f"SELECT {field}, COUNT(*) as cnt FROM pesticide WHERE {field} != '' GROUP BY {field} ORDER BY cnt DESC")
        options[field] = [{"name": r[field], "value": r["cnt"]} for r in c.fetchall()]
    
    conn.close()
    return jsonify(options)

# ============ API: Detail ============

@app.route("/api/detail/<int:row_id>")
def api_detail(row_id):
    """Get detailed record."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM pesticide WHERE id = ?", (row_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return jsonify({"error": "Not found"}), 404

    return jsonify(dict(row))

# ============ API: Compare single product ============

@app.route("/api/compare", methods=["POST"])
def api_compare():
    """Compare a single product against database."""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    product_name = data.get("product_name", "").strip()
    active_ingredient = data.get("active_ingredient", "").strip()
    formulation = data.get("formulation", "").strip()
    holder = data.get("holder", "").strip()
    category = data.get("category", "").strip()

    conn = get_db()
    c = conn.cursor()

    # Build matching query
    conditions = []
    params = []
    match_scores = []

    if product_name:
        conditions.append("product_name LIKE ?")
        params.append(f"%{product_name}%")
        match_scores.append("CASE WHEN product_name = ? THEN 100 WHEN product_name LIKE ? THEN 80 ELSE 0 END")
    if active_ingredient:
        conditions.append("active_ingredient LIKE ?")
        params.append(f"%{active_ingredient}%")
        match_scores.append("CASE WHEN active_ingredient = ? THEN 100 WHEN active_ingredient LIKE ? THEN 70 ELSE 0 END")
    if formulation:
        conditions.append("formulation LIKE ?")
        params.append(f"%{formulation}%")
        match_scores.append("CASE WHEN formulation = ? THEN 90 ELSE 0 END")
    if holder:
        conditions.append("holder LIKE ?")
        params.append(f"%{holder}%")
        match_scores.append("CASE WHEN holder = ? THEN 60 WHEN holder LIKE ? THEN 40 ELSE 0 END")
    if category:
        conditions.append("category LIKE ?")
        params.append(f"%{category}%")
        match_scores.append("CASE WHEN category = ? THEN 50 ELSE 0 END")

    if not conditions:
        return jsonify({"error": "At least one field is required"}), 400

    where_clause = " OR ".join(conditions)

    # Build score expression
    score_expr = " + ".join(match_scores) if match_scores else "0"

    # Build full params (doubled for score CASE WHEN)
    score_params = []
    if product_name:
        score_params.extend([product_name, f"%{product_name}%"])
    if active_ingredient:
        score_params.extend([active_ingredient, f"%{active_ingredient}%"])
    if formulation:
        score_params.extend([formulation])
    if holder:
        score_params.extend([holder, f"%{holder}%"])
    if category:
        score_params.extend([category])

    query = f"""
        SELECT *, ({score_expr}) as match_score
        FROM pesticide
        WHERE {where_clause}
        ORDER BY match_score DESC
        LIMIT 50
    """

    all_params = score_params + params
    c.execute(query, all_params)
    results = [dict(r) for r in c.fetchall()]
    conn.close()

    # Add comparison info
    input_fields = {
        "product_name": product_name,
        "active_ingredient": active_ingredient,
        "formulation": formulation,
        "holder": holder,
        "category": category,
    }

    return jsonify({
        "total": len(results),
        "input": input_fields,
        "matches": results,
    })

# ============ API: Compare Excel ============

@app.route("/api/compare/excel", methods=["POST"])
def api_compare_excel():
    """Compare uploaded Excel file against database."""
    import openpyxl
    from io import BytesIO

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No filename"}), 400

    try:
        wb = openpyxl.load_workbook(BytesIO(file.read()), read_only=True)
    except Exception as e:
        return jsonify({"error": f"Cannot read Excel: {str(e)}"}), 400

    ws = wb.active
    headers = [cell.value for cell in ws[1]]

    # Find matching columns (flexible header matching)
    col_map = {}
    header_aliases = {
        "product_name": ["农药名称", "产品名称", "名称", "product_name"],
        "active_ingredient": ["有效成分", "成分", "active_ingredient"],
        "formulation": ["剂型", "formulation"],
        "holder": ["登记证持有人", "企业名称", "持有人", "holder"],
        "category": ["农药类别", "类别", "category"],
        "reg_no": ["登记证号", "证号", "reg_no"],
    }

    for field, aliases in header_aliases.items():
        for i, h in enumerate(headers):
            if h and str(h).strip() in aliases:
                col_map[field] = i
                break

    if not col_map:
        return jsonify({
            "error": "No matching columns found. Expected headers: 农药名称, 有效成分, 剂型, 登记证持有人, 农药类别, 登记证号"
        }), 400

    # Read uploaded data
    upload_data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        item = {}
        for field, idx in col_map.items():
            item[field] = str(row[idx]).strip() if idx < len(row) and row[idx] else ""
        upload_data.append(item)

    wb.close()

    if len(upload_data) > 1000:
        upload_data = upload_data[:1000]

    # Compare each item
    conn = get_db()
    c = conn.cursor()
    results = []

    for i, item in enumerate(upload_data):
        conditions = []
        params = []
        score_parts = []

        if item.get("product_name"):
            conditions.append("product_name LIKE ?")
            params.append(f"%{item['product_name']}%")
            score_parts.append("CASE WHEN product_name = ? THEN 100 WHEN product_name LIKE ? THEN 80 ELSE 0 END")
        if item.get("active_ingredient"):
            conditions.append("active_ingredient LIKE ?")
            params.append(f"%{item['active_ingredient']}%")
            score_parts.append("CASE WHEN active_ingredient = ? THEN 100 WHEN active_ingredient LIKE ? THEN 70 ELSE 0 END")
        if item.get("formulation"):
            conditions.append("formulation LIKE ?")
            params.append(f"%{item['formulation']}%")
            score_parts.append("CASE WHEN formulation = ? THEN 90 ELSE 0 END")
        if item.get("reg_no"):
            conditions.append("reg_no LIKE ?")
            params.append(f"%{item['reg_no']}%")
            score_parts.append("CASE WHEN reg_no = ? THEN 100 ELSE 0 END")
        if item.get("holder"):
            conditions.append("holder LIKE ?")
            params.append(f"%{item['holder']}%")
            score_parts.append("CASE WHEN holder = ? THEN 60 WHEN holder LIKE ? THEN 40 ELSE 0 END")

        if not conditions:
            results.append({"row": i + 2, "input": item, "match": None, "best_score": 0})
            continue

        where_clause = " OR ".join(conditions)
        score_expr = " + ".join(score_parts) if score_parts else "0"

        score_params = []
        if item.get("product_name"):
            score_params.extend([item["product_name"], f"%{item['product_name']}%"])
        if item.get("active_ingredient"):
            score_params.extend([item["active_ingredient"], f"%{item['active_ingredient']}%"])
        if item.get("formulation"):
            score_params.extend([item["formulation"]])
        if item.get("reg_no"):
            score_params.extend([item["reg_no"]])
        if item.get("holder"):
            score_params.extend([item["holder"], f"%{item['holder']}%"])

        query = f"""
            SELECT *, ({score_expr}) as match_score
            FROM pesticide
            WHERE {where_clause}
            ORDER BY match_score DESC
            LIMIT 3
        """
        c.execute(query, score_params + params)
        matches = [dict(r) for r in c.fetchall()]
        best_score = matches[0]["match_score"] if matches else 0

        results.append({
            "row": i + 2,
            "input": item,
            "matches": matches,
            "best_score": best_score,
            "match_count": len(matches),
        })

    conn.close()

    # Summary
    total = len(results)
    matched = sum(1 for r in results if r.get("best_score", 0) > 0)
    high_confidence = sum(1 for r in results if r.get("best_score", 0) >= 150)
    no_match = total - matched

    return jsonify({
        "total": total,
        "matched": matched,
        "high_confidence": high_confidence,
        "no_match": no_match,
        "col_map": col_map,
        "results": results[:200],  # Limit response size
    })

# ============ API: Export ============

@app.route("/api/export")
def api_export():
    """Export search results as CSV."""
    import csv
    from io import StringIO, BytesIO

    where_clause, params = build_filter_clause(request.args)
    limit = min(int(request.args.get("limit", 1000)), 10000)

    conn = get_db()
    c = conn.cursor()
    c.execute(f"SELECT * FROM pesticide WHERE {where_clause} ORDER BY id LIMIT ?", params + [limit])
    rows = c.fetchall()
    conn.close()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID"] + list(COLUMN_MAP.values()))
    for row in rows:
        writer.writerow([row["id"]] + [row[col] or "" for col in COLUMN_MAP.keys()])

    from flask import Response
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=pesticide_export.csv"}
    )

# ============ API: Autocomplete ============

@app.route("/api/autocomplete")
def api_autocomplete():
    """Get autocomplete suggestions."""
    field = request.args.get("field", "product_name")
    q = request.args.get("q", "").strip()

    if not q or len(q) < 1:
        return jsonify([])

    valid_fields = ["product_name", "holder", "active_ingredient", "formulation", "category", "toxicity"]
    if field not in valid_fields:
        return jsonify([])

    conn = get_db()
    c = conn.cursor()
    c.execute(
        f"SELECT DISTINCT {field} FROM pesticide WHERE {field} LIKE ? LIMIT 20",
        (f"%{q}%",)
    )
    results = [r[0] for r in c.fetchall()]
    conn.close()

    return jsonify(results)


# ============ API: Database Info ============

@app.route("/api/db_info")
def api_db_info():
    """Get current database info: record count, fields, etc."""
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM pesticide")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT holder) FROM pesticide WHERE holder != ''")
    holders = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT reg_no) FROM pesticide WHERE reg_no != ''")
    reg_nos = c.fetchone()[0]
    db_size = os.path.getsize(DB_PATH) / 1024 / 1024 if os.path.exists(DB_PATH) else 0
    conn.close()

    return jsonify({
        "total_records": total,
        "unique_holders": holders,
        "unique_reg_nos": reg_nos,
        "db_size_mb": round(db_size, 1),
        "fields": list(COLUMN_MAP.values()),
        "db_path": DB_PATH,
    })


# ============ API: Preview Excel ============

# Column aliases for smart matching (shared between preview and import)
IMPORT_ALIASES = {
    "reg_no": ["登记证号", "证号", "农药登记证号", "登记号", "reg_no", "registration_number", "PD号"],
    "approval_date": ["首次批准日期", "批准日期", "approval_date", "首次批准时间", "登记日期"],
    "valid_until": ["有效期至", "有效期限", "valid_until", "到期日期", "有效期"],
    "product_name": ["农药名称", "产品名称", "名称", "product_name", "药品名称", "商品名"],
    "toxicity": ["毒性", "毒性等级", "toxicity", "毒力"],
    "formulation": ["剂型", "formulation", "制剂类型"],
    "holder": ["登记证持有人", "企业名称", "持有人", "holder", "登记企业", "生产企业", "公司名称"],
    "category": ["农药类别", "类别", "category", "分类", "类型"],
    "total_content": ["总有效成分含量", "总含量", "total_content", "有效成分总含量", "总有效成分"],
    "active_ingredient": ["有效成分", "成分", "active_ingredient", "有效成分名称", "活性成分"],
    "active_ingredient_en": ["有效成分英文名", "英文名", "active_ingredient_en", "英文名称", "有效成分英文"],
    "active_ingredient_content": ["有效成分含量", "含量", "active_ingredient_content", "成分含量"],
    "dosage": ["制剂用药量", "用药量", "dosage", "使用量", "施药量"],
    "remarks": ["备注", "说明", "remarks", "注", "其他"],
}


def _match_columns(headers):
    """Smart match Excel headers to database fields. Returns {field: col_index}."""
    col_map = {}
    for field, aliases in IMPORT_ALIASES.items():
        for i, h in enumerate(headers):
            if h and str(h).strip() in aliases:
                col_map[field] = i
                break
    return col_map


@app.route("/api/preview_excel", methods=["POST"])
def api_preview_excel():
    """Parse uploaded Excel and return column mapping + row count + sample data."""
    import openpyxl
    from io import BytesIO

    if "file" not in request.files:
        return jsonify({"error": "未检测到文件"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "文件名为空"}), 400

    if not file.filename.lower().endswith(('.xlsx', '.xls')):
        return jsonify({"error": "仅支持 .xlsx 格式"}), 400

    try:
        wb = openpyxl.load_workbook(BytesIO(file.read()), read_only=True)
    except Exception as e:
        return jsonify({"error": f"无法读取Excel文件: {str(e)}"}), 400

    ws = wb.active
    headers = []
    for cell in ws[1]:
        if cell.value is not None:
            headers.append(str(cell.value).strip())
        else:
            headers.append("")

    col_map = _match_columns(headers)

    # Count rows + collect sample
    row_count = 0
    sample_rows = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        row_count += 1
        if len(sample_rows) < 5:
            item = {}
            for field, idx in col_map.items():
                if idx < len(row) and row[idx] is not None:
                    item[field] = str(row[idx]).strip()
                else:
                    item[field] = ""
            sample_rows.append(item)

    sheet_name = ws.title if hasattr(ws, 'title') else "Sheet1"
    wb.close()

    if row_count == 0:
        return jsonify({"error": "Excel文件中没有数据行"}), 400

    return jsonify({
        "filename": file.filename,
        "sheet_name": sheet_name,
        "total_rows": row_count,
        "headers": headers,
        "matched_fields": col_map,
        "unmatched_headers": [h for i, h in enumerate(headers) if h and i not in col_map.values()],
        "sample_data": sample_rows,
    })


# ============ API: Import Excel ============

@app.route("/api/import", methods=["POST"])
def api_import():
    """Import Excel data into database. Supports append and merge modes."""
    import openpyxl
    from io import BytesIO

    if "file" not in request.files:
        return jsonify({"error": "未检测到文件"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "文件名为空"}), 400

    mode = request.form.get("mode", "append")  # append or merge

    try:
        wb = openpyxl.load_workbook(BytesIO(file.read()), read_only=True)
    except Exception as e:
        return jsonify({"error": f"无法读取Excel: {str(e)}"}), 400

    ws = wb.active
    headers = [str(cell.value).strip() if cell.value else "" for cell in ws[1]]
    col_map = _match_columns(headers)

    if not col_map:
        wb.close()
        return jsonify({"error": "未能识别任何有效列，请确保Excel表头包含：登记证号、农药名称、有效成分等"}), 400

    # Read all rows
    rows_data = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip() == "" for v in row):
            continue
        item = {}
        for field, idx in col_map.items():
            if idx < len(row) and row[idx] is not None:
                item[field] = str(row[idx]).strip()
            else:
                item[field] = ""
        rows_data.append(item)

    wb.close()

    if not rows_data:
        return jsonify({"error": "Excel中没有有效数据行"}), 400

    conn = get_db()
    c = conn.cursor()

    inserted = 0
    updated = 0
    skipped = 0
    errors = []

    db_fields = list(COLUMN_MAP.keys())  # 14 fields
    placeholders = ",".join(["?"] * len(db_fields))
    col_names = ",".join(db_fields)

    if mode == "merge":
        # Merge: upsert by reg_no
        for i, item in enumerate(rows_data):
            reg_no = item.get("reg_no", "").strip()
            if not reg_no:
                # No reg_no, just append
                values = [item.get(f, "") for f in db_fields]
                try:
                    c.execute(f"INSERT INTO pesticide ({col_names}) VALUES ({placeholders})", values)
                    inserted += 1
                except Exception as e:
                    errors.append(f"行{i+2}: {str(e)}")
                continue

            c.execute("SELECT id FROM pesticide WHERE reg_no = ?", (reg_no,))
            existing = c.fetchone()
            if existing:
                set_clause = ", ".join([f"{f} = ?" for f in db_fields])
                values = [item.get(f, "") for f in db_fields] + [reg_no]
                try:
                    c.execute(f"UPDATE pesticide SET {set_clause} WHERE reg_no = ?", values)
                    updated += 1
                except Exception as e:
                    errors.append(f"行{i+2}: {str(e)}")
            else:
                values = [item.get(f, "") for f in db_fields]
                try:
                    c.execute(f"INSERT INTO pesticide ({col_names}) VALUES ({placeholders})", values)
                    inserted += 1
                except Exception as e:
                    errors.append(f"行{i+2}: {str(e)}")
        conn.commit()
    else:
        # Append mode: just add all rows
        batch = []
        for i, item in enumerate(rows_data):
            values = [item.get(f, "") for f in db_fields]
            batch.append(values)
            if len(batch) >= 1000:
                try:
                    c.executemany(f"INSERT INTO pesticide ({col_names}) VALUES ({placeholders})", batch)
                    inserted += len(batch)
                    conn.commit()
                except Exception as e:
                    errors.append(f"批次错误: {str(e)}")
                batch = []
        if batch:
            try:
                c.executemany(f"INSERT INTO pesticide ({col_names}) VALUES ({placeholders})", batch)
                inserted += len(batch)
                conn.commit()
            except Exception as e:
                errors.append(f"批次错误: {str(e)}")

    # Get updated count
    c.execute("SELECT COUNT(*) FROM pesticide")
    total_after = c.fetchone()[0]
    conn.close()

    return jsonify({
        "success": True,
        "mode": mode,
        "total_rows": len(rows_data),
        "inserted": inserted,
        "updated": updated,
        "skipped": skipped,
        "errors": errors[:50],
        "error_count": len(errors),
        "total_in_db": total_after,
        "matched_fields": list(col_map.keys()),
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug)
