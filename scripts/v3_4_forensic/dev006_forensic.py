"""Read-only dev_006 forensic audit; deliberately independent of V4 runtime."""
from __future__ import annotations
import csv, hashlib, json, sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ROOT=Path(r"D:\Github\Zalo AI Challenge")
DB=ROOT/"data/public_test/data/dev_006/pos.sqlite"
QUESTIONS=ROOT/"public_test/public_test/questions.jsonl"
OUT=ROOT/"reports/v3_4"
TARGET={"q_57632dfbe478","q_f823bf8a8442","q_9ed7874d83b8","q_e5fc1ce4c0a1","q_d8706faef72f"}

def money(v: Any)->Decimal|None:
    if v is None or (isinstance(v,str) and not v.strip()): return None
    try: return Decimal(str(v).replace(",", "").strip())
    except (InvalidOperation,ValueError): return None
def out(v: Decimal|None)->str: return "" if v is None else format(v,"f")
def when(v: Any)->date|None:
    if v is None:return None
    for f in ("%Y-%m-%d","%Y-%m-%d %H:%M:%S","%d/%m/%Y","%d/%m/%Y %H:%M:%S"):
        try:return datetime.strptime(str(v)[:19],f).date()
        except ValueError:pass
    return None
def digest(p:Path)->str:
    h=hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda:f.read(1048576),b""):h.update(c)
    return h.hexdigest()
def write(name:str,rows:list[dict[str,Any]],fields:list[str]|None=None)->None:
    with (OUT/name).open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields or (list(rows[0]) if rows else ["empty"]),extrasaction="ignore");w.writeheader();w.writerows(rows)
def period(q:dict[str,str])->tuple[date,date,str]:
    fixed={"q_57632dfbe478":(date(2025,11,1),date(2025,12,1),"month"),"q_f823bf8a8442":(date(2025,10,1),date(2025,11,1),"month"),"q_9ed7874d83b8":(date(2025,4,1),date(2025,7,1),"quarter")}
    if q["id"] in fixed:return fixed[q["id"]]
    end=date.fromisoformat(q["as_of_date"]);return end-timedelta(days=1),end,"previous_day" if q["id"]=="q_d8706faef72f" else "as_of_day"

