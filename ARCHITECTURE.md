# Life Archive — 人生档案馆
## 完整架构说明书

> 版本: 0.1.0
> 技术栈: FastAPI + SQLAlchemy + SQLite + Jinja2 + HTMX + Tailwind CSS
> 语言: Python 3.11

---

## 一、项目概述

人生档案馆 (Life Archive) 是一个个人生活记录与管理平台，用户可在本地部署并运行。
它提供了一个统一的界面来记录、搜索和管理用户生活中的各种维度数据，包括日常笔记、
阅读、观影、音乐、财务、健康、旅行、人际关系、目标习惯、时间胶囊、家居等。

设计哲学：
- **单一 SQLite 数据库** — 零外部依赖，数据完全本地化
- **HTMX + Jinja2 模板** — 无需前端构建工具，服务端渲染，渐进式交互
- **多维度数据模型** — 每类生活事件有专用表和结构化字段
- **FTS5 全文搜索** — 支持中英文混合搜索，jieba 中文分词预处理
- **RESTful API** — 支持 iOS Shortcuts 快捷指令快速捕捉
- **24 种条目类型** — 覆盖生活的方方面面

---

## 二、技术栈详情

| 层级 | 技术 | 说明 |
|------|------|------|
| Web 框架 | FastAPI | Python ASGI 框架，异步支持 |
| ORM | SQLAlchemy | ORM 映射，关系管理 |
| 数据库 | SQLite (WAL 模式) | 单文件存储，支持并发读写 |
| 模板引擎 | Jinja2 | 服务端 HTML 渲染 |
| 前端交互 | HTMX | AJAX/SSE/WebSocket，无 JS 框架 |
| 样式 | Tailwind CSS | CDN 引入，utility-first CSS |
| 中文分词 | jieba | FTS5 索引预处理 |
| 文件存储 | 本地文件系统 | UUID v4 重命名 + 目录分层 |

---

## 三、项目目录结构

```
life-archive/
├── server_manager.py      # 服务器管理脚本 (start/stop/restart/check)
├── start.bat              # Windows 启动批处理
├── stop.bat               # Windows 停止批处理
├── start.sh               # Linux/macOS 启动脚本
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板
├── .gitignore
├── README.md
├── data/
│   └── life_archive.db    # SQLite 主数据库文件
├── storage/               # 用户上传文件存储
│   └── YYYY/MM/DD/original/{uuid}.{ext}
├── exports/               # 导出的文件目录
├── app/
│   ├── __init__.py
│   ├── config.py          # 配置管理 (settings 对象)
│   ├── database.py        # 引擎/会话/FTS5 初始化
│   ├── main.py            # FastAPI 应用工厂 + lifespan
│   ├── models/            # SQLAlchemy ORM 模型
│   ├── routers/           # 路由处理器
│   ├── schemas/           # Pydantic V2 数据验证
│   ├── services/          # 业务逻辑层
│   ├── utils/             # 工具模块 (jieba 分词)
│   ├── static/            # 静态文件 (JS, CSS)
│   └── templates/         # Jinja2 模板
```

---

## 四、架构详解

### 4.1 应用启动流程 (lifespan)

FastAPI 的 `asynccontextmanager` lifespan 在启动时执行以下操作：

1. **数据库初始化** — 调用 `init_db()`：
   - 创建所有 ORM 表 (Entry, Tag, Media, 以及 20+ 个维度表)
   - 创建 FTS5 虚拟表 `entry_fts` (含 6 列)
   - 创建 5 个同步触发器 (entry INSERT/UPDATE/DELETE, entry_tags INSERT/DELETE)
   - 重建 FTS5 索引以包含维度模型的额外字段

2. **API Key 管理** — 如果 `.env` 中未配置 `API_KEY`，自动生成并打印

3. **未处理媒体恢复** — 扫描 `is_processed=False` 的 Media 记录，重新标记为已处理

4. **目录创建** — 确保 `storage/` 和 `exports/` 目录存在

5. **jieba 预加载** — 预热中文分词词典，避免首次 POST 延迟

