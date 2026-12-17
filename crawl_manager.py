import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import COMPANIES, MAX_JOBS_PER_SOURCE, PAGE_SIZE, PARALLEL_WORKERS
from crawlers import create_crawler
from database import update_source_status, upsert_jobs

log = logging.getLogger("jobradar")

_crawling = threading.Event()


def is_crawling() -> bool:
    return _crawling.is_set()


def crawl_source(cfg: dict) -> dict:
    source = cfg["key"]
    company = cfg["name"]
    try:
        crawler = create_crawler(cfg)
        items = crawler.fetch_jobs(MAX_JOBS_PER_SOURCE, PAGE_SIZE)
        if not items:
            raise RuntimeError("未获取到任何职位（接口可能已变更）")
        new_count, total = upsert_jobs(items)
        update_source_status(source, company, True, "ok", new_count, total)
        log.info("[%s] 抓取 %d 条职位（新增 %d，库内共 %d）", company, len(items), new_count, total)
        return {"source": source, "company": company, "ok": True,
                "fetched": len(items), "new": new_count, "total": total}
    except Exception as e:
        log.warning("[%s] 抓取失败: %s", company, e)
        update_source_status(source, company, False, str(e)[:400])
        return {"source": source, "company": company, "ok": False, "error": str(e)[:400]}


def crawl_all() -> list[dict]:
    if _crawling.is_set():
        log.info("已有抓取任务进行中，跳过本轮")
        return []
    _crawling.set()
    try:
        results: list[dict] = []
        cfgs = [c for c in COMPANIES if c.get("enabled", True)]
        with ThreadPoolExecutor(max_workers=PARALLEL_WORKERS) as ex:
            futures = [ex.submit(crawl_source, c) for c in cfgs]
            for f in as_completed(futures):
                results.append(f.result())
        ok_count = sum(1 for r in results if r.get("ok"))
        log.info("本轮抓取完成：成功 %d / %d", ok_count, len(results))
        return results
    finally:
        _crawling.clear()


def crawl_all_async() -> bool:
    if _crawling.is_set():
        return False
    threading.Thread(target=crawl_all, daemon=True).start()
    return True
