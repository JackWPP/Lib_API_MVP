# 📚 Librarian Intelligence API

**轻量级情报存储与查询系统 - 无鉴权、直接端口访问**

为 AI 智能体提供简洁的竞品情报数据管理能力，支持 Scout 智能体提交数据和 Strategist 智能体查询分析。

## 🎯 特点

- ✅ **无鉴权设计** - 无需 API Token，直接访问
- ✅ **端口访问** - 无需 Nginx，直接通过端口访问
- ✅ **一键部署** - 自动化脚本处理所有配置
- ✅ **多端口支持** - 支持自定义端口，便于多服务共存
- ✅ **SQLite 数据库** - 轻量级，无需额外数据库服务
- ✅ **自动 API 文档** - Swagger UI 支持

## 🚀 快速开始

### 一键部署

```bash
# 克隆项目
git clone <your-repo-url>
cd Lib_API_MVP

# 运行部署脚本
./simple-deploy.sh

# 启动服务
./start-background.sh
```

### 手动部署

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置环境变量
cp .env.example .env
nano .env  # 修改端口等配置

# 3. 初始化数据库
python database.py

# 4. 启动服务
python main.py
```

## 🌐 访问地址

假设你设置的端口是 `8888`：

- **API 接口**: `http://your-server:8888/api/`
- **API 文档**: `http://your-server:8888/docs`
- **健康检查**: `http://your-server:8888/health`

## 📡 API 接口

### 提交情报数据

```bash
curl -X POST "http://your-server:8888/api/intel" \
     -H "Content-Type: application/json" \
     -d '{
       "date": "2025-10-18",
       "competitor": "CompetitorX",
       "event_type": "price_change",
       "sentiment": "中性",
       "description": "产品降价15%",
       "source": "https://example.com/news/123"
     }'
```

### 查询情报数据

```bash
# 查询所有数据
curl "http://your-server:8888/api/intel"

# 按条件查询
curl "http://your-server:8888/api/intel?competitor=CompetitorX"
curl "http://your-server:8888/api/intel?sentiment=负面&date_start=2025-10-01"
```

### 获取统计摘要

```bash
curl "http://your-server:8888/api/summary"
```

## ⚙️ 配置

编辑 `.env` 文件：

```bash
# 服务器配置
HOST=0.0.0.0
PORT=8888                # 自定义端口

# 数据库配置
DB_PATH=./scoutmind.db   # 数据库路径

# 日志配置
LOG_LEVEL=INFO           # DEBUG/INFO/WARNING/ERROR

# CORS 配置
CORS_ORIGINS=*           # 允许所有源
```

## 🛠️ 管理命令

```bash
./start-background.sh    # 后台启动
./start-simple.sh        # 前台启动
./stop-service.sh        # 停止服务
./status.sh              # 查看状态
tail -f librarian-api.log # 查看日志
```

## 🔄 多端口部署

在一台服务器上运行多个实例：

```bash
# 实例 1
cp .env .env.1
echo "PORT=8888" > .env.1
PORT=8888 ./start-background.sh

# 实例 2
cp .env .env.2
echo "PORT=8889" > .env.2
PORT=8889 ./start-background.sh
```

## 📊 数据结构

每个情报记录包含：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | string | ✅ | 日期 (YYYY-MM-DD) |
| competitor | string | ✅ | 竞品名称 |
| product | string | ❌ | 产品名称 |
| event_type | string | ✅ | 事件类型 |
| sentiment | string | ✅ | 情绪 (正面/中性/负面) |
| description | string | ✅ | 描述 |
| source | string | ✅ | 来源链接 |

## 🎯 使用场景

- **竞品情报收集** - AI 智能体提交竞品动态
- **市场趋势分析** - 查询和分析市场数据
- **内部知识库** - 存储和查询结构化信息
- **数据中台** - 为其他应用提供数据接口

## 🔧 故障排除

```bash
# 检查端口占用
netstat -tlnp | grep :8888

# 查看错误日志
grep ERROR librarian-api.log

# 重启服务
./stop-service.sh
./start-background.sh
```

## 📁 文件结构

```
Lib_API_MVP/
├── main.py              # 主应用文件
├── database.py          # 数据库管理
├── models.py            # 数据模型
├── requirements.txt     # Python 依赖
├── .env.example         # 环境变量模板
├── simple-deploy.sh     # 一键部署脚本
├── examples.py          # 使用示例
├── README.md           # 项目说明
└── SIMPLE_DEPLOY.md    # 详细部署文档
```

## 📞 支持

详细文档请参考：
- [SIMPLE_DEPLOY.md](SIMPLE_DEPLOY.md) - 详细部署指南
- [examples.py](examples.py) - 完整使用示例

## 📄 许可证

MIT License