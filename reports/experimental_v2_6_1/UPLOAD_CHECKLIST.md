# DATAMATE — EXPERIMENTAL SUBMISSION V2.6.1 UPLOAD CHECKLIST

**Target Release:** Experimental Submission V2.6.1  
**File to Upload:** `D:\Github\Zalo AI Challenge\submissions\experimental_v2_6_1\submission.jsonl`  
**Expected SHA256:** `4bd5b831511cb2d0acca59dad950b93038b6f3ab65c11ca83efd3dfcaf7ec596`  

---

## Step 1: Pre-Upload Verification (Run in PowerShell)

Open PowerShell and verify the candidate file before uploading:

```powershell
# 1. Verify File Hash
Get-FileHash -Path "D:\Github\Zalo AI Challenge\submissions\experimental_v2_6_1\submission.jsonl" -Algorithm SHA256

# Expected Output:
# Hash: 4BD5B831511CB2D0ACCA59DAD950B93038B6F3AB65C11CA83EFD3DFCAF7EC596

# 2. Verify Line Count (Must be exactly 1000)
(Get-Content -Path "D:\Github\Zalo AI Challenge\submissions\experimental_v2_6_1\submission.jsonl").Count
# Expected Output: 1000
```

---

## Step 2: Portal Manual Upload Procedure

1. Log in to the official **Zalo AI Challenge** competition portal.
2. Navigate to the **Submission** section for the DataMate track.
3. Choose file:
   `D:\Github\Zalo AI Challenge\submissions\experimental_v2_6_1\submission.jsonl`
4. Enter submission description / notes:
   `DataMate V2.6.1 Experimental (115 verified substantive answers, 885 abstains, zero regressions)`
5. Click **Submit**.

---

## Step 3: Post-Upload Verification

1. Confirm that the portal displays:
   - File successfully received.
   - Status: `Scoring` / `Evaluating`.
2. Record the official portal feedback:
   - Official score received.
   - Any portal-reported schema or format warnings.
3. Compare the portal score with the internal estimate ($\text{PA} \approx +0.1150$).
4. Report back the official score to Technical Lead before proceeding to subsequent work packages.
