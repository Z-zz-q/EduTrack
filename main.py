import subprocess                    # Opens other EduTrack program files
import sys                           # Gets the Python interpreter currently being used
from pathlib import Path             # Builds file paths safely
import tkinter as tk                 # Creates the application window
from tkinter import messagebox, ttk  # Provides styled widgets and pop-up messages


PROJECT_DIR = Path(__file__).resolve().parent  # Gets the EduTrack project folder


def open_feature(filename):
    """Opens another EduTrack feature in a separate window."""

    feature_path = PROJECT_DIR / filename  # Creates the full path to the feature file

    if feature_path.exists():
        subprocess.Popen([sys.executable, str(feature_path)])  # Runs the selected Python file
    else:
        messagebox.showerror(
            "Feature Not Found",
            f"Could not find {filename}."
        )


def show_main_menu(username="Student"):
    """Displays the main menu after a user logs in."""

    root = tk.Tk()  # Creates the main menu window
    root.title("EduTrack - Main Menu")  # Sets the window title
    root.geometry("700x500")  # Sets the starting window size
    root.resizable(False, False)  # Prevents the user from resizing the window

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
        command=lambda: open_feature("planner.py"),
        width=30
    ).pack(pady=8)

    ttk.Button(
        button_frame,
        text="Study Resources Organizer",
        command=lambda: open_feature("ResourcesOrganizer.py"),
        width=30
    ).pack(pady=8)

    ttk.Button(
        button_frame,
        text="GPA / CGPA Calculator",
        command=lambda: messagebox.showinfo(
            "Coming Soon",
            "The GPA / CGPA Calculator will be added soon."
        ),
        width=30
    ).pack(pady=8)

    ttk.Button(
        main_frame,
        text="Log Out",
        command=root.destroy,  # Closes the menu window
        width=20
    ).pack(pady=(35, 0))

    root.mainloop()  # Keeps the menu window open


if __name__ == "__main__":
    show_main_menu()  # Opens the menu when main.py runs directly