### 4.2 数据库架构

#### SQLite 配置
- **WAL 模式** (`PRAGMA journal_mode=WAL`) — 提升并发读写性能
- **外键启用** (`PRAGMA foreign_keys=ON`) — 数据完整性
- **忙超时** (`PRAGMA busy_timeout=5000`) — 5 秒锁等待

#### 核心表结构

**entry (条目表)** — 所有记录的核心，每个条目一条记录
- `id` (PK, autoincrement)
- `title` (VARCHAR 200, nullable)
- `content` (TEXT, not null)
- `content_fts` (TEXT, jieba 分词后的内容，供 FTS5 使用)
- `timestamp_utc` (DATETIME, 绝对 UTC 时间，主要排序键)
- `local_timestamp` (DATETIME, 本地日历时间)
- `timezone` (VARCHAR 40, 时区标识)
- `location_name` (VARCHAR 200, 地点名称)
- `latitude`, `longitude` (FLOAT, WGS84 坐标)
- `mood` (VARCHAR 10, 心情 Emoji 或短标签)
- `weather` (VARCHAR 50)
- `entry_type` (VARCHAR 20, 条目类型)
- `is_favorite` (BOOLEAN, 星标)
- `word_count` (INTEGER, 词数统计)
- `embedding` (BLOB, 预留：向量嵌入)
- `embedding_model` (VARCHAR 100, 预留)
- `created_at`, `updated_at` (DATETIME, 审计字段)
- `checksum` (VARCHAR 64, SHA-256 去重)

**tag (标签表)**
- `id` (PK), `name` (VARCHAR 50, unique), `slug` (VARCHAR 50, unique),
  `color` (VARCHAR 7, 十六进制色), `description` (VARCHAR 200)

**entry_tags (条目-标签关联表)** — 多对多关系
- `entry_id` (FK → entry.id), `tag_id` (FK → tag.id) — 复合主键

**media (媒体文件表)**
- `id` (PK), `entry_id` (FK → entry.id)
- `original_filename` (用户原始文件名)
- `storage_filename` (UUID v4 重命名)
- `storage_path` (相对路径: YYYY/MM/DD/original/{uuid})
- `thumbnail_path` (缩略图路径)
- `media_type` (image/video/audio/document)
- `mime_type`, `file_size`, `width`, `height`, `duration`
- `exif_data` (JSON, EXIF 元数据)
- `taken_at` (EXIF 拍摄时间), `gps_latitude`, `gps_longitude`
- `camera_model`
- `is_processed` (后台处理状态)
- `processing_error` (处理错误信息)
- `checksum` (SHA-256 文件去重)

#### 维度模型表 (每个通过 entry_id 关联到 Entry)

| 维度 | 表名 | 关联 Entry 的 entry_type | 核心字段 |
|------|------|------------------------|----------|
| 读书笔记 | book | book | title, author, translator, isbn, rating (1-5), status (want/reading/finished/abandoned) |
| 影视 | movie_show | movie | title, director, country, year, genre, duration_min, rating, status (want/watching/finished/abandoned) |
| 音乐专辑 | music_album | (独立表) | title, artist, release_date, cover_path, track_count |
| 音乐曲目 | music_track | music | song_title, artist, album_id (FK), duration_sec, rating, lyric_excerpt |
| 演唱会 | music_concert | concert | artist, tour_name, venue, city, date, ticket_price, setlist |
| 工作 | job | job | company, title, department, start/end_date, description, salary_range |
| 项目 | project | project | name, role, job_id (FK), start/end_date, description, tech_stack, outcome |
| 财务(收支) | expense | expense/income | category, amount, currency, date, description, type (expense/income), receipt_path |
| 健康记录 | health_record | health | entry_id, weight_kg, bmi, blood_pressure_sys/dia, heart_rate, sleep_hours, steps, calories, mood_score |
| 体检报告 | checkup | checkup | hospital, doctor, test_name, result, date, report_path |
| 旅行 | trip | trip | name, start/end_date, destination, budget, actual_cost, description |
| 旅行地点 | trip_location | (trip 的子表) | name, arrival/departure_time, notes, lat/lon |
| 人物 | person | person | name, relation (family/friend/lover/colleague/acquaintance/mentor/teacher), first_meeting_date, description, photo_path |
| 关系里程碑 | relationship_milestone | (person 的子表) | type (meet/conflict/breakup/make_up/anniversary), date, description |
| 目标 | goal | goal | title, category (work/health/learning/life/finance/creative), target_date, deadline, progress (0-100), is_active |
| 习惯 | habit | habit | name, frequency (daily/weekly/monthly), streak_days, longest_streak, goal_date, color |
| 习惯日志 | habit_log | (habit 的子表) | date, completed, note |
| 时间胶囊 | time_capsule | capsule | title, content, open_date, label, is_opened |
| 搬家 | home_move | home_move | address, move_type (move_in/move_out), date, rent_mortgage, description |
| 家居物品 | home_item | home_item | name, category (furniture/electronic/clothing/book/kitchen/other), purchase_date, price, warranty_end, photo_path |
| 技能 | skill | skill | name, level (1-10), category (technical/creative/physical/social/language/other), learned_date, description |

