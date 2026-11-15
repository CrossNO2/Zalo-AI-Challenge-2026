import sqlite3

conn = sqlite3.connect("colab_submission_pack/public_test_inference.db")
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%dev_001%'")
print(cur.fetchall())
