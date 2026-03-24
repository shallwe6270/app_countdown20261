#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PID_FILE="app.pid"
LOG_FILE="app.log"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 $PID 2>/dev/null; then
        echo "服务器已经在运行中 (PID: $PID)"
        exit 1
    else
        rm "$PID_FILE"
    fi
fi

echo "正在启动软件使用时长计时器..."
nohup python3 app.py > "$LOG_FILE" 2>&1 &
PID=$!
echo $PID > "$PID_FILE"

echo "✅ 服务器已启动 (PID: $PID)"
echo "📱 访问地址: http://localhost:9876"
echo "📝 日志文件: $LOG_FILE"
echo "🔄 停止服务器: ./stop.sh"
