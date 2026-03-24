#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PID_FILE="app.pid"

if [ ! -f "$PID_FILE" ]; then
    echo "未找到服务器进程"
    exit 1
fi

PID=$(cat "$PID_FILE")

if kill -0 $PID 2>/dev/null; then
    echo "正在停止服务器 (PID: $PID)..."
    kill $PID
    sleep 2
    
    if kill -0 $PID 2>/dev/null; then
        echo "强制停止服务器..."
        kill -9 $PID
    fi
    
    rm "$PID_FILE"
    echo "✅ 服务器已停止"
else
    echo "服务器进程不存在"
    rm "$PID_FILE"
fi
