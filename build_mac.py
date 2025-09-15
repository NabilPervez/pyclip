"""
Build script for PyClip Clipboard Manager - Mac Version
Creates a standalone .app bundle using PyInstaller
"""

import os
import subprocess
import sys
import platform

def build_mac_executable():
    """Build the Mac executable using PyInstaller"""
    
    if platform.system() != "Darwin":
        print("Warning: This build script is designed for macOS")
        print("Building anyway, but executable may not work properly on non-Mac systems")
    
    # PyInstaller command with Mac-specific options
    cmd = [
        'pyinstaller',
        '--onefile',                    # Create a single executable file
        '--windowed',                   # Hide console window (GUI app)
        '--name=PyClip',               # Name of the executable
        '--icon=NONE',                 # No icon for now
        '--add-data=templates.json:.',  # Include templates file (Mac syntax)
        '--add-data=config.json:.',     # Include config file (Mac syntax)
        '--hidden-import=PIL._tkinter_finder',  # Include PIL dependencies
        '--hidden-import=pynput',               # Include pynput dependencies
        '--hidden-import=pyperclip',            # Include pyperclip
        '--osx-bundle-identifier=com.pyclip.app',  # Mac bundle identifier
        'main.py'                      # Main Python file
    ]
    
    print("Building PyClip Mac executable...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        
        if platform.system() == "Darwin":
            print(f"Mac app created at: dist/PyClip.app")
        else:
            print(f"Executable created at: dist/PyClip")
        
        # Show build output
        if result.stdout:
            print("\nBuild output:")
            print(result.stdout)
            
    except subprocess.CalledProcessError as e:
        print(f"Build failed with error: {e}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False
    
    return True

if __name__ == "__main__":
    success = build_mac_executable()
    if success:
        print("\n✅ PyClip Mac executable built successfully!")
        if platform.system() == "Darwin":
            print("📁 Location: dist/PyClip.app")
            print("🚀 You can now copy this .app to any Mac and run it!")
            print("💡 To install: Drag PyClip.app to Applications folder")
        else:
            print("📁 Location: dist/PyClip")
            print("⚠️  Built on non-Mac system - test on actual Mac")
    else:
        print("\n❌ Build failed. Check the error messages above.")
        sys.exit(1)
