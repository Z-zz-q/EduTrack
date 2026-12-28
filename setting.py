# ---------------- SETTINGS ----------------
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox,filedialog
from theme import theme_manager
from user_account import load_users, hash_password, update_password

class SettingsWindow(tk.Toplevel):
    def __init__(self, parent, username, account_app):
        super().__init__(parent)
        self.parent = parent
        self.username = username
        self.account_app = account_app
        self.theme_manager = theme_manager

        self.title("Settings")
        self.state("zoomed")
        self.resizable(True, True)

        self.theme_manager.register_window(self)

        self.theme_var = tk.StringVar(value=self.theme_manager.mode)
        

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

        theme_manager.apply_global_theme(self)
        self.protocol("WM_DELETE_WINDOW", self.close_settings)

    def change_theme(self):
        self.theme_manager.mode = self.theme_var.get()
        self.theme_manager.save_settings()
        self.theme_manager.refresh_all()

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

    

    def change_background(self):
        selection = tk.Toplevel(self)
        selection.title("Choose Background")
        selection.state("zoomed")
        selection.transient(self)
        selection.grab_set()

        self.theme_manager.register_window(selection)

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
            self.theme_manager.custom_bg = colour
            self.theme_manager.save_settings()
            self.theme_manager.refresh_all()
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

        self.theme_manager.apply_global_theme(selection)

    def open_password_window(self):
        win = tk.Toplevel(self)
        win.title("Change Password")
        win.state("zoomed")
        win.transient(self)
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

        self.theme_manager.apply_global_theme(win)

        if not self.username:
            user_entry.focus()
        else:
            old_entry.focus()

    def close_settings(self):
        self.destroy()
#for test only
if __name__ == "__main__":
    test_root = tk.Tk()
    test_root.withdraw()  

    
    SettingsWindow(test_root, "test_user", None)

    test_root.mainloop()
