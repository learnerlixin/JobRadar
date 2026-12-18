"""数据源连通性快速体检：每个源只抓第 1 页，几秒内看完全部结果。

用法：
    python tools\\verify_sources.py                # 检查所有启用的源
    python tools\\verify_sources.py tencent nio    # 只检查指定 key
    python tools\\verify_sources.py --all          # 连同已禁用源一起检查
"""
import concurrent.futures
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import COMPANIES, PARALLEL_WORKERS  # noqa: E402
from crawlers import create_crawler  # noqa: E402


def probe(cfg: dict) -> dict:
    try:
        crawler = create_crawler(cfg)
        items = crawler.fetch_page(1, min(5, crawler.PAGE_SIZE_CAP or 5))
        return {"key": cfg["key"], "name": cfg["name"], "ok": True,
                "count": len(items), "sample": items[0].title[:40] if items else ""}
    except Exception as e:
        return {"key": cfg["key"], "name": cfg["name"], "ok": False,
                "count": 0, "error": f"{type(e).__name__}: {str(e)[:100]}"}


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    include_all = "--all" in sys.argv
    cfgs = [c for c in COMPANIES
            if (include_all or c.get("enabled", True)) and (not args or c["key"] in args)]
    if not cfgs:
        print("没有匹配的数据源")
        return

    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=PARALLEL_WORKERS) as ex:
        for r in ex.map(probe, cfgs):
            results.append(r)

    for r in sorted(results, key=lambda x: (not x["ok"], x["key"])):
        if r["ok"]:
            print(f"[OK  ] {r['key']:<14} {r['name']:<18} {r['count']:>2} 条  {r['sample']}")
        else:
            print(f"[FAIL] {r['key']:<14} {r['name']:<18} {r['error']}")

    ok = sum(1 for r in results if r["ok"])
    print(f"\n{ok}/{len(results)} 个数据源可用")


if __name__ == "__main__":
    main()
