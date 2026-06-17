# Life Archive v2 — 人生档案馆全景扩展蓝图

> **版本**: v2.0  
> **设计者**: Hermes（系统架构师视角）  
> **状态**: 第二阶段 — 全景扩展蓝图评审  
> **核心原则**: 不推翻现有代码，在现有架构上增量扩展

---

## 一、人生的 12 个维度

当前项目只有 Entry（笔记/日记），远远不够。下面是发散思维后整理的人生全维度分类体系：

| # | 维度 | 内容类型 | 对应数据模型 | 示例 |
|---|------|---------|-------------|------|
| 1 | **📝 日记/笔记** | 碎片想法、日常记录 | Entry (现有) | "今天天气很好" |
| 2 | **📚 读书笔记** | 书籍/文章的摘录、批注、感悟 | Book + BookReview | 《活着》书评+摘抄 |
| 3 | **🎬 影剧记录** | 电影、电视剧、纪录片、舞台剧 | MovieShow + Review | 《星际穿越》观后感 |
| 4 | **🎵 音乐记忆** | 歌曲、专辑、演唱会、歌单 | MusicTrack + Album + Concert | "2023.6.15 五月天演唱会" |
| 5 | **💼 职业轨迹** | 工作经历、项目、技能、绩效 | Job + Project + Skill | "2024年3月加入XX公司，主导XX项目" |
| 6 | **💰 财务年鉴** | 收入、支出、资产、投资 | Expense + Income + Investment | "2026年总支出 12.3万" |
| 7 | **🏃 健康追踪** | 体重、步数、睡眠、体检、症状 | HealthRecord + Checkup | "体重 68.5kg，血压 120/80" |
| 8 | **🗺️ 旅行足迹** | 旅行目的地、路线、照片、花费 | Trip + Location + PhotoLog | "2023年云南7日游，花费8200元" |
| 9 | **🏠 生活空间** | 搬家记录、房间布置、家具、家居物品 | Home + Room + Item | "2024年搬入国贸公寓，买了XX沙发" |
| 10 | **👥 人际关系** | 家人、朋友、恋人、同事、重要人物 | Person + Relationship + Milestone | "认识了小A，2019年至今" |
| 11 | **🎯 目标与成长** | 目标、习惯、学习计划、里程碑 | Goal + Habit + Milestone | "2026年目标：读50本书" |
| 12 | **🌱 时间胶囊** | 写给未来的自己、预测、愿望 | TimeCapsule + Prediction | "2030年打开：你实现了吗？" |

---

## 二、统一数据模型设计

### 2.1 设计哲学

- **Entry 是万能入口容器** — 所有维度的"记录"都通过 Entry 承载（标题、正文、时间、地点、标签、媒体）
- **专用模型是结构化增强** — 每个 Entry 可关联一个专用模型（如 Book、Expense），提供字段级查询能力
- **关系网络用 Person 模型承载** — 人际关系的"人"是独立实体，可跨维度引用
- **FTS5 统一搜索** — 所有维度的文本内容都写入 entry_fts，一次搜索覆盖全部人生

### 2.2 扩展 Entry.entry_type

```
当前: note, journal, milestone, dream, idea, travel
扩展后: 新增 book, movie, music, job, expense, health, trip, home, person, goal, capsule
```

### 2.3 新增数据模型清单

