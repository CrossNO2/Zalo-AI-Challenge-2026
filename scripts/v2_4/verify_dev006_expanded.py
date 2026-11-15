import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")

conn6 = sqlite3.connect("public_test/public_test/data/dev_006/pos.sqlite")
cur6 = conn6.cursor()

dev6_tests = [
    ("q_4b2f4e1688fa", "Cancelled Apr 2026", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2026-04%' AND TinhTrang = 'cancelled'"),
    ("q_83eb6d4d1222", "Cancelled Jun 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-06%' AND TinhTrang = 'cancelled'"),
    ("q_85f1cbf5bfeb", "Cancelled Oct 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TinhTrang = 'cancelled'"),
    ("q_8b99d0e28f11", "Cancelled Nov 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-11%' AND TinhTrang = 'cancelled'"),
    ("q_6abebf61a153", "Cancelled Jun 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-06%' AND TinhTrang = 'cancelled'"),
    ("q_91b11b5e3962", "Cancelled Aug 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-08%' AND TinhTrang = 'cancelled'"),
    ("q_94cb6801dcfe", "Cancelled Jul 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-07%' AND TinhTrang = 'cancelled'"),
    ("q_f18991eafe5c", "Cancelled Aug 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-08%' AND TinhTrang = 'cancelled'"),
    ("q_fbb6aa7b6f6f", "Cancelled Oct 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TinhTrang = 'cancelled'"),
    ("q_ffcf46e559bc", "Cancelled May 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-05%' AND TinhTrang = 'cancelled'"),
    ("q_e5fc1ce4c0a1", "Revenue today 2025-07-06", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-07-06%' AND TinhTrang = 'completed'"),
    ("q_d8706faef72f", "Revenue yesterday 2026-06-17", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2026-06-17%' AND TinhTrang = 'completed'"),
    ("q_57632dfbe478", "Revenue Nov 2025", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-11%' AND TinhTrang = 'completed'"),
    ("q_f823bf8a8442", "Revenue Oct 2025", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TinhTrang = 'completed'"),
    ("q_83c4bc471a5c", "Revenue Jul 2025", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-07%' AND TinhTrang = 'completed'"),
    ("q_9ba7d159a68a", "Revenue Jan 2026", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2026-01%' AND TinhTrang = 'completed'"),
    ("q_eb4aee76b92a", "Revenue Mar 2026", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2026-03%' AND TinhTrang = 'completed'"),
    ("q_9f2702580ec1", "Revenue Dec 2025", "SELECT SUM(TongThanhToan) FROM don_hang WHERE ThoiGianLap LIKE '2025-12%' AND TinhTrang = 'completed'"),
    ("q_9ed7874d83b8", "Revenue Q2 2025", "SELECT SUM(TongThanhToan) FROM don_hang WHERE (ThoiGianLap LIKE '2025-04%' OR ThoiGianLap LIKE '2025-05%' OR ThoiGianLap LIKE '2025-06%') AND TinhTrang = 'completed'"),
    ("q_fc8cdf9ab156", "Orders >= 280k Oct 2025", "SELECT COUNT(*) FROM don_hang WHERE ThoiGianLap LIKE '2025-10%' AND TongTienHang >= 280000 AND TinhTrang = 'completed'"),
    ("q_3b70619cf8cc", "Staff Từ Hùng Hằng Apr 2025", "SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Từ Hùng Hằng' AND d.ThoiGianLap LIKE '2025-04%' AND d.TinhTrang = 'completed'"),
    ("q_647711394825", "Staff Đinh Đạt Đức Oct 2025", "SELECT SUM(TongThanhToan) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Đinh Đạt Đức' AND d.ThoiGianLap LIKE '2025-10%' AND d.TinhTrang = 'completed'"),
    ("q_7ae3e29fbe91", "Staff Từ Hùng Hằng Aug 2025", "SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Từ Hùng Hằng' AND d.ThoiGianLap LIKE '2025-08%' AND d.TinhTrang = 'completed'"),
    ("q_9db548ee74f4", "Staff Võ Trung Hoa Nov 2025", "SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Võ Trung Hoa' AND d.ThoiGianLap LIKE '2025-11%' AND d.TinhTrang = 'completed'"),
    ("q_f007e9fc0a43", "Staff Từ Hùng Hằng Dec 2025", "SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Từ Hùng Hằng' AND d.ThoiGianLap LIKE '2025-12%' AND d.TinhTrang = 'completed'"),
    ("q_f9912ee059c9", "Staff Võ Trung Hoa Jun 2026", "SELECT SUM(TongTienHang) FROM don_hang d JOIN nhan_vien n ON d.MaNhanVien = n.MaNhanVien WHERE n.TenGoi = 'Võ Trung Hoa' AND d.ThoiGianLap LIKE '2026-06%' AND d.TinhTrang = 'completed'"),
    ("q_624351bf768f", "Bank transfer rev Jun 2025", "SELECT SUM(d.TongThanhToan) FROM don_hang d JOIN phuong_thuc_thanh_toan p ON d.MaPTTT = p.MaPTTT WHERE p.TenPTTT LIKE '%chuyển khoản%' AND d.ThoiGianLap LIKE '2025-06%' AND d.TinhTrang = 'completed'"),
]

for qid, desc, sql in dev6_tests:
    cur6.execute(sql)
    val = cur6.fetchone()[0]
    print(f"[{qid}] {desc:<30}: {val}")
