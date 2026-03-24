#!/usr/bin/env python3
import subprocess
import sys

print("=" * 60)
print("🧪 权限检测工具")
print("=" * 60)

script = 'tell application "System Events" to get name of first application process whose frontmost is true'

try:
    result = subprocess.run(
        ['osascript', '-e', script],
        capture_output=True,
        text=True,
        timeout=2
    )
    
    if result.returncode == 0 and result.stdout.strip():
        print("✅ 权限正常！")
        print(f"当前前台应用: {result.stdout.strip()}")
        print("\n🎉 计时器应该可以正常工作了！")
    else:
        print("❌ 权限不足！")
        print(f"\n错误信息: {result.stderr}")
        print("\n" + "=" * 60)
        print("📋 请按以下步骤授予权限：")
        print("=" * 60)
        print("1. 打开 系统设置 > 隐私与安全性")
        print("2. 找到 辅助功能 (Accessibility)")
        print("3. 点击锁图标进行解锁")
        print("4. 添加终端应用 (Terminal 或 iTerm)")
        print("5. 勾选终端应用的复选框")
        print("6. 完全退出终端并重新打开")
        print("7. 再次运行此脚本测试")
        print("=" * 60)
        sys.exit(1)
        
except Exception as e:
    print(f"❌ 发生错误: {e}")
    sys.exit(1)