#### FTS5 全文搜索

虚拟表 `entry_fts` 有 6 列：
1. `title` — 条目标题
2. `content` — 条目内容 (jieba 分词预处理后)
3. `location_name` — 地点名称
4. `tag_names` — 标签名 (GROUP_CONCAT)
5. `dimension_title` — 维度模型标题 (如书名、导演名、公司名等)
6. `dimension_detail` — 维度模型详细信息 (如作者、分类等)

**Token 配置**: `tokenizer: unicode61`, `prefix: 2,3` (CJK 双字前缀索引)

**同步触发器** (5 个):
- `trg_entry_fts_insert` — Entry 插入时同步
- `trg_entry_fts_update` — Entry 更新时同步
- `trg_entry_fts_delete` — Entry 删除时删除
- `trg_entry_tags_fts_insert` — 关联标签时更新 tag_names 列
- `trg_entry_tags_fts_delete` — 移除标签时更新 tag_names 列

当数据库存在旧版本 FTS5 表时，`init_db()` 会在启动时自动重建索引。

---

## 五、应用层架构

### 5.1 路由层 (两个独立 Router)

#### web.py — 服务端渲染路由 (HTMX)
前缀: 无 (挂载到根路径)
内容类型: HTML (partial/full)
用途: 浏览器前端的所有交互

| 路由 | 方法 | 功能 |
|------|------|------|
| `/` | GET | 首页 — 初始时间线 (20 条/页) |
| `/timeline` | GET | 时间线片段 — HTMX 无限滚动加载 |
| `/search` | GET | 搜索结果 — HTMX 部分渲染，支持分页 |
| `/entry/{id}` | GET | 单条详情视图 |
| `/entry` | POST | 创建新条目 |
| `/entry/{id}/favorite` | POST | 切换星标 |
| `/entry/{id}` | DELETE | 删除条目 |
| `/entry/{id}/edit` | POST | 编辑条目 |
| `/book` | GET/POST | 读书维度页面 |
| `/book/list` | GET | 读书列表片段 |
| `/finance` | GET | 财务维度页面 |
| `/expense` | POST | 创建收支记录 |
| `/finance/monthly` | GET | 月度财务汇总 |
| `/health-tracker` | GET | 健康追踪页面 |
| `/health/record` | POST | 创建健康记录 |
| `/health/records` | GET | 健康记录片段 |
| `/travel` | GET/POST | 旅行维度页面 |
| `/travel/list` | GET | 旅行列表片段 |
| `/people` | GET/POST | 人物维度页面 |
| `/people/list` | GET | 人物列表片段 |
| `/growth` | GET | 目标与习惯页面 |
| `/goal` | POST | 创建目标 |
| `/goals/list` | GET | 目标列表片段 |
| `/habit` | POST | 创建习惯 |
| `/habit/{id}/log` | POST | 打卡打卡 |
| `/habits/list` | GET | 习惯列表片段 |
| `/media` | GET/POST | 影视维度页面 |
| `/movie/list` | GET | 影视列表片段 |
| `/music` | GET | 音乐维度页面 |
| `/capsule` | GET/POST | 时间胶囊页面 |
| `/home` | GET | 家居页面 |
| `/home/move` | POST | 创建搬家记录 |
| `/home/item` | POST | 创建家居物品 |
| `/stats` | GET | 统计页面 |

