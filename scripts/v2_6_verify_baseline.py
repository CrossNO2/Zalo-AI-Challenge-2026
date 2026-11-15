import hashlib
h = hashlib.sha256()
with open("submissions/v2_5/submission.jsonl", "rb") as f:
    while chunk := f.read(65536):
        h.update(chunk)
sha = h.hexdigest()
expected = "3e5315fa7dbffa7d1f210bf2cf8cdbb5da0579d5e141595bf79b029177d82b8e"
print(f"Actual:   {sha}")
print(f"Expected: {expected}")
print(f"Match:    {sha == expected}")
assert sha == expected
