import logging
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import COMPANIES
from crawl_manager import crawl_source
from database import init_db

logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(message)s")


def main() -> None:
    init_db()
    keys = sys.argv[1:]
    cfgs = [c for c in COMPANIES if c.get("enabled", True) and (not keys or c["key"] in keys)]
    ok = 0
    for c in cfgs:
        r = crawl_source(c)
        mark = "OK  " if r.get("ok") else "FAIL"
        print(f"[{mark}] {c['key']:12s} {r}")
        ok += 1 if r.get("ok") else 0
    print(f"\n{ok}/{len(cfgs)} 个数据源可用")


if __name__ == "__main__":
    main()
