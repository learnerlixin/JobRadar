<div align="center">

# Job Radar

**大厂招聘雷达 · 把散落在 100+ 个官网的岗位，收进一个页面**

![数据源](https://img.shields.io/badge/sources-103-22d3ee?style=flat-square)
![在招职位](https://img.shields.io/badge/jobs-42k%2B-8b5cf6?style=flat-square)
![全量同步](https://img.shields.io/badge/full%20sync-~80s-34d399?style=flat-square)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)

</div>

<img src="docs/screenshot.png" alt="Job Radar 界面" width="100%">

## 简介

Job Radar 直接对接各公司**官方招聘系统**（自建官网 / Moka / 飞书招聘 / Workday / Amazon Jobs），抓取职位后存入本地 SQLite，提供一个可搜索、可筛选、自动更新的 Web 界面。不抓第三方招聘平台，不做登录墙绕过。

- **103 个数据源**：腾讯、阿里、字节、京东、网易、快手、小米、蔚来、理想、大疆、Shopee、英伟达、辉瑞等
- **一个页面查全部**：关键词、公司、城市、职类叠加筛选；学历 / 年限直接显示在卡片上
- **官方投递**：详情弹窗展示完整 JD，一键跳转官网或复制投递链接
- **自动同步**：启动抓一轮，之后每 30 分钟增量更新；顶部可手动触发
- **自动去重与下架**：主键 `(source, job_id)` upsert，官网撤下的岗位自动清理
- **全量约 80 秒**：16 源并发 + 单源多页并发 + 批量写库（初版约 8 分钟）

## 快速开始

```bash
git clone https://github.com/learnerlixin/JobRadar.git
cd JobRadar
pip install -r requirements.txt
python main.py
```

打开 <http://127.0.0.1:8686>，首次启动会在后台抓取全部数据源。

```bash
python tools/run_full_crawl.py     # 只跑一轮全量抓取，不启动 Web
python tools/verify_sources.py     # 数据源快速体检（每个源只取 1 页）
python tools/verify_sources.py tencent nio --all
```

## 覆盖范围

| 采集方式 | 数量 | 代表公司 |
| --- | ---: | --- |
| 自建官网 | 12 | 腾讯、阿里巴巴、字节跳动、京东、网易、快手、携程、哔哩哔哩、vivo、OPPO、滴滴、小红书 |
| Moka 招聘 SaaS | 53 | 知乎、搜狐、新浪、SHEIN、Shopee、大疆、金山办公、吉利、中兴、微众银行、东方财富、鹰角 |
| 飞书招聘 SaaS | 22 | 小米、蔚来、小鹏、理想汽车、得物、商汤、Momenta、零一万物、极兔、霸王茶姬、自如、海底捞 |
| Workday | 15 | 英伟达、Salesforce、Adobe、HP、PayPal、Visa、Mastercard、3M、辉瑞、阿斯利康、赛诺菲、联合利华 |
| Amazon Jobs | 1 | 亚马逊（中国区） |

完整名单（含暂不可用源及原因）见 [`companies.py`](companies.py)，按平台分组，一个文件即可增删。

## 工作方式

```text
companies.py  公司注册表
      │
      ▼
crawlers/     自建官网 · Moka · 飞书 · Workday · Amazon
      │       16 源并发 + 单源多页并发
      ▼
SQLite(WAL)   jobs / source_status，批量 upsert + 下架清理
      │
      ▼
FastAPI       查询 / 聚合 / 健康度 API
      │
      ▼
Web UI        原生 HTML/CSS/JS，无构建步骤
```

<details>
<summary><b>配置项（config.py）</b></summary>

| 配置 | 默认值 | 说明 |
| --- | --- | --- |
| `HOST` / `PORT` | `127.0.0.1` / `8686` | Web 服务监听地址 |
| `CRAWL_INTERVAL_MINUTES` | `30` | 定时抓取间隔（分钟） |
| `CRAWL_ON_STARTUP` | `True` | 启动时是否立即抓一轮 |
| `PARALLEL_WORKERS` | `16` | 同时抓取的数据源数量 |
| `PAGE_CONCURRENCY` | `4` | 单源并发翻页窗口 |
| `PAGE_DELAY` | `0.1` | 每批翻页之间的间隔（秒） |
| `PAGE_SIZE` | `50` | 全局每页条数（各源可放大：Moka 50 / 飞书 100 / Amazon 100） |
| `REQUEST_TIMEOUT` / `REQUEST_RETRIES` | `15` / `2` | 请求超时（秒）/ 重试次数 |

</details>

<details>
<summary><b>API</b></summary>

| 接口 | 说明 |
| --- | --- |
| `GET /api/jobs?keyword=&company=&city=&category=&order=publish&page=1&page_size=20` | 职位查询，`page_size` 上限 100 |
| `GET /api/facets` | 公司 / 城市 / 职类聚合 |
| `GET /api/stats` | 总量、最近更新、各源健康状态、是否抓取中 |
| `POST /api/refresh` | 手动触发抓取 |

</details>

<details>
<summary><b>项目结构</b></summary>

```text
companies.py          公司注册表（自建 / Moka / 飞书 / Workday / Amazon）
config.py             端口、并发、超时等运行参数
crawlers/
  base.py             BaseCrawler：并发翻页、重试、连接池
  moka.py / feishu.py 平台级适配器（AES 解密 / CSRF 令牌）
  workday.py          Workday CXS（列表 + 详情并发）
  amazon.py           amazon.jobs 公开 API
  tencent.py ...      各家自建官网适配器
crawl_manager.py      并发调度、失败隔离、状态上报
database.py           SQLite 读写、批量 upsert、聚合查询
main.py               FastAPI + APScheduler 入口
templates/ static/    前端页面
tools/                全量抓取 / 连通性体检 / 单源测试
```

</details>

<details>
<summary><b>新增一个数据源</b></summary>

1. 平台白标站在 `companies.py` 加一行：

   ```python
   moka_std("acme", "Acme", "acme", "12345")   # Moka
   feishu("acme", "Acme", "acme")               # 飞书
   ```

2. 自建官网：继承 `BaseCrawler` 实现 `fetch_page()`，并在 `crawlers/__init__.py` 注册。
3. 运行 `python tools/verify_sources.py acme` 验证连通性。

</details>

## 说明

- 仅用于个人学习研究，与所收录公司无官方关联，数据版权归各公司所有。
- 只抓公开接口，不绕过登录墙 / 验证码；遇到风控的源直接禁用。
- 数据为抓取时快照，可能滞后于官网，投递请以官方页面为准。
