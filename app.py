import json
import subprocess
import threading
import time
from collections import defaultdict
from pathlib import Path

import psutil
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

DATA_FILE = Path.home() / '.software_timer_data.json'

SOFTWARE_MAPPING = {
    'Visual Studio Code': ['code', 'Code'],
    'Google Chrome': ['chrome', 'Google Chrome'],
    'Safari': ['Safari'],
    'Firefox': ['firefox', 'Firefox'],
    'Slack': ['slack', 'Slack'],
    'Discord': ['discord', 'Discord'],
    'Spotify': ['spotify', 'Spotify'],
    'iTerm': ['iTerm2', 'iTerm'],
    'Terminal': ['Terminal', 'terminal'],
    'Finder': ['Finder'],
    'Xcode': ['Xcode'],
    'Photoshop': ['Photoshop'],
    'Figma': ['Figma'],
    'Notion': ['Notion'],
    'Microsoft Word': ['Microsoft Word', 'Word'],
    'Microsoft Excel': ['Microsoft Excel', 'Excel'],
    'Microsoft PowerPoint': ['Microsoft PowerPoint', 'PowerPoint'],
    'Trae': ['Trae']
}

timers = []
monitor_thread = None
monitor_running = False
debug_info = {
    'last_detected': None,
    'frontmost_app': None
}


def load_data():
    global timers
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                timers = data.get('timers', [])
        except Exception:
            timers = []
    else:
        timers = []


def save_data():
    data = {'timers': timers}
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_software_name(process_name):
    lower_name = process_name.lower()
    for software_name, aliases in SOFTWARE_MAPPING.items():
        for alias in aliases:
            if alias.lower() in lower_name:
                return software_name
    return process_name


def get_frontmost_app_macos():
    try:
        script = 'tell application "System Events" to get name of first application process whose frontmost is true'
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True,
            text=True,
            timeout=1
        )
        if result.returncode == 0 and result.stdout.strip():
            app_name = result.stdout.strip()
            debug_info['frontmost_app'] = app_name
            debug_info['method'] = '前台应用检测'
            return app_name
    except Exception:
        pass
    debug_info['method'] = '进程检测'
    return None


def get_most_active_process():
    try:
        # 首先调用一次 cpu_percent 来初始化
        for proc in psutil.process_iter(['name']):
            try:
                proc.cpu_percent(interval=None)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        # 等待一小段时间让 CPU 使用率更新
        time.sleep(0.1)
        
        apps = {}
        for proc in psutil.process_iter(['name']):
            try:
                name = proc.info['name']
                if name and len(name) > 1:
                    cpu_percent = proc.cpu_percent(interval=None)
                    software_name = get_software_name(name)
                    # 累加同一软件的所有进程的 CPU 使用率
                    apps[software_name] = apps.get(software_name, 0) + cpu_percent
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        if apps:
            # 按 CPU 使用率排序，返回最高的
            sorted_apps = sorted(apps.items(), key=lambda x: x[1], reverse=True)
            # 只返回 CPU 使用率大于 0 的
            for app_name, cpu in sorted_apps:
                if cpu > 0:
                    return app_name
            # 如果没有 CPU 使用率大于 0 的，返回第一个
            return sorted_apps[0][0]
    except Exception as e:
        print(f"Error in get_most_active_process: {e}")
    return None


def get_all_running_apps():
    try:
        apps = set()
        for proc in psutil.process_iter(['name']):
            try:
                name = proc.info['name']
                if name:
                    software_name = get_software_name(name)
                    apps.add(software_name)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        return apps
    except Exception:
        return set()


def get_sorted_timers():
    return sorted(timers, key=lambda x: (-x.get('seconds', 0), x['name']))


