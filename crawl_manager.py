import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import (COMPANIES, MAX_JOBS_PER_SOURCE, PAGE_CONCURRENCY,
                    PAGE_SIZE, PARALLEL_WORKERS)
from crawlers import create_crawler
from database import update_source_status, upsert_jobs
from utils import classify_recruit_type

log = logging.getLogger("jobradar")

_crawling = threading.Event()


def is_crawling() -> bool:
    return _crawling.is_set()


def crawl_source(cfg: dict, max_jobs: int = MAX_JOBS_PER_SOURCE,
                 prune: bool = True) -> dict:
    source = cfg["key"]
    company = cfg["name"]
    t0 = time.time()
    try:
        crawler = create_crawler(cfg)
        raw_items = crawler.fetch_jobs(max_jobs, PAGE_SIZE)
        items = [i for i in raw_items
                 if classify_recruit_type(i.recruit_type, i.title, i.category) == "社招"]
        if not raw_items:
            raise RuntimeError("未获取到任何职位（接口可能已变更）")
        if not items:
            raise RuntimeError("未获取到社招职位")
        new_count, total = upsert_jobs(items, prune=prune)
        update_source_status(source, company, True, "ok", new_count, total)
        log.info("[%s] 抓取 %d 条职位（新增 %d，库内共 %d，耗时 %.1fs）",
                 company, len(items), new_count, total, time.time() - t0)
        return {"source": source, "company": company, "ok": True,
                "fetched": len(items), "new": new_count, "total": total,
                "seconds": round(time.time() - t0, 1)}
    except Exception as e:
        log.warning("[%s] 抓取失败（%.1fs）: %s", company, time.time() - t0, e)
        update_source_status(source, company, False, str(e)[:400])
        return {"source": source, "company": company, "ok": False, "error": str(e)[:400]}


def crawl_all() -> list[dict]:
    if _crawling.is_set():
        log.info("已有抓取任务进行中，跳过本轮")
        return []
    _crawling.set()
    t0 = time.time()
    try:
        results: list[dict] = []
        cfgs = [c for c in COMPANIES if c.get("enabled", True)]
        log.info("开始全量抓取：%d 个数据源，单源上限 %d，并发 %d",
                 len(cfgs), MAX_JOBS_PER_SOURCE, PARALLEL_WORKERS)
        with ThreadPoolExecutor(max_workers=PARALLEL_WORKERS) as ex:
            futures = [ex.submit(crawl_source, c) for c in cfgs]
            for f in as_completed(futures):
                results.append(f.result())
        ok_count = sum(1 for r in results if r.get("ok"))
        log.info("本轮抓取完成：成功 %d / %d，总耗时 %.1fs",
                 ok_count, len(results), time.time() - t0)
        return results
    finally:
        _crawling.clear()


def crawl_all_async() -> bool:
    if _crawling.is_set():
        return False
    threading.Thread(target=crawl_all, daemon=True).start()
    return True


def crawl_scheduled() -> bool:
    return crawl_all_async()