| 新表 | 核心字段 | 关联 |
|------|---------|------|
| `book` | entry_id, title, author, isbn, pages_total, pages_read, rating(1-5), quote, status(reading/finished/want) | Entry |
| `movie_show` | entry_id, title, director, country, year, genre, rating(1-5), duration_min, quote, status | Entry |
| `music_track` | entry_id, song_title, artist, album_id, duration_sec, rating(1-5), lyric_excerpt | Entry, MusicAlbum |
| `music_album` | title, artist, release_date, cover_path, track_count | standalone |
| `music_concert` | entry_id, artist, venue, city, date, ticket_price, setlist | Entry |
| `job` | entry_id, company, title, department, start_date, end_date, description, salary_range | Entry |
| `project` | job_id, name, role, start_date, end_date, description, tech_stack, outcome | Job |
| `expense` | entry_id, category, amount, currency, date, description, type(expense/income), receipt_path | Entry |
| `health_record` | entry_id, weight_kg, bmi, blood_pressure_sys, blood_pressure_dia, heart_rate, sleep_hours, steps, calories, mood_score, notes | Entry |
| `checkup` | entry_id, hospital, doctor, test_name, result, date, report_path | Entry |
| `trip` | entry_id, name, start_date, end_date, destination, budget, actual_cost, description | Entry |
| `trip_location` | trip_id, name, arrival_time, departure_time, notes, lat, lon | Trip |
| `person` | entry_id, name, relation(family/friend/lover/colleague/acquaintance), first_meeting_date, last_contact, description, photo_path, color | Entry |
| `relationship_milestone` | person_id, type(meet/conflict/breakup/make_up), date, description | Person |
| `goal` | entry_id, title, category(work/health/learning/life), target_date, deadline, progress(0-100), description, is_active | Entry |
| `habit` | entry_id, name, frequency(daily/weekly/monthly), streak_days, longest_streak, goal_date, color | Entry |
| `habit_log` | habit_id, date, completed(bool), note | Habit |
| `time_capsule` | entry_id, title, content, open_date, label, is_opened | Entry |
| `home_move` | entry_id, address, type(move_in/move_out), date, rent_mortgage, description | Entry |
| `home_item` | entry_id, name, category(furniture/electronic/clothing/other), purchase_date, price, warranty_end, description, photo_path | Entry |
| `skill` | entry_id, name, level(1-10), category(technical/creative/physical/social/language), learned_date, description | Entry |

### 2.4 关系网络

```
Person (1) ── (M) Relationship ── (M) Person
     │
     └── (1) ── (M) Entry (via entry_type=person)

Trip (1) ── (M) TripLocation
     └── (1) ── (M) Entry (via entry_type=trip, photos)

Job (1) ── (M) Project
     └── (1) ── (M) Entry (via entry_type=job)
     └── (M) Expense (via entry_type=expense, category=work)
```

---

## 三、前端界面架构（12 个页面/模块）

```
首页 Dashboard (仪表盘)
├── 📝 日记时间轴 (现有，保留为核心)
├── 📚 书影音
│   ├── 书单 (已读/在读/想读)
│   ├── 影单 (看过/想看)
│   └── 音乐 (单曲/专辑/演唱会)
├── 💼 职业
│   ├── 时间线 (公司→项目)
│   ├── 技能图谱
│   └── 收入趋势
├── 💰 财务
│   ├── 月度/年度支出总览
│   ├── 分类饼图
│   └── 资产趋势
├── 🏃 健康
│   ├── 体重/血压趋势图
│   ├── 习惯打卡日历
│   └── 体检报告上传
├── 🗺️ 旅行
│   ├── 足迹地图 (GIS)
│   ├── 旅行时间线
│   └── 花费统计
├── 👥 人际关系
│   ├── 人脉图谱
│   └── 重要日子提醒
├── 🎯 目标与成长
│   ├── 目标进度追踪
│   ├── 习惯热力图
│   └── 里程碑时间线
├── 🏠 生活空间
│   ├── 搬家时间线
│   └── 物品清单
├── 🌱 时间胶囊
│   ├── 未来的信
│   └── 预测与验证
└── ⚙️ 统计年鉴
    ├── 年度回顾 (自动生成)
    ├── 数据导出
    └── 数据可视化仪表板
```

---

## 四、技术实现路线图

### Phase 1: 数据模型扩展（骨架）

**目标**: 扩展 Entry 的 entry_type，创建所有新模型，让系统能创建和查询新类型数据。

