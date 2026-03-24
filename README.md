# 软件使用时长计时器

一个自动监控你电脑上软件使用时长的 Python Web 应用。

## 功能特点

- 🤖 **自动监控** - 自动检测你正在使用的软件并开始计时
- ⏱️ **实时计时** - 每秒更新使用时长
- 💾 **数据持久化** - 计时数据自动保存到本地
- 🎨 **美观界面** - 渐变色设计，使用体验流畅
- 🏷️ **快速添加** - 预置常用软件，一键添加

## 已支持的软件

- Visual Studio Code
- Google Chrome
- Safari
- Firefox
- Slack
- Discord
- Spotify
- iTerm / Terminal
- Finder
- Xcode
- Figma
- Notion
- Microsoft Office 系列
- 等等...

## 安装和运行

### 前置要求

你需要安装 Python 3（系统已预装）。

### 安装步骤

1. 打开终端，进入项目目录
2. 安装依赖：
```bash
python3 -m pip install flask psutil
```

3. 运行应用：
```bash
python3 app.py
```

4. 在浏览器中打开：http://localhost:9876

## 使用说明

1. **添加软件** - 在输入框输入软件名称，或点击下方的快速添加标签
2. **自动计时** - 当你开始使用已添加的软件时，应用会自动检测并开始计时
3. **查看时长** - 正在计时的软件会有绿色高亮背景
4. **管理计时器** - 可以重置或删除不需要的计时器

## 注意事项

- 应用需要保持运行才能监控软件使用
- 软件名称需要与系统进程名称匹配（已预置常见软件映射）
- 数据保存在 `~/.software_timer_data.json`

## 文件结构

```
.
├── app.py           # Python 主程序，包含 Flask 服务和进程监控
├── requirements.txt # Python 依赖列表
├── index.html       # 旧版网页（已废弃，保留参考）
├── main.js          # Electron 版本（未使用）
├── preload.js       # Electron 版本（未使用）
├── package.json     # Electron 版本（未使用）
└── README.md        # 说明文档
```
