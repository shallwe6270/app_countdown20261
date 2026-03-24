const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const fs = require('fs');
const psList = require('ps-list');

let mainWindow;
let monitorInterval;
let dataFilePath = path.join(app.getPath('userData'), 'timers-data.json');

const softwareMapping = {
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
  'Microsoft PowerPoint': ['Microsoft PowerPoint', 'PowerPoint']
};

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 900,
    height: 700,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      nodeIntegration: false,
      contextIsolation: true
    }
  });

  mainWindow.loadFile('index.html');
}

function loadData() {
  try {
    if (fs.existsSync(dataFilePath)) {
      const data = fs.readFileSync(dataFilePath, 'utf8');
      return JSON.parse(data);
    }
  } catch (error) {
    console.error('Error loading data:', error);
  }
  return { timers: [], lastActiveSoftware: null };
}

function saveData(data) {
  try {
    fs.writeFileSync(dataFilePath, JSON.stringify(data, null, 2));
  } catch (error) {
    console.error('Error saving data:', error);
  }
}

function getSoftwareNameFromProcess(processName) {
  const lowerName = processName.toLowerCase();
  for (const [softwareName, aliases] of Object.entries(softwareMapping)) {
    for (const alias of aliases) {
      if (lowerName.includes(alias.toLowerCase())) {
        return softwareName;
      }
    }
  }
  return processName;
}

async function getActiveSoftware() {
  try {
    const processes = await psList();
    const softwareCounts = {};
    
    for (const proc of processes) {
      const softwareName = getSoftwareNameFromProcess(proc.name);
      if (softwareName) {
        softwareCounts[softwareName] = (softwareCounts[softwareName] || 0) + 1;
      }
    }
    
    const sortedSoftware = Object.entries(softwareCounts)
      .sort((a, b) => b[1] - a[1]);
    
    return sortedSoftware.length > 0 ? sortedSoftware[0][0] : null;
  } catch (error) {
    console.error('Error getting processes:', error);
    return null;
  }
}

async function monitorActiveSoftware() {
  const data = loadData();
  const activeSoftware = await getActiveSoftware();
  
  if (activeSoftware && data.timers) {
    const timer = data.timers.find(t => t.name === activeSoftware);
    
    if (timer) {
      if (data.lastActiveSoftware !== activeSoftware) {
        data.timers.forEach(t => t.running = false);
      }
      
      timer.running = true;
      timer.seconds = (timer.seconds || 0) + 1;
      data.lastActiveSoftware = activeSoftware;
      saveData(data);
      
      if (mainWindow) {
        mainWindow.webContents.send('timer-update', data.timers);
      }
    }
  }
}

app.whenReady().then(() => {
  createWindow();
  
  monitorInterval = setInterval(monitorActiveSoftware, 1000);
  
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  if (monitorInterval) {
    clearInterval(monitorInterval);
  }
});

ipcMain.handle('load-timers', () => {
  const data = loadData();
  return data.timers || [];
});

ipcMain.handle('save-timers', (event, timers) => {
  const data = loadData();
  data.timers = timers;
  saveData(data);
  return true;
});

ipcMain.handle('add-timer', (event, name) => {
  const data = loadData();
  const newTimer = {
    id: Date.now().toString(),
    name: name,
    seconds: 0,
    running: false
  };
  data.timers = data.timers || [];
  data.timers.push(newTimer);
  saveData(data);
  return data.timers;
});

ipcMain.handle('delete-timer', (event, id) => {
  const data = loadData();
  data.timers = (data.timers || []).filter(t => t.id !== id);
  saveData(data);
  return data.timers;
});

ipcMain.handle('get-running-processes', async () => {
  try {
    const processes = await psList();
    const uniqueSoftware = new Set();
    
    for (const proc of processes) {
      const softwareName = getSoftwareNameFromProcess(proc.name);
      if (softwareName) {
        uniqueSoftware.add(softwareName);
      }
    }
    
    return Array.from(uniqueSoftware);
  } catch (error) {
    console.error('Error getting running processes:', error);
    return [];
  }
});