#### api.py — RESTful API 路由
前缀: `/api/v1`
内容类型: JSON
认证: `X-API-Key` 请求头

| 路由 | 方法 | 功能 |
|------|------|------|
| `/api/v1/quick-capture` | POST | 快速捕捉 — 极简创建笔记 (iOS Shortcuts 专用) |
| `/api/v1/entries` | GET | 列出条目 (支持分页/类型/年份过滤) |
| `/api/v1/entries/{id}` | GET | 获取单条条目 |
| `/api/v1/search` | GET | FTS5 全文搜索 (返回高亮片段) |
| `/api/v1/stats` | GET | 快速统计信息 |

认证机制：
- `hmac.compare_digest` 常数时间比较，防止时序攻击
- 密钥存储在 `API_KEY` 环境变量中

---

## 六、业务逻辑层

### 6.1 Entry 服务 (entry_service.py)

核心业务逻辑：
1. **jieba 分词** — 写入 `content_fts` 列用于 FTS5 索引
2. **词数统计** — `count_words()` 使用 jieba 中文分词
3. **SHA-256 校验和** — 对 `title + content` 计算 SHA-256 用于去重检测
4. **标签自动创建** — `_ensure_tags()` 查找或创建标签，自动生成 slug
5. **软更新** — `update_entry()` 只更新非 None 的字段

### 6.2 媒体服务 (media_service.py)

1. **UUID v4 文件命名** — 防止文件名冲突
2. **YYYY/MM/DD 目录结构** — 本地可浏览的文件组织
3. **SHA-256 文件去重** — 相同文件只存一份
4. **后台处理队列** — 缩略图生成 + EXIF 提取 (通过 FastAPI BackgroundTasks)
5. **处理状态追踪** — `is_processed` 标志 + `processing_error` 记录

### 6.3 财务服务 (expense_service.py)

- 按类别汇总支出
- 月度收支汇总 (`get_monthly_summary`)
- 分类统计 (`categories: {category: total_amount}`)

### 6.4 习惯服务 (goal_service.py)

- 习惯打卡自动更新连续天数 (`streak_days`)
- 最长连续记录 (`longest_streak`)

### 6.5 搜索服务 (search_service.py)

混合搜索策略：
- **中文文本** → LIKE 模糊匹配 (`content LIKE '%关键词%'`)
- **英文文本** → FTS5 BM25 全文搜索
- 按条目类型过滤
- 按标签过滤
- BM25 排序 (相关度分数)
- 结果返回高亮片段 (`content_snippet`)

---

## 七、数据模型关系图

