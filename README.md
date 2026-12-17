# Job Radar — 互联网大厂招聘信息聚合

## 一句话介绍

Job Radar 抓取国内外主流公司**官方招聘站**的职位数据（公司、城市、学历/经验要求、发布时间、岗位职责与任职要求），存入本地 SQLite，再通过一个本地 Web 站点查询。启动即抓一轮，之后每 30 分钟自动增量更新。
![Job Radar 网页界面](docs/screenshot.png)

## 能做什么

- **多条件筛选**：关键词（覆盖标题 / 描述 / 要求 / 职类 / 部门 / 公司）、公司、城市、职类，可任意叠加
- **学历 / 年限徽标**：卡片直接显示 🎓 学历、⏳ 工作年限，不用点进详情再翻找
- **详情弹窗**：点卡片查看岗位描述与任职要求，一键跳转官方投递链接
- **数据源健康状态**：右侧侧栏实时显示每家公司抓取成功 / 失败与错误信息，单源失败不影响其它源
- **自动同步**：每 30 分钟增量抓取；顶部「立即抓取」可手动触发；页面每 5 分钟自动重拉
- **自动去重与清理**：主键 `(source, job_id)` 增量 upsert；公司下架的岗位自动从库中移除
- **城市归一化**：英文城市转中文、多城市拆分、去「市」后缀，筛选按拆分后的单个城市计数
- **不止网页**：4 个 JSON 接口可直接取数，脚本 / 其它工具都能用（见下方 API）

## 覆盖公司

**62 个已验证数据源**，约 **3.7 万条**在招岗位（`config.py` 中 `enabled: true` 的源；数据实时变化，以 `/api/stats` 为准）。

### 互联网大厂（自建站，逐家适配）

腾讯、阿里巴巴、字节跳动、京东、网易、小米、快手、携程、哔哩哔哩、vivo、OPPO、知乎、大疆、滴滴、小红书

### Moka 白标招聘站（同一套爬虫复用，35 家）

中兴通讯、金山办公、巨人网络、吉利汽车、鹰角网络、文远知行、途虎养车、搜狐、迅雷、东方财富、雪球、悠星网络、恺英网络、三七互娱、微众银行、招银网络科技、极智嘉、九号公司、创维、云从科技、第四范式、元戎启行、SHEIN、奇安信、绿盟科技、深信服、均胜电子、贝壳、斗鱼、虎牙、58同城、作业帮、西山居

### 飞书招聘 SaaS 门户（同一套爬虫复用，12 家）

蔚来、小鹏汽车、得物、Momenta、商汤科技、霸王茶姬、零一万物、轻舟智航、途家、生数科技、Xheart、美图

### 外企（公开 API）

英伟达（Workday CXS）、亚马逊（中国区，amazon.jobs 公开 API）

### 暂不可用（配置保留，已禁用）

心动公司（双站均 0 岗）、蚂蚁集团（会把集团岗错标为蚂蚁）、百度 / 美团 / 华为（登录墙或风控 SDK 未破解）、拼多多（phantom 反爬）、米哈游（登录墙）

## 快速开始

```powershell
pip install -r requirements.txt
python main.py
# 浏览器打开 http://127.0.0.1:8686
```

启动时立即抓取一轮，首次运行会建库并抓取全部源，耗时取决于网络；之后按 `CRAWL_INTERVAL_MINUTES` 定时轮询。

> 定时任务随服务进程存活：关掉 `python main.py` 就不会再抓，需要常驻就保持进程运行。

### 其它运行模式

```powershell
# 全量抓取（不启动服务）：建表/迁移 + 并发抓取全部启用源并入库
python tools\run_full_crawl.py

# 仅测试数据源（不启动服务）：串行测试所有启用源，较慢
python tools\probe.py
python tools\probe.py tencent jd   # 只测指定源
```

### 配置项（`config.py`）

| 配置 | 默认值 | 说明 |
| --- | --- | --- |
| `HOST` / `PORT` | `127.0.0.1` / `8686` | Web 服务监听地址与端口 |
| `CRAWL_INTERVAL_MINUTES` | `30` | 定时抓取间隔（分钟） |
| `CRAWL_ON_STARTUP` | `True` | 启动时是否立即抓取一轮 |
| `PARALLEL_WORKERS` | `6` | 并发抓取线程数 |
| `MAX_JOBS_PER_SOURCE` | `10000` | 每源抓取上限（兜底，字节跳动已抓满） |
| `PAGE_SIZE` | `50` | 每页条数 |
| `REQUEST_TIMEOUT` / `REQUEST_RETRIES` | `15` / `2` | 请求超时（秒）与重试次数 |

