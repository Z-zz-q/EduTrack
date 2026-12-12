import os,sys
import sqlite3
import hashlib
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
<<<<<<< HEAD
import pygame
=======

from menu import show_main_menu
>>>>>>> c39314b4bf84b14190333472f4b48bc8ac318b62




<<<<<<< HEAD
try:
    import pygame
    pygame.mixer.init()
    MUSIC_AVAILABLE = True
except Exception:
    MUSIC_AVAILABLE = False
=======
>>>>>>> c39314b4bf84b14190333472f4b48bc8ac318b62


DB_FILE = "users.db"
MUSIC_FILE = os.path.join("assets", "bg_music.mp3")

# ---------------- THEME MANAGER ----------------
class ThemeManager:
    def __init__(self):
        self.mode = "light"   # "light" / "dark"
        self.custom_bg = None  # if None, use default light bg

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

    def apply_global_theme(self, root):
        colours = self.get_colours()

        style = ttk.Style(root)
        style.theme_use("clam")

        style.configure(".", background=colours["bg"], foreground=colours["fg"])
        style.configure("TFrame", background=colours["bg"])
        style.configure("TLabel", background=colours["bg"], foreground=colours["fg"])

        style.configure(
            "TLabelframe",
            background=colours["panel"],
            foreground=colours["fg"],
            bordercolor=colours["fg"]
        )
        style.configure(
            "TLabelframe.Label",
            background=colours["panel"],
            foreground=colours["fg"]
        )

        style.configure(
            "TButton",
            background=colours["panel"],
            foreground=colours["fg"],
            padding=6
        )
        style.map(
            "TButton",
            background=[("active", colours["active"])],
            foreground=[("active", colours["fg"])]
        )

        style.configure(
            "TRadiobutton",
            background=colours["panel"],
            foreground=colours["fg"]
        )
        style.map(
            "TRadiobutton",
            background=[("active", colours["panel"])],
            foreground=[("active", colours["fg"])]
        )

        style.configure(
            "TCheckbutton",
            background=colours["panel"],
            foreground=colours["fg"]
        )
        style.map(
            "TCheckbutton",
            background=[("active", colours["panel"])],
            foreground=[("active", colours["fg"])]
        )

        style.configure(
            "TEntry",
            fieldbackground=colours["entry_bg"],
            foreground=colours["entry_fg"],
            insertcolor=colours["entry_fg"]
        )

        # Apply to all existing windows recursively
        for widget in root.winfo_children():
            self._apply_to_widget_tree(widget, colours)

        root.configure(bg=colours["bg"])

    def _apply_to_widget_tree(self, widget, colours):
        try:
            if isinstance(widget, tk.Label):
                widget.configure(bg=colours["bg"], fg=colours["fg"])
            elif isinstance(widget, (tk.Frame, tk.LabelFrame)):
                widget.configure(bg=colours["panel"])
                if isinstance(widget, tk.LabelFrame):
                    widget.configure(fg=colours["fg"])
            elif isinstance(widget, tk.Button):
                widget.configure(
                    bg=colours["panel"],
                    fg=colours["fg"],
                    activebackground=colours["active"]
                )
            elif isinstance(widget, tk.Entry):
                widget.configure(
                    bg=colours["entry_bg"],
                    fg=colours["entry_fg"],
                    insertbackground=colours["entry_fg"]
                )
        except tk.TclError:
            pass

        for child in widget.winfo_children():
            self._apply_to_widget_tree(child, colours)


theme_manager = ThemeManager()