```
Entry (核心表)
  |
  |-- media (1:N) — 媒体附件 (images, videos, documents)
  |
  +-- entry_tags <--> tag (M:N) — 标签系统
  |
  +-- book (1:1) — 读书笔记
  |     fields: author, translator, isbn, rating (1-5), status (want/reading/finished/abandoned)
  |
  +-- movie_show (1:1) — 影视记录
  |     fields: director, country, year, genre, duration_min, rating (1-5), status
  |
  +-- music_track (1:1) — 音乐曲目
  |     fields: album_id (FK to music_album), song_title, artist, duration_sec, rating
  |
  +-- music_concert (1:1) — 演唱会记忆
  |     fields: artist, tour_name, venue, city, date, ticket_price, setlist
  |
  +-- job (1:1) — 工作记录
  |     fields: company, title, department, start/end_date, salary_range
  |     +-- project (1:N) — 项目
  |           fields: role, start/end_date, tech_stack, outcome
  |
  +-- expense (1:1) — 收支记录
  |     fields: category, amount, currency, date, type (expense/income)
  |
  +-- health_record (1:1) — 健康记录
  |     fields: weight_kg, bmi, blood_pressure, heart_rate, sleep_hours, steps, calories
  |
  +-- checkup (1:1) — 体检报告
  |     fields: hospital, doctor, test_name, result, date
  |
  +-- trip (1:1) — 旅行
  |     fields: name, start/end_date, destination, budget, actual_cost
  |     +-- trip_location (1:N) — 旅行地点
  |
  +-- person (1:1) — 人物
  |     fields: name, relation (family/friend/lover/colleague/acquaintance/mentor/teacher)
  |     +-- relationship_milestone (1:N) — 关系里程碑
  |
  +-- goal (1:1) — 目标
  |     fields: category, target_date, progress (0-100), is_active
  |
  +-- habit (1:1) — 习惯
  |     fields: frequency (daily/weekly/monthly), streak_days, longest_streak
  |     +-- habit_log (1:N) — 习惯日志
  |
  +-- time_capsule (1:1) — 时间胶囊
  |     fields: open_date, label, is_opened
  |
  +-- home_move (1:1) — 搬家记录
  |     fields: address, move_type (move_in/move_out), date
  |
  +-- home_item (1:1) — 家居物品
  |     fields: category, purchase_date, price, warranty_end
  |
  +-- skill (1:1) — 技能
  |     fields: level (1-10), category
  |
  +-- music_album (独立表) — 音乐专辑 (不被 Entry 引用)
  |     fields: title, artist, release_date, cover_path
  |     +-- music_track (N:1) — 曲目归属专辑
```

---

## 八、前端架构

### 8.1 模板结构

```
app/templates/
├── base.html              # 基础布局 (sidebar + header + modal + 全局 JS)
├── index.html             # 首页 — 完整时间线
├── components/
│   └── search_bar.html    # 搜索栏组件 (含 debouncing)
├── partials/
│   ├── entry_card.html    # 时间线卡片 (含收藏/编辑/删除按钮)
│   ├── entry_detail.html  # 条目详情视图
│   ├── timeline_feed.html # 分页加载的时间线片段
│   ├── search_results.html# 搜索结果列表
│   ├── book_list.html     # 读书列表
│   ├── goals_list.html    # 目标列表
│   ├── habits_list.html   # 习惯列表
│   ├── health_records.html # 健康记录
│   ├── movie_list.html    # 影视列表
│   ├── people_list.html   # 人物列表
│   ├── travel_list.html   # 旅行列表
│   ├── finance_summary.html # 财务汇总
│   └── empty_state.html   # 空状态提示
├── dimension_*.html       # 各维度专属页面 (book, finance, health, travel, etc.)
```

### 8.2 HTMX 交互模式

**无限滚动**:
```html
<div hx-get="/timeline?page=2"
     hx-trigger="revealed"
     hx-swap="afterend">
</div>
```

**搜索防抖**:
```html
<input hx-get="/search"
       hx-trigger="debounced-input changed delay:300ms"
       hx-ext="debounce"
       hx-target="#search-results">
```

**收藏切换**:
```html
<button hx-post="/entry/123/favorite"
        hx-target="#entry-123"
        hx-swap="outerHTML">
</button>
```

**删除**:
```html
<form hx-delete="/entry/123"
      hx-target="#entry-123"
      hx-swap="outerHTML">
</form>
```

**创建条目**:
```html
<form hx-post="/entry"
      hx-target="body"
      hx-swap="outerHTML"
      hx-headers='{"HX-Redirect": "/"}'>
</form>
```

### 8.3 HTMX 自定义扩展 (extensions.js)

**debounce 扩展**:
- 真实防抖 — 每次按键取消之前的定时器
- 配置: `hx-ext="debounce"` + `debounce-delay="300"`
- 在 `htmx:configRequest` 事件中拦截请求