## 功能特性

- **筛选与排序**：公司 / 城市 / 职类各取前 40 项；排序可选「按发布时间」「按抓取时间」
- **学历 / 年限徽标**：从岗位要求文本中自动抽取（部分源不提供该字段，徽标为空）
- **自动去重**：SQLite 主键 `(source, job_id)`，增量 upsert，同一岗位重复抓取不会产生重复行
- **健康状态**：每源独立记录成功 / 失败与错误信息，侧栏 15 秒轮询刷新
- **自动刷新**：页面每 5 分钟自动重拉职位与筛选选项；抓取进行中按钮显示「抓取中…」并禁用
- **城市归一化**：英文转中文、多城市拆分、去「市」后缀、去重
- **下架清理**：每轮抓取后自动删除本轮未再出现的岗位
- **旧库迁移**：`init_db` 自动补列（`education` / `experience`），无需手工重建库

## 项目结构

```
config.py            公司注册表（62 启用源）、抓取参数、端口
models.py            JobItem 数据模型（含 education/experience）
database.py          SQLite 读写、查询、聚合、增量迁移（jobs / source_status）
utils.py             HTML 清洗、城市/时间归一化、学历/年限抽取
crawlers/
  base.py            BaseCrawler：fetch_page 抽象、重试、会话
  tencent.py …       每家公司一个适配器（自建站）
  moka.py            Moka 平台（AES-128-CBC 解密）——复用于 35 家白标站
  feishu.py          飞书招聘 SaaS 门户——复用于 12 家
  workday.py         Workday CXS（英伟达等外企）
  amazon.py          amazon.jobs 公开 API
crawl_manager.py     并发抓取、失败隔离、状态上报
main.py              FastAPI + APScheduler 入口
templates/ static/   前端页面
tools/probe.py       数据源连通性测试
tools/run_full_crawl.py  全量抓取脚本
```

## API

| 接口 | 说明 |
| --- | --- |
| `GET /api/jobs?keyword=&company=&city=&category=&order=publish&page=1&page_size=20` | 职位查询（含 education/experience；`page_size` 上限 100） |
| `GET /api/facets` | 公司 / 城市 / 职类聚合（带计数） |
| `GET /api/stats` | 总量、最近更新时间、各源健康状态、是否抓取中 |
| `POST /api/refresh` | 手动触发一轮抓取（抓取中返回 `started: false`） |

## 数据说明

- 当前库内约 **3.7 万条**职位，来自 **62 个**已验证数据源
- 更新间隔：默认 **30 分钟**一轮，页面顶部显示最近更新时间
- 去重键：`(source, job_id)` —— 同一公司内岗位唯一；跨公司同名岗位各自保留
- 存储：SQLite（WAL 模式），库文件在 `data/jobs.db`（已在 `.gitignore` 中忽略，不会入库）
- 数据为抓取时刻的快照，可能滞后于官方页面；投递请以官方页面为准

## 新增数据源

1. 在 `crawlers/` 新建适配器，继承 `BaseCrawler`，实现 `fetch_page(page, page_size) -> list[JobItem]`
2. 在 `crawlers/__init__.py` 的 `_CRAWLERS` 注册
3. 在 `config.py` 的 `COMPANIES` 加一条 `{"key", "name", "crawler", "params"}`
4. `python tools\probe.py <key>` 验证

优先尝试平台复用：Moka（`https://app.mokahr.com/social-recruitment/{org}` 302 即有效）、飞书（`https://{sub}.jobs.feishu.cn` 存在即有效），零 / 低成本接入。

## 注意事项 / 免责

- **仅供个人学习研究**：本项目不隶属于任何一家所列公司，与它们无官方关联；数据版权归各公司所有
- **只抓公开接口**：不绕过登录墙、不破解验证码；遇到登录墙 / 风控的源一律禁用，不做规避
- **控制频率**：单页间隔 0.6 秒 + 30 分钟轮询，请勿调高并发或缩短间隔去压对方站点
- **代理**：`BaseCrawler` 已设置 `session.trust_env = False`，curl_cffi 需显式 `proxies={}`，避免系统代理干扰国内站点直连
