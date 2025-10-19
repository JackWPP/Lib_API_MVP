#!/bin/bash

# 简化部署脚本 - 无鉴权，仅端口访问
# Simple Deployment Script - No Auth, Port Only

set -e

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# 获取脚本所在目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd ${SCRIPT_DIR}

print_message "🚀 Librarian API 简化部署开始..."

# 步骤 1: 安装依赖
print_step "安装 Python 依赖..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install --upgrade pip

# 检查是否有可用的依赖，如果没有则安装基本依赖
if ! python -c "import fastapi, uvicorn, pydantic, python_dotenv" 2>/dev/null; then
    echo "安装基本依赖包..."
    pip install fastapi uvicorn pydantic python-multipart python-dotenv --no-deps
else
    echo "依赖已存在，跳过安装"
fi

# 步骤 2: 配置环境变量
print_step "配置环境变量..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    print_message "已复制配置文件到 .env"

    # 询问用户端口配置
    echo ""
    echo "请配置服务端口："
    read -p "端口 (默认 8888): " USER_PORT
    if [ ! -z "$USER_PORT" ]; then
        sed -i "s/PORT=8888/PORT=${USER_PORT}/g" .env
    fi

    echo ""
    print_message "✅ 环境配置完成"
    print_message "如需修改配置，请编辑 .env 文件"
fi

# 步骤 3: 初始化数据库
print_step "初始化数据库..."
source venv/bin/activate
python database.py

# 步骤 4: 创建启动脚本
print_step "创建启动脚本..."
cat > start-simple.sh << 'EOF'
#!/bin/bash

# 简化启动脚本
cd $(dirname $0)

# 激活虚拟环境
source venv/bin/activate

# 加载环境变量
export $(cat .env | grep -v '^#' | xargs)

# 启动应用
python main.py
EOF

chmod +x start-simple.sh

# 步骤 5: 创建后台运行脚本
cat > start-background.sh << 'EOF'
#!/bin/bash

# 后台运行脚本
cd $(dirname $0)

# 激活虚拟环境
source venv/bin/activate

# 加载环境变量
export $(cat .env | grep -v '^#' | xargs)

# 启动应用 (后台运行)
nohup python main.py > librarian-api.log 2>&1 &

# 记录 PID
echo $! > librarian-api.pid

echo "🚀 Librarian API 已在后台启动"
echo "📋 进程 ID: $(cat librarian-api.pid)"
echo "📁 日志文件: librarian-api.log"
echo ""
echo "🛑 停止服务: ./stop-service.sh"
echo "📊 查看日志: tail -f librarian-api.log"
EOF

chmod +x start-background.sh

# 步骤 6: 创建停止脚本
cat > stop-service.sh << 'EOF'
#!/bin/bash

# 停止服务脚本
cd $(dirname $0)

if [ -f "librarian-api.pid" ]; then
    PID=$(cat librarian-api.pid)
    if kill -0 $PID 2>/dev/null; then
        kill $PID
        rm librarian-api.pid
        echo "✅ Librarian API 已停止 (PID: $PID)"
    else
        echo "❌ 进程不存在或已停止"
        rm librarian-api.pid
    fi
else
    echo "❌ 未找到 PID 文件，服务可能未运行"
fi
EOF

chmod +x stop-service.sh

# 步骤 7: 创建状态检查脚本
cat > status.sh << 'EOF'
#!/bin/bash

# 状态检查脚本
cd $(dirname $0)

echo "📊 Librarian API 状态检查"
echo "=========================="

# 检查进程
if [ -f "librarian-api.pid" ]; then
    PID=$(cat librarian-api.pid)
    if kill -0 $PID 2>/dev/null; then
        echo "✅ 服务状态: 运行中 (PID: $PID)"

        # 检查端口
        if [ -f ".env" ]; then
            PORT=$(grep PORT .env | cut -d'=' -f2)
            if netstat -tlnp 2>/dev/null | grep -q ":${PORT} "; then
                echo "✅ 端口状态: ${PORT} 端口正常监听"
            else
                echo "❌ 端口状态: ${PORT} 端口未监听"
            fi
        fi
    else
        echo "❌ 服务状态: 进程不存在"
        rm librarian-api.pid
    fi
else
    echo "❌ 服务状态: 未运行"
fi

# 检查数据库
if [ -f "scoutmind.db" ]; then
    echo "✅ 数据库: 存在"
    SIZE=$(du -h scoutmind.db | cut -f1)
    echo "📊 数据库大小: ${SIZE}"
else
    echo "❌ 数据库: 不存在"
fi

# 检查日志
if [ -f "librarian-api.log" ]; then
    echo "✅ 日志文件: 存在"
    LINES=$(wc -l < librarian-api.log)
    echo "📊 日志行数: ${LINES}"
else
    echo "❌ 日志文件: 不存在"
fi

echo ""
echo "🔗 访问地址："
if [ -f ".env" ]; then
    PORT=$(grep PORT .env | cut -d'=' -f2)
    echo "   - API: http://localhost:${PORT}/api/"
    echo "   - 文档: http://localhost:${PORT}/docs"
    echo "   - 健康检查: http://localhost:${PORT}/health"
fi
EOF

chmod +x status.sh

# 完成
print_step "部署完成！"

echo ""
print_message "🎉 Librarian API 简化部署成功！"
echo ""
echo "📋 管理命令："
echo "   - 前台运行: ./start-simple.sh"
echo "   - 后台运行: ./start-background.sh"
echo "   - 停止服务: ./stop-service.sh"
echo "   - 查看状态: ./status.sh"
echo "   - 查看日志: tail -f librarian-api.log"
echo ""
echo "🔧 配置文件："
echo "   - 环境变量: .env"
echo "   - 数据库: scoutmind.db"
echo ""
echo "🚀 建议启动方式："
echo "   1. 开发测试: ./start-simple.sh"
echo "   2. 生产运行: ./start-background.sh"
echo ""
print_message "现在你可以启动服务了！"