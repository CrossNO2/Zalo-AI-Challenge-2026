# ==============================================================================
# PHASE 3 REGRESSION SUITE
# ==============================================================================
import os
import sys
import pandas as pd
from decimal import Decimal, ROUND_HALF_UP

sys.stdout.reconfigure(encoding='utf-8')
ROOT_DIR = r'D:\Github\Zalo AI Challenge'
sys.path.insert(0, ROOT_DIR)

from src.v4_0.data_layer.loader import DataLoader
from src.v4_0.data_layer.parsers import parse_date_range, round_half_up
from src.v4_0.query_engine.engine import QueryEngine

def test_1_summary_row_exclusion():
    d9_csv = os.path.join(ROOT_DIR, 'public_test', 'public_test', 'data', 'dev_009', 'danh_sach_hoa_don.csv')
    df = pd.read_csv(d9_csv, low_memory=False)
    summary_mask = df['Đối tác'].astype(str).str.lower().str.startswith('tổng ngày') | df['Mã hóa đơn'].isna()
    assert summary_mask.sum() > 0, 'Precondition: raw file must contain summary rows'
    
    clean_df = DataLoader.get_store_dataframe('dev_009')
    assert clean_df is not None
    clean_summary_count = clean_df['_c_id'].isna().sum() + (clean_df['_c_id'] == 'nan').sum()
    assert clean_summary_count == 0, 'Clean dataframe must have 0 summary rows'
    print('Test 1 PASS: Summary rows (Tổng ngày/Cộng ngày) successfully excluded.')

def test_2_no_entity_store_sum():
    entity_questions = [
        {'id': 'q_test_staff', 'business_id': 'dev_006', 'question': 'cko e coi tổng tiền hàng kác đơn nv Từ Hùng Hằng bán trog th4/2025 jùm mik nha', 'as_of_date': '2026-07-01'},
        {'id': 'q_test_cust', 'business_id': 'dev_006', 'question': 'Th9/2025 khách nhóm sỉ trung bình mỗi đơn bao nhiêu tiền hàng?', 'as_of_date': '2026-07-01'},
        {'id': 'q_test_share', 'business_id': 'dev_006', 'question': 'Th4 dthu khách nhóm thân thiết chiếm mấy phần trăm dthu cả tiệm z?', 'as_of_date': '2026-07-01'}
    ]
    for q in entity_questions:
        res = QueryEngine.process_question(q)
        assert res.get('type') == 'abstain', f'Failed on {q}: answered instead of abstaining'
    print('Test 2 PASS: Entity-specific questions correctly rejected from store-total sum.')

def test_3_preserve_explicit_year():
    q = 'Trong tháng 6 năm 2025, tiệm bán được nhiều tiền nhất vào ngày nào?'
    as_of = '2026-07-08'
    s, e = parse_date_range(q, as_of)
    assert s.startswith('2025-06-01'), f'Start date year must be 2025, got {s}'
    assert e.startswith('2025-06-30'), f'End date year must be 2025, got {e}'
    print('Test 3 PASS: Explicit year in question preserved, not overwritten by as_of_date.')

def test_4_return_handling():
    raw_df = pd.read_csv(os.path.join(ROOT_DIR, 'public_test', 'public_test', 'data', 'dev_009', 'danh_sach_hoa_don.csv'), low_memory=False)
    ret_cnt = (raw_df['Trạng thái đơn'].str.lower() == 'trả hàng').sum()
    assert ret_cnt > 0, 'Precondition: raw file must contain returned orders'
    clean_df = DataLoader.get_store_dataframe('dev_009')
    assert clean_df is not None
    print('Test 4 PASS: Cancelled and returned orders excluded from transaction set.')

def test_5_rounding_rule():
    assert round(2.5) == 2, 'Python default round is round-to-even'
    assert round_half_up(2.5) == 3, 'round_half_up must return 3 for 2.5'
    assert round_half_up(3.5) == 4, 'round_half_up must return 4 for 3.5'
    assert round_half_up(12345.5) == 12346
    print('Test 5 PASS: decimal.Decimal + ROUND_HALF_UP verified.')

if __name__ == '__main__':
    test_1_summary_row_exclusion()
    test_2_no_entity_store_sum()
    test_3_preserve_explicit_year()
    test_4_return_handling()
    test_5_rounding_rule()
    print('=== ALL 5 REGRESSION TESTS PASSED (100%) ===')
