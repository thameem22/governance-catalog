# Domain Data Catalog

MIT-licensed FastAPI catalog where **domain owners** register data products and physical
data assets (Postgres, API, files, …), then govern who can see private datasets.

No Docker. Run the API against a local Postgres with Python 3.12+.

## Model

| Entity | Role |
|--------|------|
| **Domain** | Ownership boundary; owners/stewards manage catalog objects |
| **Data product** | Business-facing product in a domain |
| **Reference product** | Shared / master-style product |
| **Dataset** | Logical dataset under a data or reference product |
| **Data asset** | Physical source (`postgres`, `api`, `file`, `s3`, …) |
| **Data product component** | Composition unit linking product ↔ dataset/asset |
| **Logical → physical mapping** | Maps logical paths to asset locations |
| **Dataset grant / access request** | Governance for private datasets |

Governance (private flag, request/accept, grants) is adapted from the FairDataHive
access pattern, but uses a **grants table** instead of large `access_rights` arrays.

## Prerequisites

- Python 3.12+
- PostgreSQL 14+ (local install; create DB/user yourself)

```sql
CREATE USER catalog WITH PASSWORD 'catalog';
CREATE DATABASE domain_catalog OWNER catalog;
```

## Setup (no Docker)

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements-dev.txt
cp .env.example .env
# edit DATABASE_URL if needed

alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs

With `DEV_AUTH_ENABLED=true`, every request runs as `DEV_AUTH_SUB`.
Otherwise pass `X-User-Sub` (and optional `X-User-Name`).

## Tests

Unit/API tests use in-memory SQLite — no Postgres required:

```bash
pytest
```

## Example flow

1. `POST /api/v1/domains` — create domain  
2. `POST .../data-products` and `POST .../assets` — register product + Postgres/API asset  
3. `POST .../datasets` — register dataset under the product (`is_private: true`)  
4. `POST .../mappings` — map logical fields to physical paths  
5. `POST .../components` — attach components on the data product  
6. Consumer `POST /api/v1/access/requests` → owner `.../accept` → grant row created  

Public published datasets appear on `GET /api/v1/catalog/datasets`.

## License

MIT — see [LICENSE](LICENSE).
