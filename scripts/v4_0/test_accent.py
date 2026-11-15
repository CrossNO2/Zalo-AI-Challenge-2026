import re
import unicodedata

def remove_accents(input_str: str) -> str:
    nfkd_form = unicodedata.normalize('NFKD', input_str)
    return "".join([c for c in nfkd_form if not unicodedata.combining(c)]).replace('đ', 'd').replace('Đ', 'D')

sample = "thang 6/2025 hang nao chay nhat"
print("Removed:", remove_accents("Hàng nào chạy nhất"))
print("Match test:", "chay nhat" in remove_accents("Hàng nào chạy nhất").lower())