**具体任务**:
1. 扩展 Entry.entry_type 枚举（新增 12 个类型）
2. 创建 20+ 个新模型的 SQLAlchemy 定义
3. 扩展 FTS5 触发器覆盖新表的 title/content 字段
4. 创建新的 Pydantic Schemas（BookCreate, ExpenseCreate 等）
5. 创建新的 Service 层函数
6. 创建新的 API 路由端点
7. 验证：创建各类型数据 → FTS5 搜索 → 正确返回

### Phase 2: 前端页面扩展

**目标**: 为每个维度创建独立的 HTMX 页面和模板。

**具体任务**:
1. 创建 Dashboard 首页（汇总卡片）
2. 为每个维度创建独立的 HTML 页面 + 路由
3. 创建各维度的表单模板（Modal 形式，复用现有模式）
4. 实现各维度的列表/时间轴视图
5. 实现各维度的详情视图
6. 验证：每个页面可独立访问、创建、搜索

### Phase 3: 统计与可视化

**目标**: 让数据"说话"——年度回顾、趋势图表、数据洞察。

**具体任务**:
1. 年度回顾自动生成（过去 365 天的数据聚合）
2. 财务统计（月度/年度支出、分类占比）
3. 健康趋势（体重/血压折线图）
4. 习惯打卡热力图（GitHub 风格）
5. 旅行足迹地图（Leaflet.js 轻量集成）
6. 技能成长雷达图
7. 验证：统计数据准确、图表渲染正确

### Phase 4: 智能与自动化

**目标**: 让系统变得"聪明"——自动关联、智能提醒、语义搜索。

**具体任务**:
1. 自动关联（同一人的多条记录自动关联到 Person）
2. 重要日子提醒（生日、纪念日）
3. 目标进度追踪与预警
4. 语义搜索（预留 embedding 接口）
5. 数据导出增强（按维度导出 Markdown）
6. 验证：自动化功能正确、提醒准确

---

## 五、关键设计决策

### Q1: 是否要拆分多个表，还是全部通过 Entry 承载？

**A**: 混合方案。Entry 承载所有"记录"（标题+正文+媒体），专用表承载"结构化数据"（评分、金额、日期范围等）。这样：
- 搜索统一走 FTS5（通过 Entry）
- 统计查询走专用表（结构化字段可直接 SUM/AVG）
- 关系网络通过 Person 模型连接

### Q2: 前端用 HTMX 还是引入少量 JS 图表库？

**A**: 坚持 HTMX + Jinja2 原则。但允许：
- 引入 Chart.js（CDN）做轻量图表 — 它是纯 JS 库，不构建、不打包
- 引入 Leaflet（CDN）做地图 — 同上
- 其余全部 HTMX 无刷新交互

### Q3: 如何处理"年度回顾"这样的自动生成？

**A**: 
- 计算型：每次请求时实时计算（数据量不大时 < 100ms）
- 存储型：年度回顾生成后缓存为 JSON，次年再生成新数据
- 触发型：每月 1 日自动触发"月度总结"任务（用 BackgroundTasks）

### Q4: 30 年可读性如何保证？

**A**: 
- 所有维度都支持按类型导出为 Markdown + YAML Frontmatter
- 财务导出为 CSV（通用格式）
- 健康数据导出为 JSON
- 媒体文件保留原始格式
- 导出目录结构：`exports/YYYY/type_name/`

---

## 六、实施优先级建议

考虑到项目规模，建议按以下优先级实施：

| 优先级 | 模块 | 理由 |
|--------|------|------|
| **P0** | 读书笔记 + 书影音 | 最常用、最易实现、数据量可控 |
| **P1** | 财务年鉴 | 结构化程度高、统计价值大 |
| **P2** | 健康追踪 | 高频记录、趋势有价值 |
| **P3** | 旅行足迹 | 与现有 Entry 重叠度高 |
| **P4** | 人际关系 | 社交价值高、可关联其他维度 |
| **P5** | 目标与成长 | 需要 habit_log 等子表 |
| **P6** | 职业轨迹 | 与财务/旅行有交叉 |
| **P7** | 生活空间 | 低频、可延后 |
| **P8** | 时间胶囊 | 趣味性强、实现简单 |
| **P9** | 统计年鉴 | 依赖前面所有模块的数据 |
| **P10** | 智能自动化 | 最后锦上添花 |

