# Stylemind AI (demo build)

## Status
| Part | State |
|---|---|
| `frontend/index.html`: upload, preview, validation, sample detection, filters, sort, wardrobe (localStorage) | Working standalone, **demo data** |
| `backend/` FastAPI: `/health`, `/api/analyze`, `/api/search`, upload validation, rate limit, CORS | Written, **not wired to the frontend** |
| `app/ai.py`: demo provider and OpenAI vision provider | Demo tested; OpenAI needs your key, untested |
| Catalog CSV importer (validation, de-duplication) | Tested |
| `supabase/migrations/001_init.sql` with RLS | Written, never run against a database |
| Auth, crop, history, assistant, admin, analytics, embeddings, Next.js | **Not built** |

## Run
- Frontend: `cd frontend && python -m http.server 8080`
- Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --port 8000`
- Catalog: `cd backend && python scripts/import_catalog.py data/sample_products.csv`
- Tests: `cd backend && python tests/test_catalog.py`

Copy `.env.example` to `.env` and export the values. Never put keys in frontend code.

## API
- `GET /health`
- `POST /api/analyze`: multipart `image`, returns `{provider, live_ai, items[]}`
- `GET /api/search?categories=shoes,bag&tier=budget&max_price=5000&q=white&sort=lo|hi|match`

Demo mode never analyses images; sample items and products carry `demo: true`.
