import os
import sqlite3
import hashlib
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from theme import theme_manager
from menu import show_main_menu


DB_FILE = "users.db"
MUSIC_FILE = os.path.join("assets", "bg_music.mp3")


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
        self.theme_manager = theme_manager
        self.root = root
        self.root.title("EduTrack - User Account")
        self.root.state("zoomed")
        self.root.resizable(True, True)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        self.current_user = None

        
        self.theme_manager.register_window(self.root)
        self.theme_manager.apply_global_theme(self.root)  
        self.theme_manager.start_auto_refresh(self.root)    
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

       
        self.theme_manager.apply_global_theme(self.root)

    def refresh_theme(self):
        self.theme_manager.apply_global_theme(self.root)

    def open_settings(self):
     try:
        from setting import SettingsWindow

        win = SettingsWindow(
            self.root,
            self.current_user,
            self
        )

        win.grab_set()

     except Exception as e:
        messagebox.showerror(
            "Settings Error",
            str(e)
        )
        print("ERROR:", e)
    def signup_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Sign Up")
        win.state("zoomed")
        win.transient(self.root)
        win.grab_set()

        self.theme_manager.register_window(win)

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


     self.theme_manager.apply_global_theme(win)
      ttk.Button(
         center,
         text="Sign Up",
          width=25,
         command=do_signup
        ).grid(
         row=3,
         column=0,
         columnspan=2,
         pady=40,
         ipady=10
     )

            
        ttk.Button(
             center,
             text="Sign Up",
              width=25,
             command=do_signup
            ).grid(
              row=3,
            column=0,
             columnspan=2,
              pady=40,
            ipady=10
            )
        self.theme_manager.apply_global_theme(win)

        entry_user.focus()
        

    def login_popup(self):
        win = tk.Toplevel(self.root)
        win.title("Log In")
        win.state("zoomed")
        win.transient(self.root)
        win.grab_set()

        self.theme_manager.register_window(win)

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

        self.theme_manager.apply_global_theme(win)
        entry_user.focus()




# ---------------- START ----------------
if __name__ == "__main__":
    init_db()
    root = tk.Tk()

    app = UserApp(root)
    root.mainloop()
#1