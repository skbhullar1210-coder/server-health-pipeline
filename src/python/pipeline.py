import csv, json, sqlite3, subprocess, time, uuid
from datetime import datetime, timezone
from sklearn.ensemble import IsolationForest
from validate import run_validation

RUN_ID = f"run_{uuid.uuid4().hex[:6]}"
DB_PATH = "data/server_health.db"

def log_event(step, status, duration_ms, details=""):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": RUN_ID,
        "step": step,
        "status": status,
        "duration_ms": duration_ms,
        "details": details
    }
    with open("logs/pipeline.jsonl", "a") as f:
        f.write(json.dumps(entry) + "\n")

def run_c_with_retries(cmd, retries=3):
    for attempt in range(1, retries + 1):
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0:
            return
        time.sleep(2 ** (attempt - 1))
    raise RuntimeError(f"C binary failed: {res.stderr}")

def main():
    t0 = time.time()
    run_validation()
    log_event("validate_data", "SUCCESS", int((time.time() - t0) * 1000))

    t0 = time.time()
    run_c_with_retries(["./src/c/analyze_metrics", "data/processed/clean_metrics.csv", "data/processed/features.csv"])
    log_event("c_feature_compute", "SUCCESS", int((time.time() - t0) * 1000))

    t0 = time.time()
    with open("data/processed/features.csv") as f:
        rows = list(csv.DictReader(f))
    X = [[float(r["cpu_pct"]), float(r["temp_c"]), float(r["rolling_cpu"])] for r in rows]
    preds = IsolationForest(contamination=0.05, random_state=42).fit_predict(X)
    log_event("ml_inference", "SUCCESS", int((time.time() - t0) * 1000), f"Processed {len(rows)} rows")

    t0 = time.time()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS server_metrics (
            server_id TEXT,
            timestamp TEXT,
            cpu_pct REAL,
            ram_mb INTEGER,
            temp_c REAL,
            rolling_cpu REAL,
            is_anomaly INTEGER,
            PRIMARY KEY (server_id, timestamp)
        )
    """)
    for row, pred in zip(rows, preds):
        conn.execute("""
            INSERT OR REPLACE INTO server_metrics VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (row["server_id"], row["timestamp"], float(row["cpu_pct"]),
              int(row["ram_mb"]), float(row["temp_c"]), float(row["rolling_cpu"]),
              1 if pred == -1 else 0))
    conn.commit()
    conn.close()
    log_event("sqlite_load", "SUCCESS", int((time.time() - t0) * 1000))

if __name__ == "__main__":
    main()
