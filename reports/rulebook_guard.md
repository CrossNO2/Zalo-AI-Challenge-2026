# Rulebook guard — Task 04

## Public vs train rulebook

- Train rulebook: 18,515 bytes, SHA-256 `740267bc...723d113`.
- Public rulebook: 23,816 bytes, SHA-256 `959ebb63...9510e10`.
- They are **not byte-identical**.

Differences are mostly new sections for public-only business types:
`Mẹ và bé`, `Sửa xe`, `Cửa hàng điện thoại`, plus extra ranking/time rules.

## Dependency clauses for the three enabled routes

Exact table rows compared by key:

| dependency row | train vs public |
|---|---|
| Đơn tính vào doanh thu | **same** |
| Đơn bị huỷ | **same** |
| Số đơn | same |
| Doanh thu một đơn | same |
| Tỉ lệ đơn huỷ trong kỳ | same |
| Ngày X, hôm nay, hôm qua | same |
| Tháng M/Y | same |

So PERCENT and CANCEL_COUNT dependencies are identical.

## One new public rule affects PEAK_DAY semantics

Public adds:

> Ngày đắt khách nhất = ngày có **nhiều đơn nhất** trong kỳ.

The engine’s PEAK_DAY is “max revenue day”. Therefore a question using
`đắt khách` must not be answered by the revenue peak.

Guard added in `engine.answer`:

```python
if PEAK_RE.search(fq):
    if re.search(r"dat khach", fq):
        return None, ev
```

No v1 Public answer was a `đắt khách` peak question, so this does not change the
v3-safe output. It protects future/public variants.

## Runtime fingerprint guard

`engine_v5/dm/rulebook_guard.py` extracts the dependency rows and hashes them.
Missing/changed rows disable the dependent route.

The module is implemented and unit-tested against both rulebooks, but it is not
baked into v3-safe (no v4 was built because the model-filter merge condition was
not met). It is ready for the next image build.

## Immediate answer

**Rulebook public is different from train as a document, but the three v1
dependency clauses are unchanged.** The only semantic addition touching an
enabled route is `đắt khách`, now explicitly abstained. No stop condition
triggered.
