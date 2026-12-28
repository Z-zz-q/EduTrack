
import tkinter as tk
from tkinter import ttk
import json
import os



import json
import os

class ThemeManager:

    def __init__(self):
        self.mode = "light"
        self.custom_bg = None
        self.windows = []
<<<<<<< HEAD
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
=======
        self.config_file = os.path.join(
          os.path.dirname(os.path.abspath(__file__)),
          "theme_config.json"
        )
>>>>>>> origin

        self.load_settings()
    def load_settings(self):
        try:
            with open(self.config_file, "r", encoding="utf-8") as file:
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

        with open(self.config_file, "w", encoding="utf-8") as file:
             json.dump(settings, file, indent=4)
    def start_auto_refresh(self, root, interval=1000):
        def check_theme():
         old_mode = self.mode
         old_bg = self.custom_bg

         self.load_settings()

         if old_mode != self.mode or old_bg != self.custom_bg:
            self.refresh_all()

         root.after(interval, check_theme)

        check_theme()
    def register_window(self, window):

        if window not in self.windows:
            self.windows.append(window)

    def get_colours(self):

     if self.mode == "dark":
        return {
            "bg": "#202124",
            "fg": "#ffffff",
            "frame": "#303134",
            "button": "#444444",
            "entry": "#3c4043"
        }

     else:

      return {
        "bg": self.custom_bg or "#ffffff",
        "fg": "#000000",
        "frame": "#f0f0f0",
        "button": "#e0e0e0",
        "entry": "#ffffff"
      }

    def apply_global_theme(self, window):

        colours = self.get_colours()

        self._apply_widget_theme(window, colours)

    def _apply_widget_theme(self, widget, colours):

        try:

            if isinstance(widget, (tk.Tk, tk.Toplevel)):
                widget.configure(bg=colours["bg"])

            elif isinstance(widget, tk.Frame):
                widget.configure(bg=colours["frame"])

            elif isinstance(widget, tk.LabelFrame):
                widget.configure(
                    bg=colours["frame"],
                    fg=colours["fg"]
                )

            elif isinstance(widget, tk.Label):
                widget.configure(
                    bg=colours["frame"],
                    fg=colours["fg"]
                )

            elif isinstance(widget, tk.Button):
                widget.configure(
                    bg=colours["button"],
                    fg=colours["fg"],
                    activebackground=colours["entry"],
                    activeforeground=colours["fg"]
                )

            elif isinstance(widget, tk.Entry):
                widget.configure(
                    bg=colours["entry"],
                    fg=colours["fg"],
                    insertbackground=colours["fg"]
                )
            elif isinstance(widget, tk.Text):
                widget.configure(
                    bg=colours["entry"],
                    fg=colours["fg"],
                     insertbackground=colours["fg"]
                 )

            elif isinstance(widget, (tk.Checkbutton, tk.Radiobutton)):
             widget.configure(
                bg=colours["frame"],
                fg=colours["fg"],
                selectcolor=colours["button"],
                activebackground=colours["frame"],
                activeforeground=colours["fg"]
             )

            elif isinstance(widget, tk.Listbox):
                widget.configure(
                    bg=colours["entry"],
                    fg=colours["fg"],
                    selectbackground=colours["button"],
                    selectforeground=colours["fg"]
                 )

        except tk.TclError:
            pass

        for child in widget.winfo_children():
            self._apply_widget_theme(child, colours)

        if isinstance(widget, (tk.Tk, tk.Toplevel)):
            self._apply_ttk_theme()

    def _apply_ttk_theme(self):

        style = ttk.Style()
        if style.theme_use() != "clam":
          style.theme_use("clam")
        colours = self.get_colours()

        style.configure(
            ".",
            background=colours["frame"],
            foreground=colours["fg"]
        )

        style.configure(
            "TButton",
            background=colours["button"],
            foreground=colours["fg"]
        )

        style.configure(
            "TLabel",
            background=colours["frame"],
            foreground=colours["fg"]
        )

        style.configure(
            "TFrame",
            background=colours["frame"]
        )

        style.configure(
            "TLabelframe",
            background=colours["frame"],
            foreground=colours["fg"]
        )

        style.configure(
            "TLabelframe.Label",
            background=colours["frame"],
            foreground=colours["fg"]
        )

        style.configure(
            "TEntry",
            fieldbackground=colours["entry"],
            foreground=colours["fg"]
        )

        style.configure(
            "TCombobox",
            fieldbackground=colours["entry"],
            foreground=colours["fg"]
        )

        style.configure(
            "TRadiobutton",
            background=colours["frame"],
            foreground=colours["fg"]
        )
        style.configure(
            "TCheckbutton",
            background=colours["frame"],
            foreground=colours["fg"]
)

        style.configure(
         "Treeview",
         background=colours["entry"],
         foreground=colours["fg"],
         fieldbackground=colours["entry"]
)

        style.configure(
         "Treeview.Heading",
         background=colours["button"],
         foreground=colours["fg"]
)
    def refresh_all(self):

        active_windows = []

        for window in self.windows:

            try:

                if window.winfo_exists():
                    self.apply_global_theme(window)
                    active_windows.append(window)

            except tk.TclError:
                pass

        self.windows = active_windows


# Create ONE global ThemeManager instance
theme_manager = ThemeManager()
