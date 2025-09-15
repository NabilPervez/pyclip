# PyClip Clipboard Manager - Mac Version

## 🍎 **Mac-Specific Features**

This is the Mac-compatible version of PyClip with the following adaptations:

### **Hotkeys**
- **Cmd+C** - Open clipboard history (instead of Alt+C on Windows)
- **Number keys (1-9, 0)** - Quick paste selected item

### **Cross-Platform Changes**
- Removed Windows-specific `pywin32` dependency
- Uses `pyperclip` for cross-platform clipboard access
- Platform detection for appropriate hotkey mapping
- Simplified clipboard monitoring (text-focused)

## 🚀 **Installation & Usage**

### **Requirements**
- macOS 10.12 or later
- No Python installation required (when using .app bundle)

### **Running from Source**
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### **Building Mac Executable**
```bash
# Install PyInstaller
pip install pyinstaller

# Build .app bundle
python build_mac.py
```

## 📋 **Features**
- **Cmd+C** - Open clipboard history
- **Number shortcuts** - Quick paste (1-9, 0 for 10th item)
- **Templates** - Predefined text snippets
- **Text clipboard** - Monitors and stores text clipboard changes
- **Cross-platform GUI** - Native tkinter interface

## 🔧 **Configuration**
- Settings stored in `config.json`
- Templates in `templates.json`
- Clipboard history in `clipboard_data.json`

## ⚠️ **Limitations (Mac Version)**
- **Text-only clipboard** - HTML and image support removed for cross-platform compatibility
- **Simplified system tray** - Uses standard window instead of native system tray
- **Basic hotkeys** - Uses pynput instead of keyboard library

## 🔄 **Auto-Start on Mac**
1. Build the .app bundle: `python build_mac.py`
2. Move `PyClip.app` to Applications folder
3. Add to Login Items:
   - System Preferences → Users & Groups
   - Login Items tab → Click "+"
   - Select PyClip.app

## 🐛 **Troubleshooting**
- **Hotkey not working**: Grant Accessibility permissions in System Preferences
- **App won't start**: Check Console.app for error messages
- **Build fails**: Ensure PyInstaller is installed and updated

## 🔗 **Repository Structure**
- `main` branch - Windows version (original)
- `mac-version` branch - This Mac-compatible version

Both versions are maintained separately to ensure platform-specific optimization.