def main()->None:
    OUT.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True);c.row_factory=sqlite3.Row;c.execute("PRAGMA query_only=ON")
    schema=[]
    for (table,) in c.execute("select name from sqlite_master where type='table' order by name"):
        for x in c.execute(f'pragma table_info("{table}")'):schema.append({"record_type":"column","table_name":table,"name":x[1],"declared_type":x[2],"not_null":x[3],"default_value":x[4],"primary_key_position":x[5]})
        for x in c.execute(f'pragma index_list("{table}")'):schema.append({"record_type":"index","table_name":table,"name":x[1],"declared_type":"unique" if x[2] else "non_unique","not_null":"","default_value":"","primary_key_position":""})
    write("DEV006_SCHEMA.csv",schema,["record_type","table_name","name","declared_type","not_null","default_value","primary_key_position"])
    details=c.execute('''select d.rowid detail_rowid,d.MaHoaDon,d.SoThuTu,d.SL,d.SLQuyDoi,d.GiaDonVi,d.ChietKhau line_discount,d.TriGia,h.rowid order_rowid,h.NgayLap,h.TinhTrang,h.TongTienHang,h.ChietKhau order_discount,h.PhiVanChuyen,h.ThueGTGT,h.TongThanhToan from chi_tiet_don d join don_hang h on h.MaHoaDon=d.MaHoaDon order by h.NgayLap,h.MaHoaDon,d.SoThuTu''').fetchall()
    returns={r[0]:money(r[1]) for r in c.execute("select MaHoaDon,TienHoanTra from tra_hang group by MaHoaDon")}
    by_invoice=defaultdict(list)
    for r in details:by_invoice[r["MaHoaDon"]].append(r)
    records=[]; invoices={}
    for inv,lines in by_invoice.items():
        f=lines[0]; vals=[money(x["TriGia"]) for x in lines];rec=sum(vals,Decimal("0")) if all(v is not None for v in vals) else None
        invoice={"date":when(f["NgayLap"]),"status":f["TinhTrang"],"reconstructed":rec,"TongTienHang":money(f["TongTienHang"]),"TongThanhToan":money(f["TongThanhToan"]),"returned":returns.get(inv)};invoices[inv]=invoice
        for x in lines:records.append({"invoice_id":inv,"order_rowid":f["order_rowid"],"detail_rowid":x["detail_rowid"],"sale_date":f["NgayLap"],"order_status":f["TinhTrang"],"line_sequence":x["SoThuTu"],"quantity":x["SL"],"base_quantity":x["SLQuyDoi"],"unit_price":x["GiaDonVi"],"line_discount":x["line_discount"],"tri_gia_raw":x["TriGia"],"tri_gia_parsed":out(money(x["TriGia"])),"invoice_reconstructed_line_revenue":out(rec),"tong_tien_hang":out(invoice["TongTienHang"]),"tong_thanh_toan":out(invoice["TongThanhToan"]),"order_discount":out(money(f["order_discount"])),"shipping":out(money(f["PhiVanChuyen"])),"vat":out(money(f["ThueGTGT"])),"returned_amount":out(invoice["returned"]),"note":"TriGia is documented post-line-discount; return allocation is UNKNOWN without return details."})
    write("DEV006_INVOICE_RECONSTRUCTION.csv",records)
    qs=[json.loads(x) for x in QUESTIONS.open(encoding="utf-8") if json.loads(x)["id"] in TARGET]
    reconc=[]
    for q in sorted(qs,key=lambda x:x["id"]):
        start,end,grain=period(q);ids=[k for k,v in invoices.items() if v["date"] and start<=v["date"]<end]
        def total(col):
            vs=[invoices[k][col] for k in ids];return sum(vs,Decimal("0")) if all(v is not None for v in vs) else None
        r,g,p,ret=total("reconstructed"),total("TongTienHang"),total("TongThanhToan"),total("returned")
        reconc.append({"question_id":q["id"],"question_text":q["question"],"time_grain":grain,"period_start_inclusive":start,"period_end_exclusive":end,"contributing_invoice_count":len(ids),"contributing_invoice_ids":"|".join(ids),"source_tables":"don_hang;chi_tiet_don;tra_hang","source_columns":"chi_tiet_don.TriGia;don_hang.TongTienHang;don_hang.TongThanhToan;tra_hang.TienHoanTra","statuses_observed":"|".join(sorted({str(invoices[k]["status"]) for k in ids})),"reconstructed_line_revenue":out(r),"sum_tong_tien_hang":out(g),"sum_tong_thanh_toan":out(p),"sum_return_amount":out(ret),"reconstruction_minus_tong_tien_hang":out(None if r is None or g is None else r-g),"reconstruction_minus_tong_thanh_toan":out(None if r is None or p is None else r-p),"verdict":"UNKNOWN","reason":"TriGia is documented post-line-discount, but return allocation and cancellation treatment require Rulebook evidence at the detail grain.","evidence_type":"DIRECT_SOURCE_AND_CALCULATION"})
    write("DEV006_RECONCILIATION.csv",reconc)
    (OUT/"DEV006_FORENSIC_REPORT.md").write_text(f'''# dev_006 forensic report (V3.4)\n\n## Reproducibility\n- Database: `{DB}`\n- SHA256: `{digest(DB)}`\n- Access: SQLite URI `mode=ro`; `PRAGMA query_only=ON`.\n- Script: `scripts/v3_4_forensic/dev006_forensic.py`\n\n## Direct observations\n- The store README defines `chi_tiet_don.TriGia` as a line amount after line-level discount.\n- `TongThanhToan` is customer payable, not proven Rulebook revenue by its name.\n- `tra_hang` has invoice-level `TienHoanTra`, but no return-detail foreign key for allocation to sales lines.\n\n## Calculation and verdict\nThe reconstruction is `SUM(TriGia)` only if every line parses; missing values remain blank. Candidate column totals are reported without choosing a winner. All five disputed questions remain **UNKNOWN** pending authoritative cancellation/return rules and a trace of V3.2/V3.3 values.\n''',encoding="utf-8")
    print(json.dumps({"database_sha256":digest(DB),"invoice_detail_rows":len(records),"disputed_questions":len(reconc)},ensure_ascii=False))
if __name__=="__main__":main()
