#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PID_FILE="app.pid"
LOG_FILE="app.log"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 $PID 2>/dev/null; then
        echo "✅ 服务器正在运行 (PID: $PID)"
        echo "📱 访问地址: http://localhost:9876"
        if [ -f "$LOG_FILE" ]; then
            echo -e "\n📝 最近的日志:"
            tail -10 "$LOG_FILE"
        fi
    else
        echo "❌ 服务器进程不存在 (PID 文件存在但进程已结束)"
        rm "$PID_FILE"
    fi
else
    echo "❌ 服务器未运行"
fi