---

## 七、文件变更预估

| 文件/目录 | 操作 | 预估行数 |
|-----------|------|---------|
| `app/models/entry.py` | 修改 entry_type 枚举 | +5 |
| `app/models/book.py` | 新建 | ~80 |
| `app/models/movie_show.py` | 新建 | ~70 |
| `app/models/music.py` | 新建 | ~120 |
| `app/models/job.py` | 新建 | ~100 |
| `app/models/expense.py` | 新建 | ~80 |
| `app/models/health.py` | 新建 | ~150 |
| `app/models/trip.py` | 新建 | ~100 |
| `app/models/person.py` | 新建 | ~120 |
| `app/models/goal.py` | 新建 | ~100 |
| `app/models/habit.py` | 新建 | ~100 |
| `app/models/capsule.py` | 新建 | ~50 |
| `app/models/home.py` | 新建 | ~100 |
| `app/models/skill.py` | 新建 | ~60 |
| `app/models/__init__.py` | 修改 | +20 |
| `app/models/fts.py` | 修改（扩展触发器） | +150 |
| `app/schemas/` | 新增 ~12 个 schema 文件 | ~500 |
| `app/services/` | 新增 ~12 个 service 文件 | ~800 |
| `app/routers/web.py` | 修改（新增路由） | +300 |
| `app/routers/api.py` | 修改（新增路由） | +200 |
| `app/templates/` | 新增 ~15 个模板文件 | ~2000 |
| `app/templates/partials/` | 新增 ~20 个片段 | ~1500 |
| **总计** | | **~6000+ 新代码行** |

---

## 八、总结

这不是一个"日记应用"的扩展，而是一个**人生操作系统**的雏形。

核心价值不在于"记录了多少"，而在于"回望时能看到什么"。

30 年后，当有人打开这个系统，他看到的不应只是零散的笔记，而是一条完整的人生曲线——读过的书、去过的地方、爱过的人、达成过的目标、健康的变化、财富的积累。

**这，才是"人生档案馆"的真正含义。**

---

**以上是全景扩展蓝图。**

## 已完成工作

### Phase 1: 数据模型层 ✅
- Entry.entry_type 枚举扩展至 24 种类型
- 21 个新数据模型创建并注册
- FTS5 搜索扩展（新增 dimension_title/dimension_detail 列）
- 25 个 Pydantic Schemas 创建
- 12 个 Service 层函数创建
- 24 个路由端点创建（web.py）

### Phase 2: 前端页面层 ✅
- base.html 更新（侧边栏导航、新记录模态框）
- 11 个维度页面创建（book/finance/health/travel/people/growth/media/music/capsule/home/stats）
- 8 个 partial 模板创建

### Phase 3: 统计年鉴 ✅
- 年度报告服务创建（按年/按月统计）
- stats 页面增强（年份选择器、年度报告视图）

## 验证结果
- 24/24 路由全部返回 200 OK
- 7/7 种新类型条目创建成功
- FTS5 搜索跨维度工作正常

## 待完善工作
- 更多交互功能（编辑/删除条目）
- 数据可视化图表
- 移动端优化
- 更多维度页面完善

---

请您审阅这份设计。关键问题需要您决策：

1. **实施顺序**：我建议从 P0（书影音）开始，还是您有偏好的模块？
2. **范围控制**：20+ 新模型、6000+ 行代码，是一次性全做，还是分 Phase 逐步推进？
3. **前端复杂度**：Dashboard 首页是否现在就做，还是等数据模型稳定后再做？

确认后我们进入 Phase 1 的代码实现。
