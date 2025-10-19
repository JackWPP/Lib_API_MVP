## 📘 Librarian 智能体 API 架构与部署文档（MVP版本）

### ✅ 项目目标

构建一个轻量化的情报存储与查询系统，使 Scout 智能体可以通过 HTTP 接口写入结构化竞品情报数据，供 Strategist 智能体调用查询分析。

---

### 🧱 技术栈

* 后端框架：FastAPI
* 数据库：SQLite（本地文件级轻量DB）
* 数据格式：JSON（POST传入，GET返回）
* 部署环境：本地或公网 Linux 服务器

---

### 🗂️ 数据结构设计（SQLite）

数据库文件名：`scoutmind.db`
表名：`intel_logs`

| 字段名         | 类型      | 描述                   |
| ----------- | ------- | -------------------- |
| id          | INTEGER | 主键，自增                |
| date        | TEXT    | 事件日期 yyyy-mm-dd      |
| competitor  | TEXT    | 竞品名称                 |
| product     | TEXT    | 产品名称（可选）             |
| event_type  | TEXT    | 事件类型（如 price_change） |
| sentiment   | TEXT    | 情绪标签（正面/中性/负面）       |
| description | TEXT    | 情报简述                 |
| source      | TEXT    | 来源链接/网站名             |

---

### 🔌 API 设计

#### POST `/api/intel`

* 📥 功能：接收 Scout 智能体提交的情报数据
* 请求 JSON 格式：

```json
{
  "date": "2025-10-18",
  "competitor": "CompetitorX",
  "product": "X-Pro",
  "event_type": "price_change",
  "sentiment": "中性",
  "description": "X-Pro降价15%，现售价499元",
  "source": "https://example.com/news/123"
}
```

* 返回结果：`{"status": "ok", "id": 1}`

#### GET `/api/intel`

* 🔍 功能：按条件筛选情报（供 Strategist 查询）
* 支持参数：

  * `competitor`
  * `event_type`
  * `sentiment`
  * `date_start` + `date_end`
* 返回：JSON 列表

#### 可选：GET `/api/summary`

* 返回每个竞品的情报数量、情绪分布等统计信息

---

### ⚙️ 快速搭建步骤

#### 1. 安装依赖

```bash
pip install fastapi uvicorn pydantic
```

#### 2. 初始化数据库

使用 Python 或 SQLite GUI 工具创建 `scoutmind.db` 文件，并执行：

```sql
CREATE TABLE intel_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  date TEXT,
  competitor TEXT,
  product TEXT,
  event_type TEXT,
  sentiment TEXT,
  description TEXT,
  source TEXT
);
```

#### 3. 启动服务（开发模式）

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

---

### 🧠 与智能体连接建议

* Scout 智能体将情报以 JSON 格式 POST 到 `/api/intel`
* Librarian 智能体可配置 GET `/api/intel?competitor=X&event_type=Y` 查询指定内容
* Strategist 智能体则可以请求后端做聚合分析（或直接由你完成分析后交给它）

---

### 🔐 安全建议（进阶）

* 使用 token 认证保护 API
* 加入 CORS 白名单
* 日志记录与错误处理

---

如需代码模板或接口模拟器，可继续提出，我可以补充完整代码示例。
