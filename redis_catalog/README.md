# Flask Product Catalog with Redis Cache

A MySQL-backed product catalog cached in Redis for 300 seconds. Cache hits avoid database queries; misses retrieve and cache products. Redis failures fall back to MySQL.

## Run on Windows PowerShell
Install Python and Docker Desktop, start Docker Desktop, and open this folder in a terminal.

```powershell
docker compose up -d --wait
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:DB_PORT="3307"
.\.venv\Scripts\python.exe app.py
```

MySQL uses port 3307 to avoid conflicts with XAMPP. Credentials in compose.yaml are local development defaults only. Do not expose the invalidation endpoint publicly without authentication.

## Test in another terminal
```powershell
curl.exe -X POST http://127.0.0.1:5000/cache/invalidate
curl.exe -i http://127.0.0.1:5000/products
curl.exe -i http://127.0.0.1:5000/products
docker compose exec redis redis-cli TTL catalog:products:v1
.\.venv\Scripts\python.exe benchmark.py
```
Expected first request: X-Cache: MISS. Second: HIT. TTL should be between 1 and 300 seconds immediately after caching. After five minutes or manual invalidation, the next request is a MISS. Benchmark prints actual mean latency and percentage reduction from 20 paired requests; improvement depends on the environment. No measured results are claimed in advance.

## API
- GET /products: JSON array of products, X-Cache header (HIT, MISS, BYPASS).
- POST /cache/invalidate: deletes cached catalog, returns deleted key count.
- GET /: endpoint discovery.

## Stop
`docker compose down` (keeps database data).
