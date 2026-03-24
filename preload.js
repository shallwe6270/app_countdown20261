const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  loadTimers: () => ipcRenderer.invoke('load-timers'),
  saveTimers: (timers) => ipcRenderer.invoke('save-timers', timers),
  addTimer: (name) => ipcRenderer.invoke('add-timer', name),
  deleteTimer: (id) => ipcRenderer.invoke('delete-timer', id),
  getRunningProcesses: () => ipcRenderer.invoke('get-running-processes'),
  onTimerUpdate: (callback) => ipcRenderer.on('timer-update', (event, timers) => callback(timers))
});
