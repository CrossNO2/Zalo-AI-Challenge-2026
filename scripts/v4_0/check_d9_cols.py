import sys
import json

sys.stdout.reconfigure(encoding="utf-8")

with open('submissions/v2_0/submission.jsonl', 'r') as f:
    v20 = {json.loads(l)['id']: json.loads(l) for l in f}
print("q_8620011d3670 in V2.0:", v20.get('q_8620011d3670'))

with open('submissions/v2_6/submission.jsonl', 'r') as f:
    v26 = {json.loads(l)['id']: json.loads(l) for l in f}
print("q_8620011d3670 in V2.6:", v26.get('q_8620011d3670'))

with open('submissions/v3_0/submission.jsonl', 'r') as f:
    v30 = {json.loads(l)['id']: json.loads(l) for l in f}
print("q_8620011d3670 in V3.0:", v30.get('q_8620011d3670'))
