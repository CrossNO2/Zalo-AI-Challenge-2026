# DATAMATE V3.0 — PARAMETERIZED QUERY TEMPLATE CATALOG

**Date:** 2026-11-03  
**Status:** COMPLETE & INDEPENDENTLY VERIFIED  
**Security Standard:** Strict Parameterization, Zero Untrusted SQL Execution  

---

## 1. Catalog of Approved Query Templates

### Template 1: `T_AGG_PERIOD_REVENUE`
- **Supported Intents:** `SUM`, `FILTERED_AGGREGATION`, `MONTHLY_LOOKUP`, `DAILY_LOOKUP`, `QUARTERLY_LOOKUP`
- **Metric Dependencies:** `gross_revenue` (Rulebook §1 Line 15)
- **Parameterized SQL:**
  ```sql
  SELECT SUM({metric_column})
  FROM {table_name}
  WHERE {date_column} >= :start_date 
    AND {date_column} <= :end_date
    AND {status_column} NOT IN ('cancelled', 'returned')
    {additional_business_exclusions}
  ```
- **Validation Constraints:** Result must be non-negative integer VND. If NULL, return 0 or abstain based on business rules.

### Template 2: `T_AGG_ORDER_COUNT`
- **Supported Intents:** `COUNT`, `FILTERED_AGGREGATION`, `PERIOD_LOOKUP`
- **Metric Dependencies:** `completed_order_count`, `cancelled_order_count`
- **Parameterized SQL:**
  ```sql
  SELECT COUNT(DISTINCT {order_id_column})
  FROM {table_name}
  WHERE {date_column} >= :start_date 
    AND {date_column} <= :end_date
    AND {status_column} = :target_status
  ```
- **Validation Constraints:** Result must be an integer $\ge 0$.

### Template 3: `T_AGG_PRODUCT_QUANTITY`
- **Supported Intents:** `SUM`, `PRODUCT_LOOKUP`
- **Metric Dependencies:** `product_quantity`
- **Parameterized SQL:**
  ```sql
  SELECT SUM({quantity_converted_column})
  FROM {detail_table} c
  JOIN {order_table} o ON c.{order_id_column} = o.{order_id_column}
  WHERE c.{product_id_column} = :sku
    AND o.{date_column} >= :start_date 
    AND o.{date_column} <= :end_date
    AND o.{status_column} NOT IN ('cancelled', 'returned')
  ```
- **Validation Constraints:** Result must be an integer count $\ge 0$.

### Template 4: `T_THRESHOLD_DAYS`
- **Supported Intents:** `COUNT`, `GROUP_BY`, `THRESHOLD_AGGREGATION`
- **Parameterized SQL:**
  ```sql
  SELECT COUNT(*) FROM (
      SELECT substr({date_column}, 1, 10), SUM({metric_column}) as daily_val
      FROM {table_name}
      WHERE {date_column} >= :start_date 
        AND {date_column} <= :end_date
        AND {status_column} NOT IN ('cancelled', 'returned')
      GROUP BY substr({date_column}, 1, 10)
      HAVING daily_val >= :threshold
  )
  ```
- **Validation Constraints:** Count of days $\ge 0$ and $\le$ total days in interval.

### Template 5: `T_MAX_REVENUE_DATE`
- **Supported Intents:** `TOP_K`, `DATE_LOOKUP`
- **Parameterized SQL:**
  ```sql
  SELECT substr({date_column}, 1, 10) as dt, SUM({metric_column}) as total_rev
  FROM {table_name}
  WHERE {date_column} >= :start_date 
    AND {date_column} <= :end_date
    AND {status_column} NOT IN ('cancelled', 'returned')
  GROUP BY substr({date_column}, 1, 10)
  ORDER BY total_rev DESC, dt ASC
  LIMIT 1
  ```
- **Validation Constraints:** Output must be valid date string `"YYYY-MM-DD"`.
