"""
System tray integration for PyClip
Provides system tray icon and context menu
"""

import tkinter as tk
from tkinter import messagebox
import threading
import os
import sys
from PIL import Image, ImageTk
import io
import base64


class SystemTray:
    def __init__(self, app_instance):
        self.app = app_instance
        self.tray_icon = None
        self.setup_tray_icon()
    
    def setup_tray_icon(self):
        """Setup system tray icon (simplified implementation)"""
        # In a full implementation, you'd use pystray or similar library
        # For now, we'll create a simple right-click menu on the main window
        
        # Hide the main window and show only in taskbar
        self.app.root.withdraw()
        
        # Create a minimal tray-like window
        self.create_tray_window()
    
    def create_tray_window(self):
        """Create a minimal tray-like interface"""
        self.tray_window = tk.Toplevel(self.app.root)
        self.tray_window.title("PyClip")
        self.tray_window.geometry("200x150")
        self.tray_window.resizable(False, False)
        
        # Position in bottom-right corner
        self.tray_window.update_idletasks()
        screen_width = self.tray_window.winfo_screenwidth()
        screen_height = self.tray_window.winfo_screenheight()
        x = screen_width - 220
        y = screen_height - 200
        self.tray_window.geometry(f"+{x}+{y}")
        
        # Make it stay on top but not always visible
        self.tray_window.attributes('-topmost', True)
        self.tray_window.withdraw()  # Hide initially
        
        # Create tray menu
        frame = tk.Frame(self.tray_window, bg='white', relief='raised', bd=1)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Menu items
        menu_items = [
            ("📋 Show Clipboard", self.app.show_popup_menu),
            ("⚙️ Settings", self.app.show_settings),
            ("📝 Templates", self.app.show_template_manager),
            ("🗑️ Clear History", self.app.clear_history),
            ("❌ Exit", self.app.quit_application)
        ]
        
        for text, command in menu_items:
            btn = tk.Button(frame, text=text, command=self.create_command(command),
                          bg='white', relief='flat', anchor='w', padx=10)
            btn.pack(fill=tk.X, pady=1)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#e1f5fe'))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg='white'))
        
        # Bind events to show/hide tray
        self.setup_tray_events()
    
    def create_command(self, func):
        """Create command that hides tray window after execution"""
        def command():
            self.hide_tray()
            func()
        return command
    
    def setup_tray_events(self):
        """Setup events for tray interaction"""
        # Show tray on right-click anywhere (simplified)
        self.app.root.bind('<Button-3>', self.show_tray)
        
        # Hide tray when clicking outside
        self.tray_window.bind('<FocusOut>', lambda e: self.hide_tray())
        
        # Create a small indicator window
        self.create_indicator()
    
    def create_indicator(self):
        """Create a small indicator window"""
        self.indicator = tk.Toplevel(self.app.root)
        self.indicator.title("PyClip")
        self.indicator.geometry("30x30")
        self.indicator.resizable(False, False)
        self.indicator.attributes('-topmost', True)
        self.indicator.overrideredirect(True)  # Remove window decorations
        
        # Position in bottom-right corner
        screen_width = self.indicator.winfo_screenwidth()
        screen_height = self.indicator.winfo_screenheight()
        x = screen_width - 40
        y = screen_height - 40
        self.indicator.geometry(f"+{x}+{y}")
        
        # Create indicator button
        indicator_btn = tk.Button(self.indicator, text="📋", font=('Arial', 12),
                                bg='lightblue', relief='raised', bd=1)
        indicator_btn.pack(fill=tk.BOTH, expand=True)
        
        # Bind events
        indicator_btn.bind('<Button-1>', lambda e: self.app.show_popup_menu())
        indicator_btn.bind('<Button-3>', self.show_tray)
        indicator_btn.bind('<Enter>', lambda e: indicator_btn.config(bg='lightgreen'))
        indicator_btn.bind('<Leave>', lambda e: indicator_btn.config(bg='lightblue'))
        
        # Tooltip
        self.create_tooltip(indicator_btn, "PyClip Clipboard Manager\nLeft-click: Show clipboard\nRight-click: Menu")
    
    def create_tooltip(self, widget, text):
        """Create tooltip for widget"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = tk.Label(tooltip, text=text, background='lightyellow',
                           relief='solid', borderwidth=1, font=('Arial', 8))
            label.pack()
            
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind('<Enter>', on_enter)
        widget.bind('<Leave>', on_leave)
    
    def show_tray(self, event=None):
        """Show tray menu"""
        if hasattr(self, 'tray_window'):
            self.tray_window.deiconify()
            self.tray_window.focus_set()
    
    def hide_tray(self):
        """Hide tray menu"""
        if hasattr(self, 'tray_window'):
            self.tray_window.withdraw()
    
    def update_indicator(self, count=0):
        """Update indicator with clipboard count"""
        if hasattr(self, 'indicator'):
            # You could update the indicator to show clipboard count
            pass
    
    def cleanup(self):
        """Cleanup tray resources"""
        if hasattr(self, 'tray_window'):
            self.tray_window.destroy()
        if hasattr(self, 'indicator'):
            self.indicator.destroy()
