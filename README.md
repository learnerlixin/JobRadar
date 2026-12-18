<div align="center">

# Job Radar

**把散落在 132 个官网的社招岗位，收进一个能搜、能筛、能追踪的招聘雷达。**

不抓第三方平台，不绕登录墙，不卖简历。只收社招，不混入校招和实习；直接对接各公司官方招聘系统，30 分钟全量更新一次，数据落在本地 SQLite。

![数据源](https://img.shields.io/badge/sources-132-22d3ee?style=flat-square)
![社招职位](https://img.shields.io/badge/jobs-48k%2B-8b5cf6?style=flat-square)
![更新频率](https://img.shields.io/badge/sync-30min-34d399?style=flat-square)
![Python](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)
![前端依赖](https://img.shields.io/badge/frontend-0%20deps-f59e0b?style=flat-square)
![范围](https://img.shields.io/badge/scope-社招专用-34d399?style=flat-square)

> **只做社招。** 本站只收录社会招聘岗位，校招和实习岗位不会出现在列表、筛选和统计中。

<img src="docs/demo.gif" alt="Job Radar 演示：筛选公司、职类，搜索并查看岗位详情" width="100%">

</div>

## 为什么是 Job Radar

| 一个入口，查全部 | 只收官方源 | 数据是干净的 |
| --- | --- | --- |
| 132 个官方招聘源、4.8 万+ 社招岗位，关键词、公司、城市、职类叠加筛选。 | 腾讯、阿里、字节、京东、网易、小米、蔚来、大疆、英伟达、辉瑞……全部来自企业自己的招聘官网或官方 ATS。 | 城市只保留国内城市级；职类收敛为技术研发/产品/运营/设计等固定职能；重复岗位去重，已下架岗位自动清理。 |

## 界面速览

<table>
<tr>
<td width="50%"><img src="docs/screenshot-company.webp" width="100%" alt="公司筛选"><br><sub><b>公司筛选</b>：按公司类型分组，支持搜索，组内按在招岗位数排序。</sub></td>
<td width="50%"><img src="docs/screenshot-detail.webp" width="100%" alt="岗位详情"><br><sub><b>岗位详情</b>：完整 JD 直接看，一键复制链接或前往官方投递。</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screenshot-mobile.webp" width="45%" alt="移动端"><br><sub><b>移动端</b>：手机浏览器直接打开，筛选和卡片自动适配。</sub></td>
<td width="50%"><img src="docs/screenshot-filter.webp" width="100%" alt="组合筛选"><br><sub><b>组合筛选</b>：关键词 + 公司 + 城市 + 职类，条件可单独移除，计数随选择实时重算。</sub></td>
</tr>
</table>

## 核心能力

- **132 个官方数据源**：自建官网 12、Moka 55、飞书招聘 23、北森 23、大易 3、Workday 15、Amazon Jobs 1。
- **只收社招**：校招和实习岗位在入库前直接过滤掉，页面只展示社招，不混排、不用切换。
- **一次搜索，多维筛选**：关键词、公司、城市、职类任意组合；筛选条件写入 URL，刷新和分享都能还原。
- **官方投递**：详情页展示完整岗位描述与任职要求，一键跳转官网或复制投递链接。
- **全量同步**：启动抓一轮，之后每 30 分钟全量更新（约 3 分钟），新增和撤下都会反映到本地库。
- **本地优先**：Web 服务、SQLite、前端全部跑在本机；原生 HTML/CSS/JS，无构建步骤、无前端依赖。

## 30 秒开始

```bash
git clone https://github.com/learnerlixin/JobRadar.git
cd JobRadar
pip install -r requirements.txt
python main.py
```

打开 <http://127.0.0.1:8686>，首次启动会在后台抓取全部数据源。

```bash
python tools/run_full_crawl.py     # 只跑一轮全量抓取，不启动 Web
python tools/verify_sources.py     # 数据源体检（每个源只取 1 页）
python tools/verify_sources.py tencent nio --all
```

## 覆盖范围

| 采集方式 | 数量 | 代表公司 |
| --- | ---: | --- |
| 自建官网 | 12 | 腾讯、阿里巴巴、字节跳动、京东、网易、快手、携程、哔哩哔哩、vivo、OPPO、滴滴、小红书 |
| Moka 招聘 SaaS | 55 | 知乎、搜狐、新浪、SHEIN、Shopee、大疆、金山办公、吉利、中兴、微众银行、东方财富、鹰角 |
| 飞书招聘 SaaS | 23 | 小米、蔚来、小鹏、理想汽车、得物、商汤、Momenta、零一万物、极兔、霸王茶姬、自如、海底捞 |
| 北森 Beisen | 23 | 三一集团、科大讯飞、中国人保、京东方、歌尔、荣耀、中信银行、泰康人寿 |
| 大易 Dayee | 3 | 招商局集团、长江证券、中国移动 |
| Workday | 15 | 英伟达、Salesforce、Adobe、HP、PayPal、Visa、Mastercard、3M、辉瑞、阿斯利康、赛诺菲、联合利华 |
| Amazon Jobs | 1 | 亚马逊（中国区） |

完整名单（含暂不可用源及原因）见 [`companies.py`](companies.py)，按平台与公司类型分组，一个文件即可增删。

## 它怎么工作

```text
companies.py   公司注册表（平台 + 公司 + 规模）
      │
      ▼
crawlers/      自建官网 · Moka · 飞书 · 北森 · 大易 · Workday · Amazon
      │        16 源并发 + 单源多页并发 + 失败隔离
      ▼
SQLite(WAL)    jobs / source_status，批量 upsert + 下架清理
      │
      ▼
FastAPI        查询 / 聚合 / 健康度 API
      │
      ▼
Web UI         原生 HTML/CSS/JS，深色雷达界面，无构建步骤
```

<details>
<summary><b>配置项（config.py）</b></summary>

| 配置 | 默认值 | 说明 |
| --- | --- | --- |
| `HOST` / `PORT` | `127.0.0.1` / `8686` | Web 服务监听地址 |
| `CRAWL_INTERVAL_MINUTES` | `30` | 全量抓取间隔（分钟） |
| `CRAWL_ON_STARTUP` | `True` | 启动时是否立即全量同步 |
| `PARALLEL_WORKERS` | `16` | 同时抓取的数据源数量 |
| `PAGE_CONCURRENCY` | `4` | 单源并发翻页窗口 |
| `PAGE_DELAY` | `0.1` | 每批翻页之间的间隔（秒） |
| `PAGE_SIZE` | `50` | 全局每页条数（各源可放大：Moka 50 / 飞书 100 / Amazon 100） |
| `MAX_JOBS_PER_SOURCE` | `30000` | 单个数据源最多抓取条数 |
| `REQUEST_TIMEOUT` / `REQUEST_RETRIES` | `15` / `2` | 请求超时（秒）/ 重试次数 |
| `USE_SYSTEM_PROXY` / `PROXY_URL` | `False` / `""` | 国内源是否跟随系统代理；Workday / Amazon 会自动跟随；需要强制全部走代理时把 `PROXY_URL` 填成 `http://127.0.0.1:7890` |

</details>

<details>
<summary><b>API</b></summary>

| 接口 | 说明 |
| --- | --- |
| `GET /api/jobs?keyword=&company=&city=&category=&order=publish&page=1&page_size=20` | 职位查询，`page_size` 上限 100 |
| `GET /api/facets?keyword=&company=&city=&category=` | 公司 / 城市 / 职类聚合，计数随筛选实时重算 |
| `GET /api/stats` | 总量、最近更新、各源健康状态、是否抓取中 |
| `POST /api/refresh` | 手动触发全量抓取 |

</details>

<details>
<summary><b>项目结构</b></summary>

```text
companies.py          公司注册表（自建 / Moka / 飞书 / 北森 / 大易 / Workday / Amazon）
config.py             端口、并发、超时等运行参数
crawlers/
  base.py             BaseCrawler：并发翻页、重试、连接池
  moka.py / feishu.py 平台级适配器（AES 解密 / CSRF 令牌）
  beisen.py / dayee.py 北森、大易平台级适配器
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

## 常见问题

**数据从哪来？**
全部来自企业官方招聘官网或官方 ATS 的公开接口，不抓招聘平台、不绕登录墙、不碰验证码。

**字节跳动为什么是 1 万多条？**
字节官方接口单次查询硬上限 10000 条。项目按 8 个一级职类分片查询后合并去重，目前约 1.05 万条。

**为什么城市和职类这么“干净”？**
入库前统一归一化：城市只保留国内城市级，省份、区县、海外地点和标点碎片会被丢弃；职类收敛为技术研发、产品、运营、设计、销售等固定职能，“全职/综合类”这类非职类值不会出现在筛选项里。

**会不会很慢？**
全量 132 个源约 3 分钟，每 30 分钟跑一次；16 源并发 + 单源多页并发。数据量大时首屏仍由 SQLite 索引直接返回。

**需要开代理吗？**
国内源默认直连，开着代理软件也不影响；Workday / Amazon 自动跟随系统代理。需要统一代理时在 `config.PROXY_URL` 填地址。

## 说明

- 仅用于个人学习研究，与所收录公司无官方关联，数据版权归各公司所有。
- 只抓公开接口，不绕过登录墙 / 验证码；遇到风控的源直接禁用。
- 数据为抓取时快照，可能滞后于官网，投递请以官方页面为准。
