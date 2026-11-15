import os
import sys
import pandas as pd
import json

sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"D:\Github\Zalo AI Challenge")

with open('data/public_test/questions.jsonl', 'r', encoding='utf-8') as f:
    questions = {json.loads(line)['id']: json.loads(line) for line in f}

with open('submissions/v3_0/submission.jsonl', 'r', encoding='utf-8') as f:
    v30 = {json.loads(line)['id']: json.loads(line) for line in f}

d7_qids = [qid for qid, s in v30.items() if s.get('type') != 'abstain' and questions.get(qid, {}).get('business_id') == 'dev_007']

df_d7 = pd.read_csv("data/public_test/data/dev_007/chi_tiet_hoa_don.csv", low_memory=False)

# Exclude summary rows
df_trans = df_d7[df_d7['Mã bill'].astype(str).str.startswith('ORD')].copy()
print(f"Total transaction rows in dev_007: {len(df_trans)}")
print("Unique 'Tiến độ' values in dev_007:", df_trans['Tiến độ'].unique())

for qid in d7_qids:
    q = questions[qid]
    sub = v30[qid]['answer']
    print(f"\n[{qid}] as_of: {q['as_of_date']} | sub: {sub} | {q['question']}")
    
    if qid == 'q_0f7d15097a8c':
        # "Quý 3/2025 quán bán được bnhiu đh?" (Q3 = July, Aug, Sept 2025)
        # Parse date
        df_trans['dt'] = pd.to_datetime(df_trans['Ngày giao dịch'], format='%d/%m/%Y', errors='coerce')
        q3_rows = df_trans[(df_trans['dt'].dt.year == 2025) & (df_trans['dt'].dt.month.isin([7, 8, 9]))]
        
        # Unique bills with Tien do == 'Xong':
        bills_xong = q3_rows[q3_rows['Tiến độ'] == 'Xong']['Mã bill'].nunique()
        # Unique bills with Tien do in ('Xong', 'Đang xử lý'):
        bills_active = q3_rows[q3_rows['Tiến độ'].isin(['Xong', 'Đang xử lý'])]['Mã bill'].nunique()
        # All unique bills:
        bills_all = q3_rows['Mã bill'].nunique()
        print(f"  Q3/2025 orders: 'Xong' only={bills_xong}, 'Xong'+'Đang xử lý'={bills_active}, all={bills_all}")

    elif qid == 'q_3d519482d665':
        # "Bữa nay quán bán được mấy đơn rồi?" as_of: 2026-04-10
        df_trans['dt'] = pd.to_datetime(df_trans['Ngày giao dịch'], format='%d/%m/%Y', errors='coerce')
        today_rows = df_trans[df_trans['dt'] == '2026-04-10']
        b_xong = today_rows[today_rows['Tiến độ'] == 'Xong']['Mã bill'].nunique()
        b_act = today_rows[today_rows['Tiến độ'].isin(['Xong', 'Đang xử lý'])]['Mã bill'].nunique()
        b_all = today_rows['Mã bill'].nunique()
        print(f"  2026-04-10 orders: 'Xong' only={b_xong}, 'Xong'+'Đang xử lý'={b_act}, all={b_all}")
