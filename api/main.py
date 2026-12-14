import os, sqlite3
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Server Health AI API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
API_TOKEN = os.getenv("API_TOKEN", "dev-secret-token")

@app.get("/api/v1/metrics")
def get_metrics(x_api_key: str = Header(default="dev-secret-token")):
    if x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid API Token")
    conn = sqlite3.connect("data/server_health.db")
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM server_metrics ORDER BY timestamp DESC LIMIT 50").fetchall()
    conn.close()
    return [dict(r) for r in reversed(rows)]
