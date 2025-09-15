"""
Configuration manager for PyClip
Handles application settings and preferences
"""

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, colorchooser, simpledialog


class ConfigManager:
    def __init__(self, config_file="config.json"):
        self.config_file = config_file
        self.default_config = {
            "max_history": 50,
            "hotkey": "alt+c",
            "auto_paste": True,
            "show_images": True,
            "window_width": 400,
            "window_height": 300,
            "ignored_windows": [],
            "theme": "light",
            "font_size": 10,
            "preview_length": 100,
            "auto_save": True,
            "startup_with_windows": False,
            "show_timestamps": True,
            "group_by_app": False,
            "image_preview_size": 64
        }
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    return {**self.default_config, **loaded_config}
            else:
                self.save_config(self.default_config)
                return self.default_config.copy()
        except Exception as e:
            print(f"Error loading config: {e}")
            return self.default_config.copy()
    
    def save_config(self, config=None):
        """Save configuration to file"""
        try:
            config_to_save = config or self.config
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_to_save, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key, value):
        """Set configuration value"""
        self.config[key] = value
        if self.config.get('auto_save', True):
            self.save_config()
    
    def reset_to_defaults(self):
        """Reset configuration to defaults"""
        self.config = self.default_config.copy()
        self.save_config()
    
    def show_settings_dialog(self, parent=None):
        """Show settings configuration dialog"""
        settings_window = tk.Toplevel(parent)
        settings_window.title("PyClip Settings")
        settings_window.geometry("500x600")
        settings_window.resizable(True, True)
        settings_window.transient(parent)
        settings_window.grab_set()
        
        # Create notebook for tabbed interface
        notebook = ttk.Notebook(settings_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General settings tab
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        self._create_general_settings(general_frame)
        
        # Appearance tab
        appearance_frame = ttk.Frame(notebook)
        notebook.add(appearance_frame, text="Appearance")
        self._create_appearance_settings(appearance_frame)
        
        # Hotkeys tab
        hotkeys_frame = ttk.Frame(notebook)
        notebook.add(hotkeys_frame, text="Hotkeys")
        self._create_hotkey_settings(hotkeys_frame)
        
        # Advanced tab
        advanced_frame = ttk.Frame(notebook)
        notebook.add(advanced_frame, text="Advanced")
        self._create_advanced_settings(advanced_frame)
        
        # Buttons frame
        button_frame = ttk.Frame(settings_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(button_frame, text="Save", 
                  command=lambda: self._save_settings(settings_window)).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", 
                  command=settings_window.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", 
                  command=self._reset_settings).pack(side=tk.LEFT, padx=5)
        
        # Center the window
        settings_window.update_idletasks()
        x = (settings_window.winfo_screenwidth() // 2) - (settings_window.winfo_width() // 2)
        y = (settings_window.winfo_screenheight() // 2) - (settings_window.winfo_height() // 2)
        settings_window.geometry(f"+{x}+{y}")
    
    def _create_general_settings(self, parent):
        """Create general settings controls"""
        # Max history
        ttk.Label(parent, text="Maximum clipboard history:").pack(anchor=tk.W, pady=2)
        self.max_history_var = tk.IntVar(value=self.config['max_history'])
        history_frame = ttk.Frame(parent)
        history_frame.pack(fill=tk.X, pady=2)
        ttk.Scale(history_frame, from_=10, to=200, variable=self.max_history_var, 
                 orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(history_frame, textvariable=self.max_history_var, width=5).pack(side=tk.RIGHT)
        
        # Auto paste
        self.auto_paste_var = tk.BooleanVar(value=self.config['auto_paste'])
        ttk.Checkbutton(parent, text="Auto-paste selected items", 
                       variable=self.auto_paste_var).pack(anchor=tk.W, pady=5)
        
        # Show images
        self.show_images_var = tk.BooleanVar(value=self.config['show_images'])
        ttk.Checkbutton(parent, text="Show image previews", 
                       variable=self.show_images_var).pack(anchor=tk.W, pady=2)
        
        # Show timestamps
        self.show_timestamps_var = tk.BooleanVar(value=self.config['show_timestamps'])
        ttk.Checkbutton(parent, text="Show timestamps in history", 
                       variable=self.show_timestamps_var).pack(anchor=tk.W, pady=2)
        
        # Auto save
        self.auto_save_var = tk.BooleanVar(value=self.config['auto_save'])
        ttk.Checkbutton(parent, text="Auto-save settings", 
                       variable=self.auto_save_var).pack(anchor=tk.W, pady=2)
        
        # Startup with Windows
        self.startup_var = tk.BooleanVar(value=self.config['startup_with_windows'])
        ttk.Checkbutton(parent, text="Start with Windows", 
                       variable=self.startup_var).pack(anchor=tk.W, pady=2)
    
    def _create_appearance_settings(self, parent):
        """Create appearance settings controls"""
        # Window size
        ttk.Label(parent, text="Popup window size:").pack(anchor=tk.W, pady=2)
        
        size_frame = ttk.Frame(parent)
        size_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(size_frame, text="Width:").pack(side=tk.LEFT)
        self.window_width_var = tk.IntVar(value=self.config['window_width'])
        ttk.Spinbox(size_frame, from_=200, to=800, textvariable=self.window_width_var, 
                   width=10).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(size_frame, text="Height:").pack(side=tk.LEFT, padx=(20, 0))
        self.window_height_var = tk.IntVar(value=self.config['window_height'])
        ttk.Spinbox(size_frame, from_=200, to=600, textvariable=self.window_height_var, 
                   width=10).pack(side=tk.LEFT, padx=5)
        
        # Font size
        ttk.Label(parent, text="Font size:").pack(anchor=tk.W, pady=(10, 2))
        self.font_size_var = tk.IntVar(value=self.config['font_size'])
        font_frame = ttk.Frame(parent)
        font_frame.pack(fill=tk.X, pady=2)
        ttk.Scale(font_frame, from_=8, to=16, variable=self.font_size_var, 
                 orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(font_frame, textvariable=self.font_size_var, width=5).pack(side=tk.RIGHT)
        
        # Preview length
        ttk.Label(parent, text="Preview text length:").pack(anchor=tk.W, pady=(10, 2))
        self.preview_length_var = tk.IntVar(value=self.config['preview_length'])
        preview_frame = ttk.Frame(parent)
        preview_frame.pack(fill=tk.X, pady=2)
        ttk.Scale(preview_frame, from_=50, to=300, variable=self.preview_length_var, 
                 orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(preview_frame, textvariable=self.preview_length_var, width=5).pack(side=tk.RIGHT)
    
    def _create_hotkey_settings(self, parent):
        """Create hotkey settings controls"""
        ttk.Label(parent, text="Global hotkey to open clipboard menu:").pack(anchor=tk.W, pady=2)
        
        hotkey_frame = ttk.Frame(parent)
        hotkey_frame.pack(fill=tk.X, pady=5)
        
        self.hotkey_var = tk.StringVar(value=self.config['hotkey'])
        hotkey_entry = ttk.Entry(hotkey_frame, textvariable=self.hotkey_var, width=20)
        hotkey_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(hotkey_frame, text="Capture", 
                  command=lambda: self._capture_hotkey(hotkey_entry)).pack(side=tk.LEFT)
        
        ttk.Label(parent, text="Examples: alt+c, ctrl+shift+v, f12").pack(anchor=tk.W, pady=2)
    
    def _create_advanced_settings(self, parent):
        """Create advanced settings controls"""
        # Ignored windows
        ttk.Label(parent, text="Ignore clipboard from these applications:").pack(anchor=tk.W, pady=2)
        
        ignored_frame = ttk.Frame(parent)
        ignored_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Listbox for ignored windows
        ignored_listbox = tk.Listbox(ignored_frame, height=6)
        ignored_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        ignored_scroll = ttk.Scrollbar(ignored_frame, orient=tk.VERTICAL, command=ignored_listbox.yview)
        ignored_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        ignored_listbox.config(yscrollcommand=ignored_scroll.set)
        
        # Populate ignored windows
        for window in self.config['ignored_windows']:
            ignored_listbox.insert(tk.END, window)
        
        # Buttons for managing ignored windows
        ignored_buttons = ttk.Frame(parent)
        ignored_buttons.pack(fill=tk.X, pady=5)
        
        ttk.Button(ignored_buttons, text="Add", 
                  command=lambda: self._add_ignored_window(ignored_listbox)).pack(side=tk.LEFT, padx=2)
        ttk.Button(ignored_buttons, text="Remove", 
                  command=lambda: self._remove_ignored_window(ignored_listbox)).pack(side=tk.LEFT, padx=2)
        
        # Group by application
        self.group_by_app_var = tk.BooleanVar(value=self.config['group_by_app'])
        ttk.Checkbutton(parent, text="Group clipboard items by application", 
                       variable=self.group_by_app_var).pack(anchor=tk.W, pady=5)
    
    def _capture_hotkey(self, entry):
        """Capture hotkey input"""
        # This is a simplified version - in a real implementation,
        # you'd want to capture actual key combinations
        messagebox.showinfo("Hotkey Capture", 
                           "Enter the hotkey combination in the text field.\n"
                           "Format: modifier+key (e.g., alt+c, ctrl+shift+v)")
    
    def _add_ignored_window(self, listbox):
        """Add window to ignore list"""
        window_name = tk.simpledialog.askstring("Add Ignored Window", 
                                               "Enter application window title or executable name:")
        if window_name:
            listbox.insert(tk.END, window_name)
    
    def _remove_ignored_window(self, listbox):
        """Remove window from ignore list"""
        selection = listbox.curselection()
        if selection:
            listbox.delete(selection[0])
    
    def _save_settings(self, window):
        """Save all settings"""
        # Update config with current values
        self.config['max_history'] = self.max_history_var.get()
        self.config['auto_paste'] = self.auto_paste_var.get()
        self.config['show_images'] = self.show_images_var.get()
        self.config['show_timestamps'] = self.show_timestamps_var.get()
        self.config['auto_save'] = self.auto_save_var.get()
        self.config['startup_with_windows'] = self.startup_var.get()
        self.config['window_width'] = self.window_width_var.get()
        self.config['window_height'] = self.window_height_var.get()
        self.config['font_size'] = self.font_size_var.get()
        self.config['preview_length'] = self.preview_length_var.get()
        self.config['hotkey'] = self.hotkey_var.get()
        self.config['group_by_app'] = self.group_by_app_var.get()
        
        self.save_config()
        messagebox.showinfo("Settings", "Settings saved successfully!")
        window.destroy()
    
    def _reset_settings(self):
        """Reset settings to defaults"""
        if messagebox.askyesno("Reset Settings", 
                              "Are you sure you want to reset all settings to defaults?"):
            self.reset_to_defaults()
            messagebox.showinfo("Settings", "Settings reset to defaults!")
