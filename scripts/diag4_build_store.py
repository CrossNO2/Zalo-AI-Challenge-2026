import sys
sys.argv = ["x"]
sys.path.insert(0, r"D:\Github\Zalo AI Challenge\scripts")
import engine_v1 as E
sys.stdout.reconfigure(encoding="utf-8")
b = E.build_store("biz_106")
if b is None:
    print("build_store TRA VE None")
else:
    print("D:", b["D"]["file"], "| H:", b["H"]["file"], "| dedup:", b["dedup"], "| exact:", b["exact"], "| n:", b["n"])
    print("hoa don co ngay:", len(b["hdr_date"]), "| huy:", len(b["cancelled"]))
