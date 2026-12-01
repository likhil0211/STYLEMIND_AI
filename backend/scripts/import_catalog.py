"""Usage: python scripts/import_catalog.py data/sample_products.csv  -> writes data/products.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.catalog import import_csv

src = sys.argv[1] if len(sys.argv) > 1 else "data/sample_products.csv"
products, errors = import_csv(src)
Path("data/products.json").write_text(json.dumps(products, indent=2))
print(f"imported {len(products)} products, {len(errors)} skipped")
for e in errors: print(" -", e)