**clear-on-search 扩展**:
- 搜索输入为空时自动清空时间线容器

### 8.4 静态文件

```
app/static/
├── js/
│   ├── htmx.min.js        # HTMX 库 (CDN 引入替代方案)
│   ├── app.js             # 主应用脚本 (当前空)
│   └── extensions.js      # HTMX 自定义扩展
```

### 8.5 条目类型前端展示

每个 `entry_type` 在 UI 上有对应的：
- 中文标签 (ENTRY_TYPE_LABELS): `note→碎片, journal→日记, book→读书笔记, ...`
- Emoji 图标 (ENTRY_TYPE_ICONS): `note→📝, milestone→🏆, ...`
- 颜色类 (ENTRY_TYPE_COLORS): 每种类型有 Tailwind 浅色背景 + 深色文字

---

## 九、API 端点详细文档

### 9.1 快速捕捉 (`POST /api/v1/quick-capture`)

**用途**: iOS Shortcuts / 外部设备快速创建笔记

**请求头**: `X-API-Key: <your_key>`

**请求体**:
```json
{
  "text": "今天在北京国贸喝了一杯好咖啡",
  "location_name": "国贸咖啡馆",
  "latitude": 39.9,
  "longitude": 116.47,
  "mood": "😊",
  "tags": ["生活", "咖啡"]
}
```

**响应** (201 Created):
```json
{
  "id": 42,
  "message": "已记录 ✓"
}
```

### 9.2 列出条目 (`GET /api/v1/entries`)

**查询参数**:
- `page` (default: 1, min: 1)
- `page_size` (default: 20, min: 1, max: 100)
- `entry_type` (可选)
- `year` (可选)

### 9.3 全文搜索 (`GET /api/v1/search`)

**查询参数**:
- `q` (required, min length 1) — 搜索关键词
- `page` (default: 1)
- `page_size` (default: 20)

**响应**:
```json
{
  "query": "国贸",
  "total": 3,
  "page": 1,
  "results": [
    {
      "entry": { /* EntryOut */ },
      "rank": -2.5,
      "title_highlighted": "国贸<mark>咖啡馆</mark>",
      "content_snippet": "今天在<mark>国贸</mark>发现了一家..."
    }
  ]
}
```

### 9.4 统计 (`GET /api/v1/stats`)

**响应**:
```json
{
  "total_entries": 1234,
  "total_media": 567,
  "total_tags": 45,
  "entries_this_week": 12,
  "top_tags": [{"name": "旅行", "count": 23}, ...]
}
```

---

## 十、配置系统 (config.py)

核心配置项：
- `DATABASE_PATH` — SQLite 数据库路径 (`data/life_archive.db`)
- `DATABASE_URL` — SQLAlchemy 连接字符串
- `STORAGE_ROOT` — 上传文件根目录 (`storage/`)
- `EXPORT_ROOT` — 导出文件目录 (`exports/`)
- `API_KEY` — API 认证密钥
- `API_KEY_PREFIX` — API 密钥前缀 (`life-archive-`)
- `HOST` / `PORT` — 监听地址 (127.0.0.1:8000)
- `FTS5_PREFIX_LENGTH` — FTS5 前缀索引长度 (2)
- `TIMELINE_PAGE_SIZE` — 时间线分页大小 (20)
- `SEARCH_PAGE_SIZE` — 搜索分页大小 (20)
- `PROJECT_ROOT` — 项目根目录

环境变量从 `.env` 文件加载 (pydantic-settings)

---

## 十一、启动与运行

### 启动方式

**方式 A: Python 直接调用**
```bash
python server_manager.py start    # 启动 (后台运行，自动打开浏览器)
python server_manager.py stop     # 优雅停止
python server_manager.py restart  # 先停后启
python server_manager.py check    # 检查状态
```

**方式 B: 批处理封装**
```bash
start.bat              # Windows 启动
start.bat stop         # Windows 停止
```

**方式 C: Shell 脚本**
```bash
bash start.sh start     # Linux/macOS 启动
bash start.sh log       # 查看日志
bash start.sh tail      # 实时跟踪日志
```