# ---------------- DATABASE ----------------
def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            password_hash TEXT
        )
    """)
    conn.commit()
    conn.close()


def load_users():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT username, password_hash FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = {}
    for username, password_hash in rows:
        users[username] = password_hash
    return users


def save_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "REPLACE INTO users (username, password_hash) VALUES (?, ?)",
        (username, hash_password(password))
    )
    conn.commit()
    conn.close()


def verify_login(username, password):
    users = load_users()
    return username in users and users[username] == hash_password(password)


def update_password(username, new_password):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (hash_password(new_password), username)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0


# ---------------- USER ACCOUNT ----------------
class UserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("EduTrack - User Account")
        self.root.state("zoomed")
        self.root.resizable(True, True)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.current_user = None

        outer_frame = tk.Frame(self.root)
        outer_frame.grid(row=0, column=0, sticky="nsew")
        outer_frame.columnconfigure(0, weight=1)
        outer_frame.rowconfigure(0, weight=1)

        center_frame = tk.Frame(outer_frame)
        center_frame.grid(row=0, column=0)

        tk.Label(
            center_frame,
            text="===== User Account =====",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, pady=(0, 50))

        ttk.Button(
            center_frame,
            text="Sign up",
            width=32,
            command=self.signup_popup
        ).grid(row=1, column=0, pady=16, ipady=12)

        ttk.Button(
            center_frame,
            text="Log in",
            width=32,
            command=self.login_popup
        ).grid(row=2, column=0, pady=16, ipady=12)

        ttk.Button(
            center_frame,
            text="Setting",
            width=32,
            command=self.open_settings
        ).grid(row=3, column=0, pady=16, ipady=12)

        ttk.Button(
            center_frame,
            text="Exit",
            width=32,
            command=self.root.destroy
        ).grid(row=4, column=0, pady=16, ipady=12)

        theme_manager.apply_global_theme(self.root)

    def refresh_theme(self):
        theme_manager.apply_global_theme(self.root)

    def open_settings(self):
        win = SettingsWindow(self.root, self.current_user, self)
        win.grab_set()

    def signup_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Sign Up")
        win.state("zoomed")
        win.transient(self.root)
        win.grab_set()

        win.columnconfigure(0, weight=1)
        win.rowconfigure(0, weight=1)

        outer = tk.Frame(win)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        center = tk.Frame(outer)
        center.grid(row=0, column=0)

        tk.Label(
            center,
            text="Sign Up",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=(0, 50))

        tk.Label(center, text="Username:", font=("Arial", 16)).grid(
            row=1, column=0, padx=20, pady=20, sticky="e"
        )
        entry_user = ttk.Entry(center, font=("Arial", 16), width=30)
        entry_user.grid(row=1, column=1, padx=20, pady=20, ipady=8)

        tk.Label(center, text="Password:", font=("Arial", 16)).grid(
            row=2, column=0, padx=20, pady=20, sticky="e"
        )
        entry_pwd = ttk.Entry(center, show="*", font=("Arial", 16), width=30)
        entry_pwd.grid(row=2, column=1, padx=20, pady=20, ipady=8)

        def do_signup():
            username = entry_user.get().strip()
            password = entry_pwd.get()

            if not username:
                messagebox.showerror("Error", "Username cannot be empty!")
                return
            if not password:
                messagebox.showerror("Error", "Password cannot be empty!")
                return
            if username in load_users():
                messagebox.showerror("Failed", "Username already exists!")
                return

            save_user(username, password)
            messagebox.showinfo("Success", "Account created successfully!")
            win.destroy()
            self.refresh_theme()

        ttk.Button(
            center,
            text="Sign Up",
            width=25,
            command=do_signup
        ).grid(row=3, column=0, columnspan=2, pady=40, ipady=10)

        theme_manager.apply_global_theme(self.root)
        entry_user.focus()

    def login_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Log In")
        win.state("zoomed")
        win.transient(self.root)
        win.grab_set()

        win.columnconfigure(0, weight=1)
        win.rowconfigure(0, weight=1)

        outer = tk.Frame(win)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        center = tk.Frame(outer)
        center.grid(row=0, column=0)

        tk.Label(
            center,
            text="Log In",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=(0, 50))

        tk.Label(center, text="Username:", font=("Arial", 16)).grid(
            row=1, column=0, padx=20, pady=20, sticky="e"
        )
        entry_user = ttk.Entry(center, font=("Arial", 16), width=30)
        entry_user.grid(row=1, column=1, padx=20, pady=20, ipady=8)

        tk.Label(center, text="Password:", font=("Arial", 16)).grid(
            row=2, column=0, padx=20, pady=20, sticky="e"
        )
        entry_pwd = ttk.Entry(center, show="*", font=("Arial", 16), width=30)
        entry_pwd.grid(row=2, column=1, padx=20, pady=20, ipady=8)

        def do_login():
            username = entry_user.get().strip()
            password = entry_pwd.get()

            if verify_login(username, password):
                self.current_user = username
                messagebox.showinfo("Login Success", f"Welcome {username}!")
                win.destroy()

                self.root.destroy()
                show_main_menu(username)
            else:
                messagebox.showerror("Failed", "Invalid username or password!")

        ttk.Button(
            center,
            text="Log In",
            width=25,
            command=do_login
        ).grid(row=3, column=0, columnspan=2, pady=40, ipady=10)

        theme_manager.apply_global_theme(self.root)
        entry_user.focus()


# ---------------- SETTINGS ----------------
class SettingsWindow(tk.Toplevel):
    def __init__(self, parent, username, account_app):
        super().__init__(parent)
        self.parent = parent
        self.username = username
        self.account_app = account_app

        self.title("Settings")
        self.state("zoomed")
        self.resizable(True, True)

        self.theme_var = tk.StringVar(value=theme_manager.mode)
        self.music_var = tk.BooleanVar(value=False)
        self.music_path = MUSIC_FILE

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        outer = tk.Frame(self)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        center = tk.Frame(outer)
        center.grid(row=0, column=0)

        tk.Label(
            center,
            text="Settings",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, pady=(25, 25))

        status = f"Logged in as: {self.username}" if self.username else "Not logged in"
        tk.Label(center, text=status, font=("Arial", 14)).grid(
            row=1, column=0, pady=(0, 15)
        )

        theme_frame = tk.LabelFrame(center, text="Theme", font=("Arial", 14))
        theme_frame.grid(row=2, column=0, padx=40, pady=10, sticky="ew")

        ttk.Radiobutton(
            theme_frame,
            text="Light Mode",
            variable=self.theme_var,
            value="light",
            command=self.change_theme
        ).pack(side="left", padx=25, pady=15)

        ttk.Radiobutton(
            theme_frame,
            text="Dark Mode",
            variable=self.theme_var,
            value="dark",
            command=self.change_theme
        ).pack(side="left", padx=25, pady=15)

        music_frame = tk.LabelFrame(
            center, text="Background Music", font=("Arial", 14)
        )
        music_frame.grid(row=3, column=0, padx=40, pady=10, sticky="ew")

        ttk.Checkbutton(
            music_frame,
            text="Enable background music",
            variable=self.music_var,
            command=self.toggle_music
        ).pack(anchor="w", padx=20, pady=(12, 5))

        ttk.Button(
            music_frame,
            text="Choose Music File",
            command=self.choose_music
        ).pack(anchor="w", padx=20, pady=(0, 12))

        bg_frame = tk.LabelFrame(
            center, text="Background", font=("Arial", 14)
        )
        bg_frame.grid(row=4, column=0, padx=40, pady=10, sticky="ew")

        ttk.Button(
            bg_frame,
            text="Change Background Colour",
            command=self.change_background
        ).pack(padx=20, pady=12)

        account_frame = tk.LabelFrame(
            center, text="Account", font=("Arial", 14)
        )
        account_frame.grid(row=5, column=0, padx=40, pady=10, sticky="ew")

        ttk.Button(
            account_frame,
            text="Change Password",
            command=self.open_password_window
        ).pack(padx=20, pady=12)

        ttk.Button(
            center,
            text="Back",
            width=25,
            command=self.close_settings
        ).grid(row=6, column=0, pady=20, ipady=8)

        theme_manager.apply_global_theme(self.parent)
        self.protocol("WM_DELETE_WINDOW", self.close_settings)

    def change_theme(self):
        theme_manager.mode = self.theme_var.get()
        theme_manager.apply_global_theme(self.parent)
        self.account_app.refresh_theme()

    def choose_music(self):
        path = filedialog.askopenfilename(
            title="Select Music",
            filetypes=[
                ("Audio files", "*.mp3 *.wav *.ogg"),
                ("All files", "*.*")
            ]
        )
        if path:
            self.music_path = path
            messagebox.showinfo(
                "Music Selected",
                "Music file selected. Tick the box to play."
            )

    def toggle_music(self):
        if not MUSIC_AVAILABLE:
            messagebox.showerror(
                "Error",
                "pygame is not installed. Run: pip install pygame"
            )
            self.music_var.set(False)
            return

        if self.music_var.get():
            if not os.path.exists(self.music_path):
                messagebox.showwarning(
                    "Music Not Found",
                    "Put bg_music.mp3 inside assets folder, "
                    "or choose a music file."
                )
                self.music_var.set(False)
                return

            try:
                pygame.mixer.music.load(self.music_path)
                pygame.mixer.music.play(-1)
            except Exception as error:
                messagebox.showerror("Error", f"Cannot play music: {error}")
                self.music_var.set(False)
        else:
            pygame.mixer.music.stop()

    def change_background(self):
        selection = tk.Toplevel(self)
        selection.title("Choose Background")
        selection.state("zoomed")
        selection.transient(self)
        selection.grab_set()

        selection.columnconfigure(0, weight=1)
        selection.rowconfigure(0, weight=1)

        outer = tk.Frame(selection)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        center = tk.Frame(outer)
        center.grid(row=0, column=0)

        tk.Label(
            center,
            text="Select Background Colour",
            font=("Arial", 20, "bold")
        ).pack(pady=30)

        colours = [
            ("White", "#ffffff"),
            ("Light Blue", "#dceeff"),
            ("Light Pink", "#ffe6ef"),
            ("Light Green", "#e6f5e6")
        ]

        def choose_colour(colour):
            # Dark mode still wins if currently dark
            if theme_manager.mode == "light":
                theme_manager.custom_bg = colour
            else:
                messagebox.showinfo(
                    "Note",
                    "Colour saved. Switch to Light Mode to see it."
                )
                theme_manager.custom_bg = colour

            theme_manager.apply_global_theme(self.parent)
            self.account_app.refresh_theme()
            selection.destroy()

        for name, colour in colours:
            tk.Button(
                center,
                text=name,
                bg=colour,
                width=25,
                font=("Arial", 12),
                command=lambda c=colour: choose_colour(c)
            ).pack(pady=8, ipady=6)

        theme_manager.apply_global_theme(self.parent)

    def open_password_window(self):
        win = tk.Toplevel(self)
        win.title("Change Password")
        win.state("zoomed")
        win.transient(self)
        win.grab_set()

        win.columnconfigure(0, weight=1)
        win.rowconfigure(0, weight=1)

        outer = tk.Frame(win)
        outer.grid(row=0, column=0, sticky="nsew")
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        center = tk.Frame(outer)
        center.grid(row=0, column=0)

        tk.Label(
            center,
            text="Change Password",
            font=("Arial", 28, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=(0, 40))

        if self.username:
            target_username = self.username
        else:
            tk.Label(center, text="Username:", font=("Arial", 16)).grid(
                row=1, column=0, padx=20, pady=20, sticky="e"
            )
            user_entry = ttk.Entry(center, font=("Arial", 16), width=30)
            user_entry.grid(row=1, column=1, padx=20, pady=20, ipady=8)

        old_row = 2 if not self.username else 1
        new_row = 3 if not self.username else 2
        button_row = 4 if not self.username else 3

        tk.Label(center, text="Old Password:", font=("Arial", 16)).grid(
            row=old_row, column=0, padx=20, pady=20, sticky="e"
        )
        old_entry = ttk.Entry(center, show="*", font=("Arial", 16), width=30)
        old_entry.grid(row=old_row, column=1, padx=20, pady=20, ipady=8)

        tk.Label(center, text="New Password:", font=("Arial", 16)).grid(
            row=new_row, column=0, padx=20, pady=20, sticky="e"
        )
        new_entry = ttk.Entry(center, show="*", font=("Arial", 16), width=30)
        new_entry.grid(row=new_row, column=1, padx=20, pady=20, ipady=8)

        def do_change():
            username = self.username if self.username else user_entry.get().strip()
            old_password = old_entry.get()
            new_password = new_entry.get()

            if not username:
                messagebox.showerror("Error", "Username cannot be empty!")
                return

            users = load_users()
            if username not in users:
                messagebox.showerror("Error", "User not found!")
                return
            if users[username] != hash_password(old_password):
                messagebox.showerror("Error", "Old password is incorrect!")
                return
            if not new_password.strip():
                messagebox.showerror("Error", "New password cannot be empty!")
                return

            if update_password(username, new_password):
                messagebox.showinfo("Success", "Password updated successfully!")
                win.destroy()
            else:
                messagebox.showerror("Error", "Unable to update password!")

        ttk.Button(
            center,
            text="Confirm",
            width=25,
            command=do_change
        ).grid(row=button_row, column=0, columnspan=2, pady=35, ipady=10)

        theme_manager.apply_global_theme(self.parent)

        if not self.username:
            user_entry.focus()
        else:
            old_entry.focus()

    def close_settings(self):
        if MUSIC_AVAILABLE:
            pygame.mixer.music.stop()
        self.destroy()
        theme_manager.apply_global_theme(self.parent)


# ---------------- START ----------------
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = UserApp(root)
    root.mainloop()