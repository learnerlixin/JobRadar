import logging
from contextlib import asynccontextmanager

import uvicorn
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import config
from crawl_manager import crawl_all_async, crawl_scheduled, is_crawling
from database import get_facets, get_stats, init_db, query_jobs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)

scheduler = BackgroundScheduler(timezone="Asia/Shanghai")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    scheduler.add_job(
        crawl_scheduled, "interval",
        minutes=config.CRAWL_INTERVAL_MINUTES,
        id="crawl_all", max_instances=1, coalesce=True,
    )
    scheduler.start()
    if config.CRAWL_ON_STARTUP:
        # 已有数据时先快速同步；空库才全量
        crawl_all_async(incremental=bool(get_stats()["total"]))
    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title="Job Radar", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


@app.get("/")
def index():
    return FileResponse(config.INDEX_PATH)


@app.get("/api/jobs")
def api_jobs(keyword: str = "", company: str = "", city: str = "",
             category: str = "", recruit_type: str = "", order: str = "publish",
             page: int = 1, page_size: int = 20):
    page = max(1, page)
    page_size = min(max(1, page_size), 100)
    rows, total = query_jobs(
        keyword=keyword.strip(), company=company.strip(), city=city.strip(),
        category=category.strip(), recruit_type=recruit_type.strip(),
        order=order, page=page, page_size=page_size,
    )
    return {"total": total, "page": page, "page_size": page_size, "items": rows}


@app.get("/api/facets")
def api_facets():
    return get_facets()


@app.get("/api/stats")
def api_stats():
    stats = get_stats()
    stats["crawling"] = is_crawling()
    stats["interval_minutes"] = config.CRAWL_INTERVAL_MINUTES
    return stats


@app.post("/api/refresh")
def api_refresh(full: bool = False):
    started = crawl_all_async(incremental=not full)
    return {"started": started, "crawling": is_crawling()}


if __name__ == "__main__":
    uvicorn.run(app, host=config.HOST, port=config.PORT)
