import os
import sys
import sqlite3
import json

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

conn = sqlite3.connect("file:data/v2_1/canonical_v2_1.db?mode=ro", uri=True)
cur = conn.cursor()

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v3_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v30 = {json.loads(line)['id']: json.loads(line) for line in f}

wp1_ids = ['q_02feb595d6b7', 'q_08f075b54698', 'q_18b0cb2e9c4c', 'q_4f77d67fdf9c', 
           'q_585664a97754', 'q_617cccfd98d1', 'q_625ec1abde64', 'q_6cd986ac9717', 
           'q_8fef6f1e6ff0', 'q_9b5377726889', 'q_b2bbe9c1e9fc', 'q_b3c5bd56d757', 
           'q_b723bbe29e20', 'q_b963dcade0d3', 'q_cc69cb411f24', 'q_dec759a2f085']

print("Distinct order_status in dev_001:")
print(cur.execute("SELECT DISTINCT order_status FROM slv_dev_001_sales").fetchall())
print("Sample row in dev_001:")
print(cur.execute("SELECT * FROM slv_dev_001_sales LIMIT 2").fetchall())
for qid in wp1_ids:
    q = questions[qid]
    sub_ans = v30[qid]['answer']
    print(f"\n[{qid}] ({q['business_id']}) as_of: {q['as_of_date']} | sub: {sub_ans} | {q['question']}")
    
    # dev_001
    if q['business_id'] == 'dev_001':
        if qid == 'q_08f075b54698':
            # "Từ đầu năm tới hết hnay tiệm có tổng cộng bnhiu đh rồi?" as_of: 2025-09-12
            # 1) YTD up to 2025-09-12 completed:
            res_ytd = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_001_sales WHERE order_date >= '2025-01-01' AND order_date <= '2025-09-12' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
            print(f"  Calculations: YTD completed={res_ytd}")
            
        elif qid == 'q_18b0cb2e9c4c':
            res = cur.execute("""
                SELECT COUNT(*) FROM (
                    SELECT order_id, SUM(line_total) as tot
                    FROM slv_dev_001_sales
                    WHERE order_date LIKE '2025-08%' AND order_status IN ('Hoàn thành', 'đã xong')
                    GROUP BY order_id
                    HAVING tot >= 180000
                )
            """).fetchone()[0]
            print(f"  Completed orders >= 180k: {res}")
            
        elif qid == 'q_4f77d67fdf9c':
            res = cur.execute("""
                SELECT COUNT(*) FROM (
                    SELECT order_date, SUM(line_total) as tot
                    FROM slv_dev_001_sales
                    WHERE order_date LIKE '2025-11%' AND order_status IN ('Hoàn thành', 'đã xong')
                    GROUP BY order_date
                    HAVING tot >= 9500000
                )
            """).fetchone()[0]
            print(f"  Days with rev >= 9.5m: {res}")
            
        elif qid == 'q_625ec1abde64':
            res = cur.execute("SELECT SUM(line_total) FROM slv_dev_001_sales WHERE order_date = '2026-06-26' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
            print(f"  Completed rev on 2026-06-26: {res}")
            
        elif qid == 'q_8fef6f1e6ff0':
            res = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_001_sales WHERE order_date = '2026-02-20' AND order_status IN ('Hoàn thành', 'đã xong')").fetchone()[0]
            print(f"  Completed orders on 2026-02-20: {res}")
            
        elif qid == 'q_b3c5bd56d757':
            res = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_001_sales WHERE order_date LIKE '2026-05%' AND order_status IN ('khách hủy', 'Đã hủy đơn')").fetchone()[0]
            print(f"  Cancelled orders 5/2026: {res}")
            
        elif qid == 'q_b723bbe29e20':
            res = cur.execute("""
                SELECT COUNT(*) FROM (
                    SELECT order_id, SUM(line_total) as tot
                    FROM slv_dev_001_sales
                    WHERE order_date LIKE '2025-11%' AND order_status IN ('Hoàn thành', 'đã xong')
                    GROUP BY order_id
                    HAVING tot >= 400000
                )
            """).fetchone()[0]
            print(f"  Completed orders >= 400k: {res}")
            
        elif qid == 'q_b963dcade0d3':
            res = cur.execute("SELECT COUNT(DISTINCT order_id) FROM slv_dev_001_sales WHERE order_date LIKE '2026-04%' AND order_status IN ('khách hủy', 'Đã hủy đơn')").fetchone()[0]
            print(f"  Cancelled orders 4/2026: {res}")
