import sqlite3

conn = sqlite3.connect("data/v2_0/canonical_v2.db")
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')")
print([r[0] for r in cur.fetchall()])