### 管理流程
1. `server_manager.py` 以 `CREATE_NEW_PROCESS_GROUP` 标志启动 uvicorn 子进程
2. PID 写入 `.life-archive.pid` 文件
3. 输出重定向到 `.life-archive.log`
4. 自动等待端口开放 (最多 45 秒)
5. 端口开放后自动调用 `start` 打开浏览器
6. `stop` 时读取 PID 文件，发送 SIGTERM，删除 PID 文件

---

## 十二、安全考量

1. **API Key 认证** — 所有 `/api/v1/*` 端点需要 `X-API-Key` 头
2. **常数时间比较** — `hmac.compare_digest` 防时序攻击
3. **WAL 模式** — 减少锁竞争，提高并发安全性
4. **外键约束** — `ondelete=CASCADE` 自动清理关联数据
5. **Pydantic V2 输入验证** — 所有 API 端点都有严格类型和范围校验
6. **SQLite 忙超时** — 5 秒等待，避免无限阻塞
7. **CORS 全放行** — 仅限本地部署 (permissive for local-only)

---

## 十三、待实现 / 规划中功能

1. **向量嵌入** — `Entry.embedding` 和 `Entry.embedding_model` 字段已预留，计划集成 Ollama 本地嵌入
2. **AI 辅助** — 计划接入本地 LLM 进行智能摘要、分类、标签建议
3. **导出功能** — `/export` 路由已注释，待实现数据导出 (JSON/Markdown)
4. **后台媒体处理** — `Media.is_processed` 机制已就位，但 `BackgroundTasks` 队列待实现
5. **用户认证** — 当前无用户系统，所有数据无权限隔离
6. **移动端 PWA** — 未实现 Progressive Web App 支持
7. **实时通知** — HTMX SSE 扩展可用于实时消息推送

---

## 十四、31 张数据库表完整清单

1. `entry` — 核心条目表
2. `tag` — 标签表
3. `entry_tags` — 条目标签关联表
4. `media` — 媒体文件表
5. `entry_fts` — FTS5 虚拟表 (全文搜索索引)
6. `book` — 读书笔记表
7. `movie_show` — 影视记录表
8. `music_album` — 音乐专辑表
9. `music_track` — 音乐曲目表
10. `music_concert` — 演唱会记录表
11. `job` — 工作记录表
12. `project` — 项目表
13. `expense` — 收支记录表
14. `health_record` — 健康记录表
15. `checkup` — 体检报告表
16. `trip` — 旅行表
17. `trip_location` — 旅行地点表
18. `person` — 人物表
19. `relationship_milestone` — 关系里程碑表
20. `goal` — 目标表
21. `habit` — 习惯表
22. `habit_log` — 习惯日志表
23. `time_capsule` — 时间胶囊表
24. `home_move` — 搬家记录表
25. `home_item` — 家居物品表
26. `skill` — 技能表

---

## 十五、文件存储规范

```
storage/
├── YYYY/
│   └── MM/
│       └── DD/
│           └── original/
│               └── {uuid-v4}.{ext}   # 物理文件
│           └── thumbnails/           # 缩略图 (可选)
```

- 原始文件以 UUID v4 重命名，防止文件名冲突和暴露原始路径
- 目录按日期分层，便于手动浏览
- 数据库存储 `original_filename`、`storage_path`、`thumbnail_path`

---

## 十六、入口点与调用链

```
server_manager.py:start_server()
    └── subprocess.Popen(uvicorn app.main:app ...)
            └── FastAPI lifespan startup
                    └── init_db()
                            ├── Base.metadata.create_all()
                            ├── create_fts5_tables()
                            └── _rebuild_fts_index()

用户浏览器
    └── http://127.0.0.1:8000/
            └── web.router.index()
                    └── list_entries(db)
                            └── SQL query: SELECT ... FROM entry ORDER BY timestamp_utc DESC
                    └── Jinja2.render("index.html", context)
```

---

*文档结束*