def monitor_loop():
    global timers, monitor_running
    last_active = None
    
    while monitor_running:
        try:
            active_software = get_frontmost_app_macos()
            
            if not active_software:
                active_software = get_most_active_process()
            
            if active_software:
                debug_info['last_detected'] = active_software
                software_name = get_software_name(active_software)
                
                timer = next((t for t in timers if t['name'] == software_name), None)
                
                if timer is None:
                    timer = {
                        'id': str(int(time.time() * 1000)),
                        'name': software_name,
                        'seconds': 0,
                        'running': False
                    }
                    timers.append(timer)
                
                if last_active != software_name:
                    for t in timers:
                        t['running'] = False
                
                timer['running'] = True
                timer['seconds'] = timer.get('seconds', 0) + 1
                last_active = software_name
                save_data()
        except Exception as e:
            pass
        
        time.sleep(1)


def start_monitor():
    global monitor_thread, monitor_running
    if not monitor_running:
        monitor_running = True
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()


HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>软件使用时长计时器</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }

        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }

        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }

        .header h1 {
            font-size: 2rem;
            margin-bottom: 10px;
        }

        .auto-indicator {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(255, 255, 255, 0.2);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9rem;
            margin-top: 10px;
        }

        .pulse-dot {
            width: 10px;
            height: 10px;
            background: #84fab0;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .debug-section {
            background: #d1ecf1;
            padding: 15px 30px;
            border-bottom: 1px solid #bee5eb;
            font-size: 0.85rem;
        }

        .debug-info {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }

        .debug-item {
            background: white;
            padding: 8px 12px;
            border-radius: 8px;
        }

        .timers-list {
            padding: 30px;
        }

        .timer-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 12px;
            margin-bottom: 15px;
            transition: all 0.3s;
        }

        .timer-item:hover {
            background: #e9ecef;
            transform: translateX(5px);
        }

        .timer-item.running {
            background: linear-gradient(135deg, #84fab0 0%, #8fd3f4 100%);
            box-shadow: 0 4px 15px rgba(132, 250, 176, 0.3);
        }

        .timer-info {
            flex: 1;
        }

        .timer-name {
            font-size: 1.2rem;
            font-weight: 600;
            color: #333;
            margin-bottom: 5px;
        }

        .timer-duration {
            font-size: 1.8rem;
            font-weight: bold;
            color: #667eea;
        }

        .timer-item.running .timer-duration {
            color: #2d8a4e;
        }

        .timer-controls {
            display: flex;
            gap: 10px;
        }

        .timer-btn {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.9rem;
            font-weight: 500;
            transition: all 0.2s;
        }

        .timer-btn.reset {
            background: #ffc107;
            color: #333;
        }

        .timer-btn.delete {
            background: #dc3545;
            color: white;
        }

        .timer-btn:hover {
            transform: scale(1.05);
        }

        .total-section {
            padding: 30px;
            background: #f8f9fa;
            text-align: center;
        }

        .total-label {
            font-size: 1rem;
            color: #666;
            margin-bottom: 5px;
        }

        .total-time {
            font-size: 2.5rem;
            font-weight: bold;
            color: #764ba2;
        }

        .empty-state {
            text-align: center;
            padding: 60px 30px;
            color: #999;
        }

        .empty-state svg {
            width: 100px;
            height: 100px;
            margin-bottom: 20px;
            opacity: 0.5;
        }

        @media (max-width: 600px) {
            .timer-item {
                flex-direction: column;
                gap: 15px;
                text-align: center;
            }

            .timer-controls {
                flex-wrap: wrap;
                justify-content: center;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⏱️ 软件使用时长计时器</h1>
            <p>自动监控所有软件，按使用时长排序</p>
            <div class="auto-indicator">
                <div class="pulse-dot"></div>
                <span>自动监控中</span>
            </div>
        </div>

        <div class="debug-section">
            <div class="debug-info">
                <div class="debug-item">
                    <strong>检测方法:</strong> <span id="detectMethod">-</span>
                </div>
                <div class="debug-item">
                    <strong>当前前台应用:</strong> <span id="frontmostApp">-</span>
                </div>
                <div class="debug-item">
                    <strong>最后检测到:</strong> <span id="lastDetected">-</span>
                </div>
            </div>
            <p style="margin-top: 8px; color: #0c5460;">💡 所有软件会自动添加，无需手动操作！</p>
            <p style="margin-top: 4px; color: #856404;">🔑 如果检测不准确，请在系统设置中授予终端辅助功能权限</p>
        </div>

        <div class="timers-list" id="timersList">
            <div class="empty-state">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="10"></circle>
                    <polyline points="12,6 12,12 16,14"></polyline>
                </svg>
                <h3>还没有检测到软件</h3>
                <p>打开一些应用，它们会自动出现在这里！</p>
            </div>
        </div>

        <div class="total-section">
            <div class="total-label">所有软件总计时</div>
            <div class="total-time" id="totalTime">00:00:00</div>
        </div>
    </div>

    <script>
        let timers = [];

        function formatTime(seconds) {
            const hrs = Math.floor(seconds / 3600);
            const mins = Math.floor((seconds % 3600) / 60);
            const secs = seconds % 60;
            return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
        }

        function updateTotalTime() {
            const total = timers.reduce((sum, timer) => sum + (timer.seconds || 0), 0);
            document.getElementById('totalTime').textContent = formatTime(total);
        }

        function renderTimers() {
            const list = document.getElementById('timersList');
            
            if (timers.length === 0) {
                list.innerHTML = `
                    <div class="empty-state">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <circle cx="12" cy="12" r="10"></circle>
                            <polyline points="12,6 12,12 16,14"></polyline>
                        </svg>
                        <h3>还没有检测到软件</h3>
                        <p>打开一些应用，它们会自动出现在这里！</p>
                    </div>
                `;
                updateTotalTime();
                return;
            }

            list.innerHTML = timers.map(timer => `
                <div class="timer-item ${timer.running ? 'running' : ''}" data-id="${timer.id}">
                    <div class="timer-info">
                        <div class="timer-name">${timer.name}</div>
                        <div class="timer-duration">${formatTime(timer.seconds || 0)}</div>
                    </div>
                    <div class="timer-controls">
                        <button class="timer-btn reset" onclick="resetTimer('${timer.id}')">重置</button>
                        <button class="timer-btn delete" onclick="deleteTimer('${timer.id}')">删除</button>
                    </div>
                </div>
            `).join('');

            updateTotalTime();
        }

        async function resetTimer(id) {
            if (confirm('确定要重置这个计时器吗？')) {
                const response = await fetch('/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ id })
                });
                timers = await response.json();
                renderTimers();
            }
        }

        async function deleteTimer(id) {
            if (confirm('确定要删除这个计时器吗？')) {
                const response = await fetch('/delete', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ id })
                });
                timers = await response.json();
                renderTimers();
            }
        }

        async function refreshTimers() {
            const response = await fetch('/debug');
            const data = await response.json();
            timers = data.timers;
            document.getElementById('detectMethod').textContent = data.method || '-';
            document.getElementById('frontmostApp').textContent = data.frontmost_app || '-';
            document.getElementById('lastDetected').textContent = data.last_detected || '-';
            renderTimers();
        }

        async function init() {
            await refreshTimers();
            setInterval(refreshTimers, 1000);
        }

        init();
    </script>
</body>
</html>
'''


@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route('/debug')
def get_debug():
    return jsonify({
        'timers': get_sorted_timers(),
        'frontmost_app': debug_info.get('frontmost_app'),
        'last_detected': debug_info.get('last_detected'),
        'method': debug_info.get('method', '未检测')
    })


@app.route('/timers')
def get_timers():
    return jsonify(get_sorted_timers())


@app.route('/reset', methods=['POST'])
def reset_timer():
    global timers
    data = request.json
    timer = next((t for t in timers if t['id'] == data['id']), None)
    if timer:
        timer['seconds'] = 0
        save_data()
    return jsonify(get_sorted_timers())


@app.route('/delete', methods=['POST'])
def delete_timer():
    global timers
    data = request.json
    timers = [t for t in timers if t['id'] != data['id']]
    save_data()
    return jsonify(get_sorted_timers())


if __name__ == '__main__':
    load_data()
    start_monitor()
    print("🚀 软件使用时长计时器已启动！")
    print("📱 请在浏览器中打开: http://localhost:9876")
    print("✨ 所有软件会自动添加，按使用时长降序排序")
    app.run(host='0.0.0.0', port=9876, debug=False)
