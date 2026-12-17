"""全量并发抓取脚本（tools 用，复用 crawl_manager）。"""
import logging
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

from crawl_manager import crawl_all  # noqa: E402
from database import init_db  # noqa: E402

init_db()  # 建表/增量迁移（旧库补 education/experience 列）

t0 = time.time()
results = crawl_all()
print()
print("=== 汇总（%.0f 秒）===" % (time.time() - t0))
for r in sorted(results, key=lambda x: x["company"]):
    if r.get("ok"):
        print("OK   %-10s fetched=%-6d new=%-6d total=%-6d" % (r["company"], r["fetched"], r["new"], r["total"]))
    else:
        print("FAIL %-10s %s" % (r["company"], (r.get("error") or "")[:120]))
