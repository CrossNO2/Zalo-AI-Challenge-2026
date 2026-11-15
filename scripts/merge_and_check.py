import os
import json

rootdir = r"D:\Github\Zalo AI Challenge"
baseline_path = os.path.join(rootdir, "submissions", "BASELINE_PORTAL_071.jsonl")
new_cand_path = os.path.join(rootdir, "reports", "surgical_strike", "cand_dev011_to_014.jsonl")
out_path = os.path.join(rootdir, "submissions", "BASELINE_PORTAL_091_CANDIDATE.jsonl")

baseline_ans = {}
baseline_abstain = {}
if os.path.exists(baseline_path):
    with open(baseline_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                o = json.loads(line)
                if o.get('type') != 'abstain':
                    baseline_ans[o['id']] = o
                else:
                    baseline_abstain[o['id']] = o

new_ans = {}
if os.path.exists(new_cand_path):
    with open(new_cand_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                o = json.loads(line)
                new_ans[o['id']] = o

print(f"Số câu trả lời trong Baseline 0.071: {len(baseline_ans)}")
print(f"Số câu trả lời mới tìm được (dev_011 - dev_014): {len(new_ans)}")

overlap_ids = set(baseline_ans.keys()).intersection(set(new_ans.keys()))
if overlap_ids:
    print(f"\nCẢNH BÁO: Phát hiện {len(overlap_ids)} câu trùng lặp!")
    for qid in overlap_ids:
        print(f"  - ID: {qid}")
        print(f"    Giá trị cũ: {baseline_ans[qid].get('answer')}")
        print(f"    Giá trị mới: {new_ans[qid].get('answer')}")
else:
    print("\nTuyệt vời! Không có câu hỏi nào trùng lặp. Sẵn sàng gộp file.")

# Gộp file
final_submission = []
for qid, ans in baseline_ans.items():
    final_submission.append(ans)

for qid, ans in new_ans.items():
    if qid not in overlap_ids: # An toàn, nếu trùng sẽ ưu tiên baseline (cần review nếu có trùng)
        final_submission.append(ans)

# Những câu còn lại chuyển thành abstain
all_qids = set(baseline_ans.keys()).union(set(baseline_abstain.keys()))
for qid in all_qids:
    if qid not in baseline_ans and qid not in new_ans:
        final_submission.append({"id": qid, "type": "abstain"})

if not overlap_ids:
    with open(out_path, 'w', encoding='utf-8') as f:
        for ans in final_submission:
            f.write(json.dumps(ans, ensure_ascii=False) + "\n")
    print(f"\nĐã tạo file submission mới với {len(baseline_ans) + len(new_ans)} câu trả lời.")
    print(f"File lưu tại: {out_path}")
    print("Vui lòng lấy file này nộp lên Portal!")
