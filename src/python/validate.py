import csv, json

def run_validation():
    seen = set()
    clean, rejected = [], []

    with open("data/raw/server_metrics.csv", "r", encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            sid = (row.get("server_id") or "").strip()
            ts = (row.get("timestamp") or "").strip()
            if not sid or (sid, ts) in seen:
                rejected.append({"row": idx, "reason": "MISSING_OR_DUPLICATE_KEY", "data": row})
                continue
            try:
                cpu = float(row["cpu_pct"])
                ram = int(row["ram_mb"])
                temp = float(row["temp_c"])
                if not (0.0 <= cpu <= 100.0 and 0 <= ram <= 65536 and 0.0 <= temp <= 120.0):
                    raise ValueError("OUT_OF_PHYSICAL_BOUNDS")
            except (ValueError, TypeError) as e:
                rejected.append({"row": idx, "reason": str(e), "data": row})
                continue

            seen.add((sid, ts))
            clean.append([sid, ts, cpu, ram, temp])

    with open("data/processed/clean_metrics.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["server_id", "timestamp", "cpu_pct", "ram_mb", "temp_c"])
        writer.writerows(clean)

    with open("data/quarantine/rejected.jsonl", "w") as f:
        for item in rejected:
            f.write(json.dumps(item) + "\n")

if __name__ == "__main__":
    run_validation()
