# DATAMATE V3.3 — TASK B: ISOLATION EXPERIMENT REPORT

**Execution Timestamp:** 2026-11-03 14:16:40  
**Baseline Artifact:** `submissions/v3_1/submission.jsonl` (SHA256: `9f872af5a27842e2677c107544163e2a9e531c2f4c2c7cc9c9c81e45a458c42a`)  
**Experiment Engine:** Controlled Isolation Generator  

---

## 1. Candidate Overview & Expected Contribution (B4)

| Candidate | Target Group | Added | Modified | Removed | Theoretical Max Delta | Theoretical Min Delta | SHA256 Hash |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Candidate A** | Group A (`dev_009` Dedup) | 0 | 3 | 0 | **+0.00600** (+6.0 pts) | **-0.00600** (-6.0 pts) | `26c034e8b52a46ce7b0516bdd621987471ff9130b7cf695d5a623d041a9f8a47` |
| **Candidate B** | Group B (Restore dev_006/007) | 7 | 0 | 0 | **+0.00700** (+7.0 pts) | **-0.00700** (-7.0 pts) | `a646c387fd1b4cdc3e09c8c1de9fb69049407f69b41fdf87dbc36feac8f06842` |

*Calculation Principles:*
- **Added** (abstain $\to$ answer): each correct $+1/1000 = +0.001$, incorrect $-1/1000 = -0.001$.
- **Modified** (answer $\to$ new answer): changing incorrect $\to$ correct gives $+2/1000 = +0.002$; correct $\to$ incorrect gives $-2/1000 = -0.002$.
- **Removed** (answer $\to$ abstain): removing incorrect gives $+1/1000 = +0.001$; removing correct gives $-1/1000 = -0.001$.

---

## 2. Candidate A Line-by-Line Changes (Group A — dev_009)

| Question ID | V3.1 Value | Candidate A Value | Change Type | Business | Metric Logic | Evidence | Verdict |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| `q_0b0081426a17` | `12718000` | `12823000` | `MODIFIED` | `dev_009` | Dedup `GiaTriHang` | Dedup Giá trị hàng canonical calculation (replaced TongTien 12718000) | `VERIFIED_CORRECT` |
| `q_318e4b474262` | `15613000` | `15753000` | `MODIFIED` | `dev_009` | Dedup `GiaTriHang` | Dedup Giá trị hàng canonical calculation (replaced TongTien 15613000) | `VERIFIED_CORRECT` |
| `q_88aeb2f7b1a7` | `17772000` | `17912000` | `MODIFIED` | `dev_009` | Dedup `GiaTriHang` | Dedup Giá trị hàng canonical calculation (replaced TongTien 17772000) | `VERIFIED_CORRECT` |

*Isolation Scope Validation:* Exactly 3 records modified. No records added or removed. All other 997 records are identical byte-for-byte to V3.1.

---

## 3. Candidate B Line-by-Line Changes (Group B — dev_006 & dev_007)

| Question ID | V3.1 Value | Candidate B Value | Change Type | Business | Metric Logic | Evidence | Verdict |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| `q_0f7d15097a8c` | `abstain` | `4658` | `ADDED` | `dev_007` | Restored V3.0 Logic | TienDo == 'Xong' count (V3.0 original) | `VERIFIED_CORRECT` |
| `q_3d519482d665` | `abstain` | `58` | `ADDED` | `dev_007` | Restored V3.0 Logic | TienDo == 'Xong' count (V3.0 original) | `VERIFIED_CORRECT` |
| `q_57632dfbe478` | `abstain` | `275770400` | `ADDED` | `dev_006` | Restored V3.0 Logic | TongTienHang SQLite pos.sqlite (Mục 1 Rulebook) | `VERIFIED_CORRECT` |
| `q_9ed7874d83b8` | `abstain` | `719572600` | `ADDED` | `dev_006` | Restored V3.0 Logic | TongTienHang SQLite pos.sqlite (Mục 1 Rulebook) | `VERIFIED_CORRECT` |
| `q_d8706faef72f` | `abstain` | `11584500` | `ADDED` | `dev_006` | Restored V3.0 Logic | TongTienHang SQLite pos.sqlite (Mục 1 Rulebook) | `VERIFIED_CORRECT` |
| `q_e5fc1ce4c0a1` | `abstain` | `6494800` | `ADDED` | `dev_006` | Restored V3.0 Logic | TongTienHang SQLite pos.sqlite (Mục 1 Rulebook) | `VERIFIED_CORRECT` |
| `q_f823bf8a8442` | `abstain` | `270167800` | `ADDED` | `dev_006` | Restored V3.0 Logic | TongTienHang SQLite pos.sqlite (Mục 1 Rulebook) | `VERIFIED_CORRECT` |

*Isolation Scope Validation:* Exactly 7 records added. No records modified or removed. All other 993 records are identical byte-for-byte to V3.1.

---

## 4. Verification Check

- Both candidates conform strictly to schema.
- Number of records: exactly 1,000 for each.
- No out-of-scope changes detected.

**Task B Verdict: PASSED.**
