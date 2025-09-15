"""
Build script for PyClip Clipboard Manager
Creates a standalone executable using PyInstaller
"""

import os
import subprocess
import sys

def build_executable():
    """Build the executable using PyInstaller"""
    
    # PyInstaller command with options
    cmd = [
        'pyinstaller',
        '--onefile',                    # Create a single executable file
        '--windowed',                   # Hide console window (GUI app)
        '--name=PyClip',               # Name of the executable
        '--icon=NONE',                 # No icon for now
        '--add-data=templates.json;.',  # Include templates file
        '--add-data=config.json;.',     # Include config file
        '--hidden-import=PIL._tkinter_finder',  # Include PIL dependencies
        '--hidden-import=win32clipboard',       # Include win32 dependencies
        '--hidden-import=win32con',
        '--hidden-import=pynput',
        '--hidden-import=keyboard',
        'main.py'                      # Main Python file
    ]
    
    print("Building PyClip executable...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        # Run PyInstaller
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        print(f"Executable created at: dist/PyClip.exe")
        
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
    success = build_executable()
    if success:
        print("\n✅ PyClip executable built successfully!")
        print("📁 Location: dist/PyClip.exe")
        print("🚀 You can now copy this file to any Windows machine and run it!")
    else:
        print("\n❌ Build failed. Check the error messages above.")
        sys.exit(1)
