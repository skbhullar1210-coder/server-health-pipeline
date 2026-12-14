import csv, random
from datetime import datetime, timedelta

with open("data/raw/server_metrics.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["server_id", "timestamp", "cpu_pct", "ram_mb", "temp_c"])
    base = datetime(2026, 12, 14, 10, 0, 0)
    for i in range(100):
        ts = (base + timedelta(minutes=i)).isoformat() + "Z"
        cpu = round(random.uniform(15.0, 45.0), 2)
        ram = random.randint(2048, 8192)
        temp = round(random.uniform(40.0, 62.0), 1)
        if i in (25, 60, 85):
            cpu, temp = 98.7, 89.5
        writer.writerow(["srv-01", ts, cpu, ram, temp])
    writer.writerow(["", "2026-12-14T12:00:00Z", 30.0, 4096, 50.0])
    writer.writerow(["srv-01", "2026-12-14T12:01:00Z", -15.0, 4096, 50.0])
    writer.writerow(["srv-01", "2026-12-14T12:02:00Z", "N/A", 4096, 50.0])
