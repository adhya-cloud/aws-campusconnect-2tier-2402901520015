"""Load the bundled legacy CSV into the CampusConnect MySQL target."""
import csv
import os
from pathlib import Path

import mysql.connector

csv_path = Path(__file__).resolve().parents[1] / "legacy_students.csv"
conn = mysql.connector.connect(
    host=os.environ["DB_HOST"], user=os.getenv("DB_USER", "admin"),
    password=os.environ["DB_PASSWORD"], database=os.getenv("DB_NAME", "studentdb"),
    port=int(os.getenv("DB_PORT", "3306")),
)
cur = conn.cursor()
cur.execute("""CREATE TABLE IF NOT EXISTS students (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id VARCHAR(30) NOT NULL UNIQUE,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  course VARCHAR(120) NOT NULL DEFAULT '',
  photo_filename VARCHAR(255) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")
with csv_path.open(newline="", encoding="utf-8") as source:
    rows = list(csv.DictReader(source))
cur.executemany(
    "INSERT INTO students (student_id, full_name, email, course) VALUES (%s, %s, %s, %s) "
    "ON DUPLICATE KEY UPDATE full_name=VALUES(full_name), email=VALUES(email), course=VALUES(course)",
    [(row["student_id"], row["full_name"], row["email"], row["course"]) for row in rows],
)
conn.commit()
cur.execute("SELECT COUNT(*) FROM students")
print(f"CSV rows loaded: {len(rows)}; target table rows: {cur.fetchone()[0]}")
cur.close()
conn.close()
