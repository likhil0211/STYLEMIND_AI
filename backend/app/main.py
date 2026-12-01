import os, time
from collections import defaultdict, deque
from typing import Optional
from fastapi import FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from .ai import get_provider
from .catalog import load_products, search

MAX_BYTES = 8 * 1024 * 1024
RATE, WINDOW = int(os.getenv("RATE_LIMIT_PER_MIN", "20")), 60
hits = defaultdict(deque)

app = FastAPI(title="Stylemind API")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:8080").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])
PRODUCTS = load_products()

def sniff(b: bytes):
    if b[:3] == b"\xff\xd8\xff": return "image/jpeg"
    if b[:8] == b"\x89PNG\r\n\x1a\n": return "image/png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "image/webp"

def limit(req: Request):
    q, now = hits[req.client.host if req.client else "x"], time.time()
    while q and now - q[0] > WINDOW: q.popleft()
    if len(q) >= RATE: raise HTTPException(429, "Too many requests")
    q.append(now)

@app.get("/health")
def health():
    p = get_provider()
    return {"ok": True, "provider": p.name, "live_ai": p.live, "products": len(PRODUCTS)}

@app.post("/api/analyze")
async def analyze(req: Request, image: UploadFile = File(...)):
    limit(req)
    data = await image.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES: raise HTTPException(413, "Max 8 MB")
    mime = sniff(data)
    if not mime: raise HTTPException(415, "Use JPG, PNG or WEBP")
    p = get_provider()
    try:
        items = p.detect(data, mime)
    except Exception:
        raise HTTPException(502, "AI provider failed")
    return {"provider": p.name, "live_ai": p.live, "items": items}

@app.get("/api/search")
def find(req: Request, categories: Optional[str] = None, tier: Optional[str] = None,
         max_price: Optional[float] = Query(None, ge=0), q: Optional[str] = Query(None, max_length=80),
         sort: str = "match"):
    limit(req)
    cats = [c for c in (categories or "").split(",") if c] or None
    res = search(PRODUCTS, cats, tier, max_price, q, sort)
    return {"count": len(res), "demo_data": any(p["demo"] for p in res), "products": res}
