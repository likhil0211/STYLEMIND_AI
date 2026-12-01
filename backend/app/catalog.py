"""Catalog loading, validation, de-duplication and search (stdlib only)."""
import csv, json
from pathlib import Path

REQUIRED = ["id", "title", "brand", "category", "price", "tier", "url"]
TIERS = {"similar", "budget", "premium"}
DATA = Path(__file__).resolve().parent.parent / "data"

def import_csv(path):
    """Return (valid_products, error_messages). Skips bad rows and duplicates."""
    products, errors, ids, urls = [], [], set(), set()
    with open(path, newline="", encoding="utf-8") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            miss = [k for k in REQUIRED if not (row.get(k) or "").strip()]
            if miss:
                errors.append(f"row {n}: missing {', '.join(miss)}"); continue
            try:
                price = float(row["price"])
                if price <= 0: raise ValueError
            except ValueError:
                errors.append(f"row {n}: invalid price"); continue
            if row["tier"] not in TIERS:
                errors.append(f"row {n}: invalid tier"); continue
            if row["id"] in ids or row["url"] in urls:
                errors.append(f"row {n}: duplicate"); continue
            ids.add(row["id"]); urls.add(row["url"])
            products.append({
                "id": row["id"], "title": row["title"].strip(), "brand": row["brand"].strip(),
                "category": row["category"].strip().lower(), "price": price, "tier": row["tier"],
                "color": (row.get("color") or "").lower(), "style": row.get("style") or "",
                "retailer": row.get("retailer") or "", "url": row["url"],
                "demo": (row.get("demo") or "").lower() == "true"})
    return products, errors

def load_products(path=None):
    p = Path(path) if path else DATA / "products.json"
    if p.exists():
        return json.loads(p.read_text())
    return import_csv(DATA / "sample_products.csv")[0]

def search(products, categories=None, tier=None, max_price=None, q=None, sort="match"):
    out = []
    for p in products:
        if categories and p["category"] not in categories: continue
        if tier and p["tier"] != tier: continue
        if max_price is not None and p["price"] > max_price: continue
        if q and q.lower() not in f'{p["title"]} {p["brand"]} {p["style"]} {p["color"]}'.lower(): continue
        out.append(p)
    if sort == "lo": out.sort(key=lambda p: p["price"])
    elif sort == "hi": out.sort(key=lambda p: -p["price"])
    return out
