import sqlite3
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur = conn.cursor()

print("Schema of tra_hang:")
for row in cur.execute("PRAGMA table_info(tra_hang)"):
    print(row)

print("\nSample tra_hang rows:")
df_tra = pd.read_sql("SELECT * FROM tra_hang LIMIT 10", conn)
print(df_tra.to_string())

print("\nCount of tra_hang:", cur.execute("SELECT COUNT(*) FROM tra_hang").fetchone()[0])

print("\nTinhTrang distinct values in don_hang:")
print(pd.read_sql("SELECT TinhTrang, COUNT(*) FROM don_hang GROUP BY TinhTrang", conn).to_string())
