# EXP_007: ROOT CAUSE AUDIT REPORT
**Target:** Entity Matching Hardening & Precision Failure Analysis  
**Evaluator:** Gemini Local (Local Execution Owner)  
**Date:** 2026-11-03  
**Status:** AUDIT COMPLETE — ROOT CAUSES LOCATED & CONFIRMED  

---

## 1. Executive Summary

This audit investigates the 5 failure modes identified during `EXP_006` cross-store validation:
1. `ADV_02_SIM_02`: `Matcha latte (M)` mistakenly matched to `Latte (M)`.
2. `ADV_03_SIZE_01`: Failed to recognize `Latte size M` against `Latte (M)`.
3. `ADV_03_SIZE_02`: Failed to recognize `Latte size L` against `Latte (L)`.
4. `ADV_06_ALIAS_01`: Under-specified query `Dây điện Cadivi` failed to classify as `AMBIGUOUS`.
5. `ADV_06_ALIAS_02`: Under-specified query `Latte` failed to classify as `AMBIGUOUS`.

---

## 2. Code Trace & Failure Loci in Repository

The legacy matching logic evaluated during `EXP_005` and `EXP_006` originated in `experiments/e2e_public/run_public_e2e.py` and was mirrored in experimental harnesses:

### A. Product Name Normalization Function
- **File:** `experiments/e2e_public/run_public_e2e.py`
- **Function:** `normalize_text(s: str) -> str` (Lines 43–48)
- **Code:**
  ```python
  def normalize_text(s: str) -> str:
      if not s:
          return ""
      s_norm = remove_accents(str(s).lower())
      s_norm = re.sub(r"[^\w\s\(\)\+\-\./]", " ", s_norm)
      return " ".join(s_norm.split())
  ```
- **Flaw:** Retains parentheses `(` and `)` as literal characters. Therefore, catalog item `'Latte (M)'` normalized to `"latte (m)"`, producing the single token `"(m)"`. When user queries type `"Latte size M"`, the query tokens are `{"latte", "size", "m"}`. The token subset condition `{"latte", "(m)"}.issubset(...)` fails because `"(m)"` != `"m"`.

### B. Entity Matching Function & Call Trace
- **File:** `experiments/e2e_public/run_public_e2e.py`
- **Class/Method:** `EntityResolver.resolve_item` (Lines 242–330)
- **Call Trace:**
  `DiagnosticEngine.execute_question` (Line 664 for T06, Line 710 for T13) $\to$ `EntityResolver.resolve_item(qtext, bid, store_mgr)`.

### C. Current Substring Condition & Catalog Traversal Order (Root Cause of `ADV_02_SIM_02`)
- **Locus:** Lines 267–282:
  ```python
  # 1. Exact original match
  for item in catalog:
      raw = item["raw_name"]
      if raw and raw.lower() in query_text.lower():
          ...
          return {"status": "MATCHED", "matched_item": item, ...}
  ```
- **Flaw:** 
  1. Catalog traversal was arbitrary (in insertion order from Excel/SQLite).
  2. Character substring check `raw.lower() in query_text.lower()` has NO word boundaries.
  3. When `'Latte (M)'` preceded `'Matcha latte (M)'` in `biz_106`, `"latte (m)"` is a literal substring of `"matcha latte (m)"`.
  4. The loop executed an early return, greedily selecting `'Latte (M)'` and generating a catastrophic false-positive merge.

### D. Modifier Recognition Deficiencies (Root Cause of `ADV_03_SIZE_01`, `02`)
- **Locus:** Lines 223–237 (`_extract_modifiers`):
  ```python
  m_size = re.search(r"\b(size\s+[smlx]+|[smlx]\b|\([smlx]\))", t_low)
  if m_size:
      mods["size"] = m_size.group(1).replace("(", "").replace(")", "").strip()
  ```
- **Flaw:** 
  - For query `"Latte size M"`, `m_size.group(1)` captured `"size m"`, so `mods["size"] = "size m"`.
  - For catalog item `"Latte (M)"`, `m_size.group(1)` captured `"(m)"` $\to$ `"m"`.
  - When checking compatibility: `query_mods.get("size") != item_mods.get("size")` (`"size m"` != `"m"`), the check failed and rejected the item.

### E. Diagnostic Distinction Between `UNMATCHED` and `AMBIGUOUS` (Root Cause of `ADV_06_ALIAS_01`, `02`)
- **Locus:** Lines 285–330:
  ```python
  if tokens_item.issubset(tokens_q):
      matched_candidates.append(item)
  ...
  if len(matched_candidates) == 1:
      ...
  elif len(matched_candidates) > 1:
      return {"status": "AMBIGUOUS", ...}
  return {"status": "UNMATCHED", ...}
  ```
- **Flaw:**
  - Candidates were ONLY added if all tokens of the item were in the query.
  - When a query asked for `"Latte"` or `"Dây điện Cadivi"`, the modifiers (`(M)`, `CV 2.5`) were omitted.
  - Since the item tokens included the modifier tokens, `item["tokens"].issubset(q_tokens)` evaluated to `False`.
  - Zero candidates were added (`len == 0`), falling through to `UNMATCHED`.
  - While `UNMATCHED` safely produces an abstention on the portal (avoiding penalty), it masked the true diagnostic intent: the query referred to multiple existing items with missing distinguishing parameters.

---

## 3. Summary of Root Cause Audit

| Failure ID | Affected Store | Flawed Subsystem | Specific Mechanism | Severity |
| :--- | :---: | :--- | :--- | :---: |
| `ADV_02_SIM_02` | `biz_106` | Candidate Generation & Traversal | Naive substring `in` + early exit without length sorting | **CRITICAL** (False Merge) |
| `ADV_03_SIZE_01` | `biz_106` | Modifier Parsing & Lexical Normalization | Asymmetric size regex (`"size m"` vs `"m"`) & `()` token capture | Medium (Missed Match) |
| `ADV_03_SIZE_02` | `biz_106` | Modifier Parsing & Lexical Normalization | Asymmetric size regex (`"size l"` vs `"l"`) & `()` token capture | Medium (Missed Match) |
| `ADV_06_ALIAS_01` | `biz_115` | Sibling Ambiguity Classification | Full token subset requirement omits under-specified queries | Low (Diagnostic Gap) |
| `ADV_06_ALIAS_02` | `biz_106` | Sibling Ambiguity Classification | Full token subset requirement omits under-specified queries | Low (Diagnostic Gap) |

All 5 mechanisms have been fully traced to exact code lines and behavior. No shared production candidate code was modified during this audit.
