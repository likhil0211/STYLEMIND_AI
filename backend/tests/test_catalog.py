import sys, tempfile, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.catalog import import_csv, search
from app.ai import DemoProvider, get_provider

P, errs = import_csv(Path(__file__).parent.parent / "data" / "sample_products.csv")
assert len(P) == 6 and not errs
assert [p["category"] for p in search(P, ["shoes"])] == ["shoes"]
assert all(p["price"] <= 4000 for p in search(P, max_price=4000))
assert search(P, sort="lo")[0]["price"] == 1200
assert search(P, tier="premium")[0]["id"] == "1"
bad = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
bad.write("id,title,brand,category,price,tier,url\n1,A,B,top,10,budget,u1\n1,A,B,top,10,budget,u1\n2,,B,top,10,budget,u2\n3,C,B,top,-5,budget,u3\n"); bad.close()
p2, e2 = import_csv(bad.name); os.unlink(bad.name)
assert len(p2) == 1 and len(e2) == 3, (p2, e2)
os.environ.pop("OPENAI_API_KEY", None)
assert isinstance(get_provider(), DemoProvider) and not get_provider().live
print("all tests passed")
