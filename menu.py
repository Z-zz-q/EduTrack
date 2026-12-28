import subprocess                    # Opens other EduTrack program files
import sys                           # Gets the Python interpreter currently being used
from pathlib import Path             # Builds file paths safely
import tkinter as tk                 # Creates the application window
from tkinter import messagebox, ttk  # Provides styled widgets and pop-up messages
from theme import theme_manager

PROJECT_DIR = Path(__file__).resolve().parent  # Gets the EduTrack project folder



def open_feature(filename, root):
    """Hides the main menu and opens another feature."""

    feature_path = PROJECT_DIR / filename

    if feature_path.exists():

        # Hides the Main Menu
        root.withdraw()

        try:
            # Opens the selected feature
            process = subprocess.Popen(
                [sys.executable, str(feature_path)]
            )

            # Checks whether the feature is still running
            def check_feature():
                if process.poll() is None:
                    root.after(500, check_feature)

                else:
                    # Shows the Main Menu again
                    root.deiconify()

            root.after(500, check_feature)

        except OSError as error:
            root.deiconify()

            messagebox.showerror(
                "Error",
                f"Could not open {filename}.\n{error}"
            )

    else:
        messagebox.showerror(
            "Feature Not Found",
            f"Could not find {filename}."
        )



def logout(root):
    """Closes Main Menu and returns to User Account."""

    feature_path = PROJECT_DIR / "user_account.py"

    if feature_path.exists():
        try:
            subprocess.Popen([sys.executable, str(feature_path)])
            root.destroy()  # Completely closes Main Menu

        except OSError as error:
            messagebox.showerror("Error", str(error))

    else:
        messagebox.showerror(
            "File Not Found",
            "Could not find user account.py."
        )
        


def show_main_menu(username="Student"):
    """Displays the main menu after a user logs in."""

    root = tk.Tk()  # Creates the main menu window
    root.title("EduTrack - Main Menu")  # Sets the window title
    root.geometry("700x500")# Sets the starting window size
    
    root.resizable(False, False)  # Prevents the user from resizing the window
    
    theme_manager.register_window(root)
    theme_manager.apply_global_theme(root)
    theme_manager.start_auto_refresh(root)
    main_frame = ttk.Frame(root, padding=30)  # Creates the main content area
    main_frame.pack(fill="both", expand=True)

    ttk.Label(
        main_frame,
        text=f"Welcome, {username}!",
        font=("Arial", 22, "bold")
    ).pack(pady=(20, 8))

    ttk.Label(
        main_frame,
        text="Choose a feature to continue",
        font=("Arial", 12)
    ).pack(pady=(0, 30))

    button_frame = ttk.Frame(main_frame)  # Holds the menu buttons
    button_frame.pack()

    ttk.Button(
        button_frame,
        text="Study Planner",
        command=lambda: open_feature("planner.py", root),
        width=30
    ).pack(pady=8)

    ttk.Button(
        button_frame,
        text="Study Resources Organizer",
        command=lambda: open_feature("ResourcesOrganizer.py", root),
        width=30
    ).pack(pady=8)

    ttk.Button(
        button_frame,
        text="GPA Calculator",
        command=lambda: open_feature("gpa.py", root),
        width=30
    ).pack(pady=8)

    ttk.Button(
        button_frame,
         text="CGPA Calculator",
        command=lambda: open_feature("cgpa.py", root),
        width=30
    ).pack(pady=8)

    ttk.Button(
        main_frame,
        text="Log Out",
        command=lambda: logout(root),
        width=20
    ).pack(pady=(35, 0))
   
    root.mainloop()  # Keeps the menu window open


if __name__ == "__main__":
    show_main_menu()  # Opens the menu when main.py runs directly
