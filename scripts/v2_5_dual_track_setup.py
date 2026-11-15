import sys
import csv
import json
import re
from datetime import datetime
import openpyxl

sys.stdout.reconfigure(encoding="utf-8")

print("=== STARTING DUAL-TRACK VALIDATION FOR 19 WP3 CANDIDATES ===")

# List of 19 candidates
CANDIDATES = [
    # dev_007
    {"id": "q_77085d36e011", "business_id": "dev_007", "type": "number", "metric": "inventory_valuation"},
    {"id": "q_39f9f14db2a0", "business_id": "dev_007", "type": "number", "metric": "cancelled_orders_feb26"},
    {"id": "q_3cd196c4dc4d", "business_id": "dev_007", "type": "number", "metric": "cancelled_orders_jul26"},
    {"id": "q_4bb10819b3a3", "business_id": "dev_007", "type": "number", "metric": "cancelled_orders_mar25"},
    {"id": "q_0f7d15097a8c", "business_id": "dev_007", "type": "number", "metric": "completed_orders_q3_25"},
    {"id": "q_3d519482d665", "business_id": "dev_007", "type": "number", "metric": "completed_orders_day_2026_04_10"},
    {"id": "q_d0c41c37777e", "business_id": "dev_007", "type": "number", "metric": "chien_xao_qty_jan26"},
    {"id": "q_6a52cddced60", "business_id": "dev_007", "type": "number", "metric": "sun_ga_sales_aug26"},
    {"id": "q_6b6025944b9d", "business_id": "dev_007", "type": "number", "metric": "trung_chien_sales_jul25"},
    {"id": "q_99e67ed05dd8", "business_id": "dev_007", "type": "date", "metric": "max_day_jul26"},
    {"id": "q_e6ccb4744594", "business_id": "dev_007", "type": "date", "metric": "max_day_jan26"},
    # dev_008
    {"id": "q_78b932b4a560", "business_id": "dev_008", "type": "number", "metric": "inventory_valuation"},
    {"id": "q_4df5a9b089cd", "business_id": "dev_008", "type": "number", "metric": "completed_orders_ytd_2025_04_27"},
    {"id": "q_16ec75d6c8a4", "business_id": "dev_008", "type": "number", "metric": "completed_orders_ytd_2026_06_01"},
    {"id": "q_4df64734eb4d", "business_id": "dev_008", "type": "number", "metric": "orders_gte_410k_jan25"},
    {"id": "q_ffc8757f6b7d", "business_id": "dev_008", "type": "number", "metric": "orders_gte_1m_jul25"},
    {"id": "q_0e72ff8aa98e", "business_id": "dev_008", "type": "number", "metric": "orders_gte_1m1_may26"},
    {"id": "q_5217c0d650c8", "business_id": "dev_008", "type": "date", "metric": "max_day_apr25"},
    {"id": "q_fa29edc5f8ab", "business_id": "dev_008", "type": "date", "metric": "max_day_oct25"},
]

print(f"Total candidates to validate: {len(CANDIDATES)}")

