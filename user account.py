import os
import hashlib
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from menu import show_main_menu

#------hashpassword-----
def hash_password(password):
    encoded_text = password.encode("utf-8")
    sha_object = hashlib.sha256(encoded_text)
    return sha_object.hexdigest()


def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password_hash TEXT
    )
    """)
    conn.commit()
    conn.close()


def save_users(user_data):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    for username, pwdh in user_data.items():
        cursor.execute("""
        REPLACE INTO users (username, password_hash)
        VALUES (?, ?)
        """, (username, pwdh))
    conn.commit()
    conn.close()


def load_users():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT username, password_hash FROM users")
    rows = cursor.fetchall()
    conn.close()
    users = {}
    for uname, phash in rows:
        users[uname] = phash
    return users


# ========== APP main ==========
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

        
        title_label = tk.Label(
            center_frame,
            text="==== User Account ====",
            font=("Arial", 18, "bold")
        )
        title_label.grid(row=0, column=0, pady=(0, 40))

        
        btn_config = {
            "width": 30,
            
        }

        ttk.Button(
            center_frame,
            text="Sign up",
            command=self.signup_popup,
            **btn_config
        ).grid(row=1, column=0, pady=12)

        ttk.Button(
            center_frame,
            text="Log in",
            command=self.login_popup,
            **btn_config
        ).grid(row=2, column=0, pady=12)

        ttk.Button(
            center_frame,
            text="Change Password",
            command=self.change_pass_popup,
            **btn_config
        ).grid(row=3, column=0, pady=12)

        ttk.Button(
            center_frame,
            text="Log out",
            command=self.logout,
            **btn_config
        ).grid(row=4, column=0, pady=12)

        ttk.Button(
            center_frame,
            text="Exit",
            command=self.root.destroy,
            **btn_config
        ).grid(row=5, column=0, pady=12)

    # -------- signup window--------
    def signup_popup(self):
        win = tk.Toplevel()
        win.title("Sign Up")
        win.geometry("280x160")

        ttk.Label(win, text="Username:").grid(row=0, column=0, pady=4)
        entry_user = ttk.Entry(win)
        entry_user.grid(row=0, column=1)

        ttk.Label(win, text="Password:").grid(row=1, column=0, pady=4)
        entry_pwd = ttk.Entry(win, show="*")
        entry_pwd.grid(row=1, column=1)

        def do_signup():
            username = entry_user.get().strip()
            password = entry_pwd.get()
            users = load_users()

            if username in users:
                messagebox.showerror("Error", "Username already exists!")
                return
            if username == "" or password == "":
                messagebox.showerror("Error", "Cannot empty!")
                return

            users[username] = hash_password(password)
            save_users(users)
            messagebox.showinfo("Success", "Sign up successful!")
            win.destroy()

        ttk.Button(win, text="Register", command=do_signup).grid(row=2, column=0, columnspan=2, pady=4)

    # -------- window--------
    def login_popup(self):
        win = tk.Toplevel()
        win.title("Log In")
        win.geometry("280x160")

        ttk.Label(win, text="Username:").grid(row=0, column=0, pady=4)
        entry_user = ttk.Entry(win)
        entry_user.grid(row=0, column=1)

        ttk.Label(win, text="Password:").grid(row=1, column=0, pady=4)
        entry_pwd = ttk.Entry(win, show="*")
        entry_pwd.grid(row=1, column=1)

        def do_login():
            username = entry_user.get().strip()
            password = entry_pwd.get()
            users = load_users()

            if username in users and users[username] == hash_password(password):
                self.current_user = username
                messagebox.showinfo("Login Success!", f"Welcome {username}!")
                win.destroy()
                self.root.destroy()
                show_main_menu(username)  
            else:
                messagebox.showerror("Failed", "Invalid username or password!")

        ttk.Button(win, text="Login", command=do_login).grid(row=2, column=0, columnspan=2, pady=4)

    # -------- change password--------
    def change_pass_popup(self):
        if self.current_user is None:
            messagebox.showwarning("Oops", "Please log in first!")
            return

        win = tk.Toplevel()
        win.title("Change Password")
        win.geometry("300x180")

        ttk.Label(win, text="Old Password:").grid(row=0, column=0, pady=4)
        entry_old = ttk.Entry(win, show="*")
        entry_old.grid(row=0, column=1)

        ttk.Label(win, text="New Password:").grid(row=1, column=0, pady=4)
        entry_new = ttk.Entry(win, show="*")
        entry_new.grid(row=1, column=1)

        def do_change():
            old_pwd = entry_old.get()
            new_pwd = entry_new.get()
            users = load_users()

            if users[self.current_user] != hash_password(old_pwd):
                messagebox.showerror("Wrong", "Old password is incorrect!")
                return
            if new_pwd == "":
                messagebox.showerror("Error", "New password cannot empty!")
                return

            users[self.current_user] = hash_password(new_pwd)
            save_users(users)
            messagebox.showinfo("Success", "Password updated successfully!")
            win.destroy()

        ttk.Button(win, text="Update", command=do_change).grid(row=2, column=0, columnspan=2, pady=4)

    # -------- logout --------
    def logout(self):
        if self.current_user is None:
            messagebox.showinfo("", "You haven't logged in yet!")
            return
        messagebox.showinfo("Goodbye", f"You have logged out, {self.current_user}!")
        self.current_user = None


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = UserApp(root)
    root.mainloop()