import tkinter as tk
from tkinter import ttk
import json
import os
class ThemeManager:
    def __init__(self):
        self.mode = "light"
        self.custom_bg = None
        self.windows = []
    def __init__(self):
        self.mode = "light"
        self.custom_bg = None
        self.windows = []

    self.config_file = os.path.join(
        os.path.dirname(__file__),
        "theme_config.json"
    )

    self.load_settings()
    def load_settings(self):
    try:
        with open(self.config_file, "r") as file:
            settings = json.load(file)

        self.mode = settings.get("mode", "light")
        self.custom_bg = settings.get("custom_bg")

    except (FileNotFoundError, json.JSONDecodeError):
        self.mode = "light"
        self.custom_bg = None


    def save_settings(self):
       settings = {
        "mode": self.mode,
        "custom_bg": self.custom_bg
       }

       with open(self.config_file, "w") as file:
        json.dump(settings, file, indent=4)

    def register_window(self, win):
        if win not in self.windows:
            self.windows.append(win)

    def unregister_window(self, win):
        if win in self.windows:
            self.windows.remove(win)

    def get_colours(self):
        if self.mode == "dark":
            return {
                "bg": "#1e1e1e",
                "panel": "#2b2b2b",
                "fg": "#ffffff",
                "entry_bg": "#3c3c3c",
                "entry_fg": "#ffffff",
                "active": "#4a4a4a"
            }
        else:
            bg = self.custom_bg if self.custom_bg else "#ffffff"
            return {
                "bg": bg,
                "panel": bg,
                "fg": "#000000",
                "entry_bg": "#ffffff",
                "entry_fg": "#000000",
                "active": "#e6e6e6"
            }

    def _apply_to_widget_tree(self, widget, colours):
        try:
            if isinstance(widget, tk.Label):
                widget.configure(bg=colours["bg"], fg=colours["fg"])
            elif isinstance(widget, (tk.Frame, tk.LabelFrame)):
                widget.configure(bg=colours["panel"])
                if isinstance(widget, tk.LabelFrame):
                    widget.configure(fg=colours["fg"])
            elif isinstance(widget, tk.Button):
                widget.configure(bg=colours["panel"], fg=colours["fg"], activebackground=colours["active"])
            elif isinstance(widget, tk.Entry):
                widget.configure(bg=colours["entry_bg"], fg=colours["entry_fg"], insertbackground=colours["entry_fg"])
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._apply_to_widget_tree(child, colours)

    def apply_global_theme(self, root):
        colours = self.get_colours()
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", background=colours["bg"], foreground=colours["fg"])
        style.configure("TFrame", background=colours["bg"])
        style.configure("TLabel", background=colours["bg"], foreground=colours["fg"])
        style.configure("TLabelframe", background=colours["panel"], foreground=colours["fg"])
        style.configure("TLabelframe.Label", background=colours["panel"], foreground=colours["fg"])
        style.configure("TButton", background=colours["panel"], foreground=colours["fg"])
        style.map("TButton", background=[("active", colours["active"])])
        style.configure("TRadiobutton", background=colours["panel"], foreground=colours["fg"])
        style.configure("TCheckbutton", background=colours["panel"], foreground=colours["fg"])
        style.configure("TEntry", fieldbackground=colours["entry_bg"], foreground=colours["entry_fg"], insertcolor=colours["entry_fg"])

        for widget in root.winfo_children():
            self._apply_to_widget_tree(widget, colours)
        root.configure(bg=colours["bg"])

    def refresh_all(self):
        for win in self.windows:
            try:
                if win.winfo_exists():
                    self.apply_global_theme(win)
            except tk.TclError:
                pass
#1

theme_manager = ThemeManager()
