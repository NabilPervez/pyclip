# PyClip Clipboard Manager - Deployment Guide

## 🚀 Running the Executable

Your PyClip clipboard manager has been compiled into a standalone executable: `dist/PyClip.exe`

### Quick Start
1. **Copy `PyClip.exe`** to any Windows machine
2. **Double-click** to run it
3. **Press Alt+C** to open clipboard history
4. **Use number keys (1-9, 0)** for quick paste

## 📁 File Structure
The executable is completely self-contained and includes:
- All Python dependencies
- Template system with default templates
- Configuration system
- System tray integration

## 🔧 Auto-Start at Windows Boot

### Method 1: Startup Folder (Recommended)
1. Press `Win + R`, type `shell:startup`, press Enter
2. Copy `PyClip.exe` to this folder
3. PyClip will start automatically when Windows boots

### Method 2: Task Scheduler (Advanced)
1. Open Task Scheduler (`taskschd.msc`)
2. Create Basic Task → "PyClip Startup"
3. Trigger: "When the computer starts"
4. Action: Start program → Browse to `PyClip.exe`
5. Check "Run with highest privileges"

### Method 3: Registry (Expert)
Add to: `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`
- Name: `PyClip`
- Value: `C:\path\to\PyClip.exe`

## 📋 Features
- **Alt+C**: Open clipboard history
- **Number keys**: Quick paste (1-9, 0 for 10th item)
- **Templates**: Predefined text snippets
- **Multi-format**: Text, HTML, images
- **System tray**: Minimal background presence

## 🔧 Configuration
- Settings stored in `config.json` (created automatically)
- Templates in `templates.json` (created automatically)
- Clipboard history in `clipboard_data.json`

## 🖥️ System Requirements
- Windows 7/8/10/11
- No Python installation required
- ~20MB disk space

## 🚨 Troubleshooting
- **Admin rights**: May be needed for global hotkeys
- **Antivirus**: May flag executable (false positive)
- **Multiple instances**: Only one can run at a time

## 📦 Distribution
The `PyClip.exe` file is completely portable:
- No installation required
- No registry changes (except for auto-start)
- Can run from USB drive
- Works on any Windows machine
