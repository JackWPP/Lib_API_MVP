# 🚀 Librarian API 简化部署指南

**无鉴权、无 Nginx、仅端口访问的轻量级部署方案**

## 📋 概述

这是一个极简的部署方案，特点：
- ✅ **无 API 鉴权** - 无需 Token 认证
- ✅ **直接端口访问** - 无需 Nginx 反向代理
- ✅ **一键部署** - 自动化脚本处理所有配置
- ✅ **多端口支持** - 可自定义端口，支持多服务共存
- ✅ **后台运行** - 支持守护进程模式

## ⚡ 一键部署

### 第一步：运行部署脚本

```bash
# 克隆项目
git clone <your-repo-url>
cd Lib_API_MVP

# 运行简化部署脚本
./simple-deploy.sh
```

### 第二步：配置端口

部署脚本会询问你想要使用的端口：
```
请配置服务端口：
端口 (默认 8888): 9999  # 输入你想要的端口
```

### 第三步：启动服务

```bash
# 后台运行（推荐）
./start-background.sh

# 或前台运行（开发调试）
./start-simple.sh
```

## 🔧 管理命令

### 服务管理

```bash
# 启动服务
./start-background.sh    # 后台运行
./start-simple.sh        # 前台运行

# 停止服务
./stop-service.sh

# 查看状态
./status.sh

# 查看日志
tail -f librarian-api.log
```

### 配置管理

```bash
# 编辑配置
nano .env

# 查看当前配置
cat .env
```

## ⚙️ 配置说明

### 环境变量 (.env)

```bash
# 服务器配置
HOST=0.0.0.0
PORT=8888                    # 🎯 自定义端口

# 数据库配置
DB_PATH=./scoutmind.db

# 日志配置
LOG_LEVEL=INFO               # DEBUG/INFO/WARNING/ERROR

# CORS 配置
CORS_ORIGINS=*               # 允许所有源访问
```

### 修改端口

1. 编辑 `.env` 文件：
   ```bash
   nano .env
   # 修改 PORT=8888 为你想要的端口
   ```

2. 重启服务：
   ```bash
   ./stop-service.sh
   ./start-background.sh
   ```

## 🌐 访问地址

部署后可通过以下地址访问：

假设你设置的端口是 `8888`：

- **API 接口**: `http://your-server:8888/api/`
- **API 文档**: `http://your-server:8888/docs`
- **健康检查**: `http://your-server:8888/health`

### API 使用示例

#### 提交情报数据
```bash
curl -X POST "http://your-server:8888/api/intel" \
     -H "Content-Type: application/json" \
     -d '{
       "date": "2025-10-18",
       "competitor": "CompetitorX",
       "event_type": "price_change",
       "sentiment": "中性",
       "description": "X-Pro降价15%，现售价499元",
       "source": "https://example.com/news/123"
     }'
```

#### 查询情报数据
```bash
# 查询所有数据
curl "http://your-server:8888/api/intel"

# 按条件查询
curl "http://your-server:8888/api/intel?competitor=CompetitorX&sentiment=中性"
```

#### 获取统计摘要
```bash
curl "http://your-server:8888/api/summary"
```

## 🏗️ 服务器部署建议

### 多端口部署

如果你在同一台服务器上运行多个服务：

```bash
# 服务 1: 端口 8888
PORT=8888 ./start-background.sh

# 服务 2: 端口 9999
PORT=9999 ./start-background.sh

# 服务 3: 端口 7777
PORT=7777 ./start-background.sh
```

### 防火墙配置

确保服务器开放了相应端口：

```bash
# Ubuntu/Debian
sudo ufw allow 8888

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=8888/tcp
sudo firewall-cmd --reload
```

### 自动启动配置

#### 方法 1: 使用 crontab

```bash
# 编辑 crontab
crontab -e

# 添加自动重启任务（每小时检查一次）
0 * * * * cd /path/to/Lib_API_MVP && ./check-and-restart.sh
```

#### 方法 2: 创建检查脚本

```bash
# 创建健康检查脚本
cat > check-and-restart.sh << 'EOF'
#!/bin/bash
cd $(dirname $0)

if ! ./status.sh | grep -q "✅ 服务状态: 运行中"; then
    echo "$(date): 服务异常，正在重启..."
    ./stop-service.sh
    sleep 5
    ./start-background.sh
    echo "$(date): 服务已重启"
fi
EOF

chmod +x check-and-restart.sh
```

## 📊 监控和日志

### 查看运行状态

```bash
# 检查服务状态
./status.sh

# 查看实时日志
tail -f librarian-api.log

# 查看最近的错误
grep ERROR librarian-api.log | tail -10
```

### 数据库管理

```bash
# 查看数据库大小
du -h scoutmind.db

# 备份数据库
cp scoutmind.db scoutmind_$(date +%Y%m%d_%H%M%S).db.backup

# 查看数据记录数
sqlite3 scoutmind.db "SELECT COUNT(*) FROM intel_logs;"
```

## 🚨 故障排除

### 常见问题

#### 1. 端口被占用

```bash
# 检查端口占用
netstat -tlnp | grep :8888

# 杀死占用进程
sudo kill -9 <PID>

# 或修改端口
nano .env  # 修改 PORT 值
```

#### 2. 服务启动失败

```bash
# 查看详细错误
cat librarian-api.log

# 检查 Python 环境
source venv/bin/activate
python -c "import fastapi; print('FastAPI OK')"

# 重新初始化数据库
python database.py
```

#### 3. 无法访问服务

```bash
# 检查服务状态
./status.sh

# 检查防火墙
sudo ufw status

# 检查服务器 IP
curl http://localhost:8888/health
```

### 性能优化

#### 1. 数据库优化

```bash
# 清理旧数据（可选）
sqlite3 scoutmind.db "DELETE FROM intel_logs WHERE date < '2024-01-01';"

# 优化数据库
sqlite3 scoutmind.db "VACUUM;"
```

#### 2. 日志管理

```bash
# 清理日志文件
> librarian-api.log

# 设置日志轮转
echo "*/day * * * * cd /path/to/Lib_API_MVP && > librarian-api.log" | crontab -
```

## 🔄 数据迁移

如果你从有鉴权版本迁移到无鉴权版本：

```bash
# 1. 备份现有数据库
cp scoutmind.db scoutmind_backup.db

# 2. 使用新代码
git pull  # 获取最新代码

# 3. 重新部署
./simple-deploy.sh

# 4. 数据会自动保留
```

## 🎯 最佳实践

1. **端口选择**: 使用 `8000-9999` 范围内的端口
2. **定期备份**: 每周备份数据库文件
3. **监控日志**: 定期检查错误日志
4. **防火墙**: 只开放必要的端口
5. **更新维护**: 定期更新代码和依赖

## 📞 支持

如遇问题：

1. 检查 `librarian-api.log` 日志文件
2. 运行 `./status.sh` 查看服务状态
3. 确认端口和防火墙配置
4. 查看本文档的故障排除部分

---

**简化部署的优势：**
- 🚀 **快速部署** - 一条命令搞定
- 🎯 **端口灵活** - 支持多服务共存
- 🔧 **配置简单** - 只需修改端口
- 📊 **易于管理** - 完整的管理脚本
- 🛡️ **稳定可靠** - 自动重启机制