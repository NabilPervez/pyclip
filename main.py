#!/usr/bin/env python3
"""
PyClip - Python Clipboard Manager
A lightweight clipboard caching utility similar to CLCL for Windows.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import threading
import time
import json
import os
from datetime import datetime
from PIL import Image, ImageTk
import io
import base64
import win32clipboard
import win32con
import keyboard
import pyperclip
from pynput import mouse
import sys
from templates import TemplateManager
from config_manager import ConfigManager


class TemplateDialog:
    def __init__(self, parent, title, template=None):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("500x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Create form
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Name field
        ttk.Label(main_frame, text="Template Name:").pack(anchor=tk.W, pady=(0, 5))
        self.name_var = tk.StringVar(value=template['name'] if template else "")
        name_entry = ttk.Entry(main_frame, textvariable=self.name_var, width=50)
        name_entry.pack(fill=tk.X, pady=(0, 10))
        
        # Category field
        ttk.Label(main_frame, text="Category:").pack(anchor=tk.W, pady=(0, 5))
        self.category_var = tk.StringVar(value=template.get('category', 'General') if template else 'General')
        category_combo = ttk.Combobox(main_frame, textvariable=self.category_var, 
                                     values=['General', 'Code', 'Email', 'Text', 'Documentation'])
        category_combo.pack(fill=tk.X, pady=(0, 10))
        
        # Content field
        ttk.Label(main_frame, text="Content:").pack(anchor=tk.W, pady=(0, 5))
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.content_text = tk.Text(content_frame, wrap=tk.WORD, height=15)
        content_scroll = ttk.Scrollbar(content_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        self.content_text.config(yscrollcommand=content_scroll.set)
        
        self.content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        content_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        if template:
            self.content_text.insert('1.0', template['content'])
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        # Create buttons with better spacing
        cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy)
        cancel_btn.pack(side=tk.RIGHT, padx=5)
        
        save_btn = ttk.Button(button_frame, text="Save", command=self.save_template)
        save_btn.pack(side=tk.RIGHT, padx=5)
        
        # Also bind Enter key to save
        self.dialog.bind('<Return>', lambda e: self.save_template())
        
        # Focus on name field
        name_entry.focus_set()
        
        # Wait for dialog to close
        self.dialog.wait_window()
    
    def save_template(self):
        name = self.name_var.get().strip()
        category = self.category_var.get().strip()
        content = self.content_text.get('1.0', tk.END).strip()
        
        if not name:
            messagebox.showerror("Error", "Please enter a template name")
            return
        
        if not content:
            messagebox.showerror("Error", "Please enter template content")
            return
        
        self.result = (name, content, category)
        self.dialog.destroy()


class ClipboardManager:
    def __init__(self):
        self.clipboard_history = []
        self.running = True
        self.popup_window = None
        self.last_clipboard_content = ""
        
        # Initialize managers
        self.config_manager = ConfigManager()
        self.template_manager = TemplateManager()
        
        # Load configuration and data
        self.config = self.config_manager.config
        self.max_history = self.config['max_history']
        self.data_file = "clipboard_data.json"
        self.load_data()
        
        # Initialize GUI components
        self.setup_system_tray()
        
        # Start clipboard monitoring
        self.monitor_thread = threading.Thread(target=self.monitor_clipboard, daemon=True)
        self.monitor_thread.start()
        
        # Setup global hotkey
        self.setup_hotkeys()
    
    def load_config(self):
        """Load configuration from file"""
        default_config = {
            "max_history": 50,
            "hotkey": "alt+c",
            "auto_paste": True,
            "show_images": True,
            "window_width": 400,
            "window_height": 300,
            "ignored_windows": []
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = {**default_config, **json.load(f)}
            else:
                self.config = default_config
                self.save_config()
        except Exception as e:
            print(f"Error loading config: {e}")
            self.config = default_config
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def load_data(self):
        """Load clipboard history"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.clipboard_history = data.get('history', [])
        except Exception as e:
            print(f"Error loading data: {e}")
            self.clipboard_history = []
    
    def save_data(self):
        """Save clipboard history and templates"""
        try:
            data = {
                'history': self.clipboard_history[-self.config['max_history']:],
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def get_clipboard_data(self):
        """Get clipboard data in multiple formats"""
        try:
            win32clipboard.OpenClipboard()
            
            clipboard_data = {
                'timestamp': datetime.now().isoformat(),
                'formats': {}
            }
            
            # Get text data
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                text_data = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                clipboard_data['formats']['text'] = text_data
                clipboard_data['preview'] = text_data[:100] + ('...' if len(text_data) > 100 else '')
            
            # Get HTML data
            html_format = win32clipboard.RegisterClipboardFormat("HTML Format")
            if win32clipboard.IsClipboardFormatAvailable(html_format):
                html_data = win32clipboard.GetClipboardData(html_format)
                clipboard_data['formats']['html'] = html_data.decode('utf-8', errors='ignore')
            
            # Get image data
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_DIB):
                try:
                    dib_data = win32clipboard.GetClipboardData(win32con.CF_DIB)
                    # Convert DIB to image
                    img = Image.open(io.BytesIO(dib_data))
                    img_buffer = io.BytesIO()
                    img.save(img_buffer, format='PNG')
                    img_data = base64.b64encode(img_buffer.getvalue()).decode()
                    clipboard_data['formats']['image'] = img_data
                    clipboard_data['preview'] = f"[Image: {img.size[0]}x{img.size[1]}]"
                except Exception as e:
                    print(f"Error processing image: {e}")
            
            win32clipboard.CloseClipboard()
            return clipboard_data
            
        except Exception as e:
            print(f"Error getting clipboard data: {e}")
            try:
                win32clipboard.CloseClipboard()
            except:
                pass
            return None
    
    def monitor_clipboard(self):
        """Monitor clipboard changes"""
        while self.running:
            try:
                current_content = pyperclip.paste()
                
                if current_content != self.last_clipboard_content and current_content.strip():
                    clipboard_data = self.get_clipboard_data()
                    if clipboard_data:
                        # Remove duplicates
                        self.clipboard_history = [item for item in self.clipboard_history 
                                                if item.get('formats', {}).get('text') != current_content]
                        
                        # Add new item to history
                        self.clipboard_history.append(clipboard_data)
                        
                        # Limit history size
                        if len(self.clipboard_history) > self.config['max_history']:
                            self.clipboard_history = self.clipboard_history[-self.config['max_history']:]
                        
                        self.save_data()
                    
                    self.last_clipboard_content = current_content
                
                time.sleep(0.5)  # Check every 500ms
                
            except Exception as e:
                print(f"Error in clipboard monitoring: {e}")
                time.sleep(1)
    
    def setup_hotkeys(self):
        """Setup global hotkeys"""
        try:
            keyboard.add_hotkey('alt+c', self.show_popup_menu)
            print("Global hotkey Alt+C registered successfully")
        except Exception as e:
            print(f"Error setting up hotkeys: {e}")
    
    def setup_system_tray(self):
        """Setup system tray (simplified for now)"""
        # This would typically use a system tray library
        # For now, we'll create a simple root window that can be minimized
        self.root = tk.Tk()
        self.root.title("PyClip - Clipboard Manager")
        self.root.geometry("300x200")
        self.root.withdraw()  # Hide initially
        
        # Create a simple interface
        frame = ttk.Frame(self.root)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(frame, text="PyClip Clipboard Manager", font=('Arial', 12, 'bold')).pack(pady=5)
        ttk.Label(frame, text="Press Alt+C to open clipboard menu").pack(pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Show Menu", command=self.show_popup_menu).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Templates", command=self.show_template_manager).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Settings", command=self.show_settings).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear History", command=self.clear_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Exit", command=self.quit_application).pack(side=tk.LEFT, padx=5)
        
        # Show the main window for now (in a real implementation, this would be in system tray)
        self.root.deiconify()
    
    def show_popup_menu(self):
        """Show the clipboard history popup menu"""
        if self.popup_window and self.popup_window.winfo_exists():
            self.popup_window.destroy()
        
        self.popup_window = tk.Toplevel()
        self.popup_window.title("Clipboard History")
        self.popup_window.geometry(f"{self.config['window_width']}x{self.config['window_height']}")
        self.popup_window.resizable(False, False)
        self.popup_window.attributes('-topmost', True)
        
        # Position near cursor
        x, y = self.popup_window.winfo_pointerx(), self.popup_window.winfo_pointery()
        self.popup_window.geometry(f"+{x-200}+{y-150}")
        
        # Create listbox for clipboard items
        frame = ttk.Frame(self.popup_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollable listbox
        listbox_frame = ttk.Frame(frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(listbox_frame, yscrollcommand=scrollbar.set, height=15)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Populate listbox with clipboard history (most recent first)
        for i, item in enumerate(reversed(self.clipboard_history)):
            preview = item.get('preview', 'Unknown format')
            number = i + 1
            display_text = f"{number} - {preview}"
            self.listbox.insert(tk.END, display_text)
        
        # Add templates section
        if self.template_manager.templates:
            self.listbox.insert(tk.END, "--- Templates ---")
            for template in self.template_manager.templates:
                self.listbox.insert(tk.END, f"📋 {template['name']}: {template['content'][:50]}...")
        
        # Bind events
        self.listbox.bind('<Double-Button-1>', self.on_item_select)
        self.listbox.bind('<Return>', self.on_item_select)
        self.popup_window.bind('<Escape>', lambda e: self.popup_window.destroy())
        self.popup_window.bind('<FocusOut>', lambda e: self.popup_window.destroy())
        
        # Bind number keys for quick access (1-9, 0 for 10th item)
        for i in range(1, 10):
            self.popup_window.bind(f'<Key-{i}>', lambda e, num=i: self.paste_by_number(num))
        self.popup_window.bind('<Key-0>', lambda e: self.paste_by_number(10))
        
        # Remove the FocusOut binding that's causing issues
        self.popup_window.unbind('<FocusOut>')
        
        # Focus on the window and make it active
        self.popup_window.focus_force()
        self.popup_window.lift()
        self.popup_window.attributes('-topmost', True)
        
        # Set focus to listbox immediately
        if self.listbox.size() > 0:
            self.listbox.selection_set(0)
            self.listbox.focus_set()
            self.listbox.activate(0)
        
        # Remove topmost after a short delay
        self.popup_window.after(100, lambda: self.popup_window.attributes('-topmost', False))
    
    def _set_focus_and_selection(self):
        """Set focus to listbox and select first item after window is ready"""
        try:
            if self.listbox.size() > 0:
                self.listbox.selection_set(0)
                self.listbox.focus_set()
                self.listbox.activate(0)
        except:
            pass
    
    def on_item_select(self, event=None):
        """Handle item selection from popup menu"""
        try:
            selection = self.listbox.curselection()
            if not selection:
                return
            
            index = selection[0]
            
            # Check if it's a template
            if index >= len(self.clipboard_history):
                # It's a template
                template_index = index - len(self.clipboard_history) - 1  # -1 for separator
                if 0 <= template_index < len(self.template_manager.templates):
                    template = self.template_manager.templates[template_index]
                    content = template['content']
                    self.template_manager.increment_usage(template['id'])
                    self.paste_content(content)
            else:
                # It's a clipboard history item (reverse index since we display most recent first)
                history_index = len(self.clipboard_history) - 1 - index
                if 0 <= history_index < len(self.clipboard_history):
                    item = self.clipboard_history[history_index]
                    
                    # Prefer text, then HTML, then handle images
                    if 'text' in item['formats']:
                        content = item['formats']['text']
                        self.paste_content(content)
                    elif 'html' in item['formats']:
                        content = item['formats']['html']
                        self.paste_content(content)
                    elif 'image' in item['formats']:
                        # For images, we need to restore to clipboard and paste
                        # Close popup first
                        if self.popup_window:
                            self.popup_window.destroy()
                            self.popup_window = None
                        
                        time.sleep(0.2)  # Allow focus to return
                        self.restore_image_to_clipboard(item['formats']['image'])
                        keyboard.send('ctrl+v')
                        return  # Exit early since we already closed the popup
            
            # Close popup for non-image items (handled in paste_content for text)
            if self.popup_window:
                self.popup_window.destroy()
                self.popup_window = None
            
        except Exception as e:
            print(f"Error selecting item: {e}")
    
    def paste_by_number(self, number):
        """Paste item by number key (1-9, 0 for 10)"""
        try:
            # Convert to 0-based index
            index = number - 1 if number != 10 else 9
            
            # Check if it's within clipboard history range
            if index < len(self.clipboard_history):
                # It's a clipboard history item (reverse index since we display most recent first)
                history_index = len(self.clipboard_history) - 1 - index
                if 0 <= history_index < len(self.clipboard_history):
                    item = self.clipboard_history[history_index]
                    
                    # Prefer text, then HTML, then handle images
                    if 'text' in item['formats']:
                        content = item['formats']['text']
                        self.paste_content(content)
                    elif 'html' in item['formats']:
                        content = item['formats']['html']
                        self.paste_content(content)
                    elif 'image' in item['formats']:
                        # For images, we need to restore to clipboard and paste
                        if self.popup_window:
                            self.popup_window.destroy()
                            self.popup_window = None
                        
                        time.sleep(0.2)  # Allow focus to return
                        self.restore_image_to_clipboard(item['formats']['image'])
                        keyboard.send('ctrl+v')
                        return
            
        except Exception as e:
            print(f"Error pasting by number: {e}")
    
    def paste_content(self, content):
        """Paste content to active window"""
        try:
            # Close the popup first to return focus to the original window
            if self.popup_window:
                self.popup_window.destroy()
                self.popup_window = None
            
            # Small delay to allow window focus to return
            time.sleep(0.2)
            
            # Copy content to clipboard and paste
            pyperclip.copy(content)
            time.sleep(0.1)  # Small delay to ensure clipboard is updated
            keyboard.send('ctrl+v')
        except Exception as e:
            print(f"Error pasting content: {e}")
    
    def restore_image_to_clipboard(self, image_data):
        """Restore image data to clipboard"""
        try:
            img_bytes = base64.b64decode(image_data)
            img = Image.open(io.BytesIO(img_bytes))
            
            # Convert to bitmap format for clipboard
            output = io.BytesIO()
            img.save(output, format='BMP')
            data = output.getvalue()[14:]  # Remove BMP header
            
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_DIB, data)
            win32clipboard.CloseClipboard()
            
        except Exception as e:
            print(f"Error restoring image to clipboard: {e}")
    
    def show_template_manager(self):
        """Show template management window"""
        template_window = tk.Toplevel(self.root)
        template_window.title("Template Manager")
        template_window.geometry("600x400")
        template_window.transient(self.root)
        
        # Create main frame
        main_frame = ttk.Frame(template_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Template list
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(list_frame, text="Templates:", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        
        # Listbox with scrollbar
        listbox_frame = ttk.Frame(list_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        template_listbox = tk.Listbox(listbox_frame, height=10)
        template_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_frame, orient=tk.VERTICAL, command=template_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        template_listbox.config(yscrollcommand=scrollbar.set)
        
        # Populate templates
        def refresh_templates():
            template_listbox.delete(0, tk.END)
            for template in self.template_manager.templates:
                display_text = f"{template['name']} ({template.get('category', 'General')})"
                template_listbox.insert(tk.END, display_text)
        
        refresh_templates()
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        def add_template():
            dialog = TemplateDialog(template_window, "Add Template")
            if dialog.result:
                name, content, category = dialog.result
                success, message = self.template_manager.add_template(name, content, category)
                print(f"Template add result: {success}, {message}")  # Debug
                if success:
                    refresh_templates()
                    print(f"Templates after add: {len(self.template_manager.templates)}")  # Debug
                messagebox.showinfo("Template", message)
        
        def edit_template():
            selection = template_listbox.curselection()
            if not selection:
                messagebox.showwarning("Selection", "Please select a template to edit")
                return
            
            template = self.template_manager.templates[selection[0]]
            dialog = TemplateDialog(template_window, "Edit Template", template)
            if dialog.result:
                name, content, category = dialog.result
                success, message = self.template_manager.update_template(
                    template['id'], name, content, category)
                if success:
                    refresh_templates()
                messagebox.showinfo("Template", message)
        
        def delete_template():
            selection = template_listbox.curselection()
            if not selection:
                messagebox.showwarning("Selection", "Please select a template to delete")
                return
            
            template = self.template_manager.templates[selection[0]]
            if messagebox.askyesno("Delete Template", f"Delete template '{template['name']}'?"):
                success, message = self.template_manager.delete_template(template['id'])
                if success:
                    refresh_templates()
                messagebox.showinfo("Template", message)
        
        def add_from_clipboard():
            try:
                clipboard_content = pyperclip.paste()
                if not clipboard_content.strip():
                    messagebox.showwarning("Empty Clipboard", "Clipboard is empty!")
                    return
                
                # Create a simplified dialog for clipboard content
                name = simpledialog.askstring("Template Name", "Enter a name for this template:")
                if name:
                    success, message = self.template_manager.add_template(name, clipboard_content, "General")
                    if success:
                        refresh_templates()
                    messagebox.showinfo("Template", message)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add template from clipboard: {e}")
        
        ttk.Button(button_frame, text="Add", command=add_template).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Add from Clipboard", command=add_from_clipboard).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Edit", command=edit_template).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Delete", command=delete_template).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=template_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def show_settings(self):
        """Show settings dialog"""
        self.config_manager.show_settings_dialog(self.root)
    
    def clear_history(self):
        """Clear clipboard history"""
        if messagebox.askyesno("Clear History", "Are you sure you want to clear all clipboard history?"):
            self.clipboard_history = []
            self.save_data()
            messagebox.showinfo("Cleared", "Clipboard history cleared successfully!")
    
    def quit_application(self):
        """Quit the application"""
        self.running = False
        self.save_data()
        self.root.quit()
    
    def run(self):
        """Run the application"""
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.quit_application)
            self.root.mainloop()
        except KeyboardInterrupt:
            self.quit_application()


def main():
    """Main entry point"""
    try:
        app = ClipboardManager()
        print("PyClip Clipboard Manager started!")
        print("Press Alt+C to open clipboard menu")
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        messagebox.showerror("Error", f"Failed to start PyClip: {e}")


if __name__ == "__main__":
    main()