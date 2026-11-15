import sqlite3
import pandas as pd
import sys

sys.stdout.reconfigure(encoding="utf-8")

conn = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
print(pd.read_sql("SELECT * FROM don_hang LIMIT 2", conn).to_dict(orient="records"))
