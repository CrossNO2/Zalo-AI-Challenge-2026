import os
import sys
import sqlite3
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

# Check dev_001 questions
db1 = 'data/v2_0/canonical_database.sqlite' # let's check what sqlite has dev_001 or raw dev_001
print("Checking dev_001 source files in data/public_test/data/dev_001/:")
print(os.listdir('data/public_test/data/dev_001/'))

# Let's inspect dev_001 raw data
excel_dev1 = 'data/public_test/data/dev_001/So_chi_tiet_ban_hang.xlsx'
xl1 = pd.ExcelFile(excel_dev1)
print("dev_001 sheets:", xl1.sheet_names)

df_d1 = pd.read_excel(excel_dev1, sheet_name=0)
print("dev_001 columns:", list(df_d1.columns)[:10])
print(df_d1.head(3))

# Check q_08f075b54698: as_of: 2025-09-12 | ans: 14783 | "Từ đầu năm tới hết hnay tiệm có tổng cộng bnhiu đh rồi?"
# Let's check how many orders in 2025 up to 2025-09-12 vs whole year 2025!
