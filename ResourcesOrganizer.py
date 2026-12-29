import os                             # open uploaded files
import shutil                         # copies uploaded files into the resources folder
import sqlite3                        # stores resource information in a local database
from pathlib import Path              # safely handle paths
from datetime import datetime         # records the date and time when a resource is deleted
import tkinter as tk                  # creates the application window and basic widgets
from tkinter import ttk, filedialog, messagebox   # provides styled widgets and a file dialog
from theme import theme_manager
print("Resources Organizer is running!")
PROJECT_DIR = Path(__file__).resolve().parent    # Gets the folder where this Python file is located
RESOURCES_DIR = PROJECT_DIR / "resources"        # Sets the folder used to store uploaded resources
RESOURCES_DIR.mkdir(exist_ok=True)               # Creates the resources folder if it doesn't exist

DATABASE_PATH = PROJECT_DIR / "edutrack.db"      # Sets the location of the local database file


def choose_file():
    """Opens a dialog for the user to select a study resource file."""

    file_path = filedialog.askopenfilename(
        title="Choose a study resource",
        filetypes=[
            ("Supported files", "*.pdf *.doc *.docx *.ppt *.pptx *.png *.jpg *.jpeg"),
            ("All files", "*.*")
        ]
    )

    if file_path:
        selected_file_var.set(file_path)      # Shows the selected file path in the form


def upload_resource():
    """Copies the selected file and saves its information in the database."""

    subject = subject_var.get().strip()          # Gets and cleans the subject name
    resource_type = resource_type_var.get()      # Gets the selected resource category
    title = title_var.get().strip()              # Gets and cleans the resource title
    tags = tags_var.get().strip()
    source_path = Path(selected_file_var.get())  # Gets the selected file path

    # Checks that all required fields have been completed
    if not subject or not title or not selected_file_var.get():
        messagebox.showwarning(
            "Missing Information",
            "Please enter a subject and title, then choose a file."
        )
        return  # Stops the function if information is missing

    # Checks that the selected file still exists
    if not source_path.is_file():
        messagebox.showerror(
            "File Not Found",
            "The selected file no longer exists. Please choose it again."
        )
        return  # Stops the function if the file cannot be found

    # Creates a folder based on subject and resource type
    destination_folder = RESOURCES_DIR / subject / resource_type
    destination_folder.mkdir(parents=True, exist_ok=True)

    # Creates the final path where the uploaded file will be stored
    destination_path = destination_folder / source_path.name

    # Prevents a file with the same name from being overwritten
    if destination_path.exists():
        messagebox.showwarning(
            "File Already Exists",
            f"This file already exists:\n\n{destination_path}"
        )
        return

    try:
        shutil.copy2(source_path, destination_path)  # Copies the selected file

        connection = sqlite3.connect(DATABASE_PATH)  # Connects to the database
        cursor = connection.cursor()                 # Creates a cursor to run SQL commands

        # Saves the uploaded resource information in the resources table
        cursor.execute("""
            INSERT INTO resources (
                subject, resource_type, title, file_path, tags, uploaded_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            subject,
            resource_type,
            title,
            str(destination_path),
            tags,
            datetime.now().strftime("%Y-%m-%d %H:%M")
        ))

        connection.commit()  # Saves the new resource record
        connection.close()   # Closes the database connection
        load_resources()     # Refreshes the resource list after a successful upload


        # Clears the form after a successful upload
        subject_var.set("")
        resource_type_var.set("Notes")
        title_var.set("")
        selected_file_var.set("")
        tags_var.set("")
        

        messagebox.showinfo(
            "Upload Complete",
            "Your study resource was uploaded successfully."
        )

    except (OSError, sqlite3.Error) as error:
        # Shows an error message if file copying or database saving fails
        messagebox.showerror(
            "Upload Failed",
            f"Could not upload this resource.\n{error}"
        )


def load_resources():
    """Loads active resources based on the search filters."""

    # Removes old rows before loading the latest data
    for item in resources_table.get_children():
        resources_table.delete(item)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    # Gets the search values
    search_subject = search_subject_var.get().strip()
    search_type = search_type_var.get()

    # Starts with active resources only
    query = """
        SELECT id, subject, resource_type, title ,tags, uploaded_at
        FROM resources
        WHERE is_deleted = 0
    """

    parameters = []

    # Filters by Subject
    if search_subject:
        query += " AND subject LIKE ?"
        parameters.append(f"%{search_subject}%")

    # Filters by Resource Type
    if search_type != "All":
        query += " AND resource_type = ?"
        parameters.append(search_type)

    # Keeps the original sorting
    query += " ORDER BY subject COLLATE NOCASE ASC, id DESC"

    cursor.execute(query, parameters)

    resources = cursor.fetchall()
    connection.close()

    # Displays matching resources
    for resource in resources:
        resources_table.insert(
            "",
            "end",
            iid=resource[0],
            values=resource[1:]
        )



def edit_selected_resource():
    selected = resources_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a resource to edit."
        )
        return

    resource_id = int(selected[0])

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT subject, resource_type, title, tags
        FROM resources
        WHERE id = ? AND is_deleted = 0
    """, (resource_id,))

    resource = cursor.fetchone()
    connection.close()

    if resource is None:
        messagebox.showerror(
            "Error",
            "Resource not found."
        )
        return

    current_subject, current_type, current_title, current_tags = resource

    edit_window = tk.Toplevel(root)
    edit_window.title("Edit Resource")
    edit_window.geometry("400x350")
    edit_window.resizable(False, False)

    # Subject
    ttk.Label(edit_window, text="Subject:").pack(pady=(15, 5))

    subject_var = tk.StringVar(value=current_subject)
    ttk.Entry(
        edit_window,
        textvariable=subject_var,
        width=40
    ).pack()

    # Resource Type
    ttk.Label(edit_window, text="Type:").pack(pady=(10, 5))

    type_var = tk.StringVar(value=current_type)
    ttk.Combobox(
        edit_window,
        textvariable=type_var,
        values=["Notes", "Slides", "Past Year Questions"],
        state="readonly",
        width=37
    ).pack()

    # Title
    ttk.Label(edit_window, text="Title:").pack(pady=(10, 5))

    title_var = tk.StringVar(value=current_title)
    ttk.Entry(
        edit_window,
        textvariable=title_var,
        width=40
    ).pack()

    # Tags
    ttk.Label(edit_window, text="Tags:").pack(pady=(10, 5))

    tags_var = tk.StringVar(value=current_tags or "")
    ttk.Entry(
        edit_window,
        textvariable=tags_var,
        width=40
    ).pack()

    def save_changes():
        new_subject = subject_var.get().strip()
        new_type = type_var.get()
        new_title = title_var.get().strip()
        new_tags = tags_var.get().strip()

        if not new_subject or not new_title:
            messagebox.showwarning(
                "Missing Information",
                "Subject and Title cannot be empty.",
                parent=edit_window
            )
            return

        connection = sqlite3.connect(DATABASE_PATH)

        try:
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE resources
                SET subject = ?,
                    resource_type = ?,
                    title = ?,
                    tags = ?
                WHERE id = ? AND is_deleted = 0
            """, (
                new_subject,
                new_type,
                new_title,
                new_tags,
                resource_id
            ))

            connection.commit()

        except sqlite3.Error as error:
            connection.rollback()
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=edit_window
            )
            return

        finally:
            connection.close()

        edit_window.destroy()
        load_resources()

        messagebox.showinfo(
            "Success",
            "Resource information updated successfully."
        )

    ttk.Button(
        edit_window,
        text="Save Changes",
        command=save_changes
    ).pack(pady=20)




def open_resource(event):
    """Opens the selected study resource."""

    selected_item = resources_table.selection()

    if not selected_item:
        return

    resource_id = selected_item[0]

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT file_path FROM resources WHERE id = ?",
        (resource_id,)
    )

    result = cursor.fetchone()
    connection.close()

    if result:
        file_path = result[0]

        if os.path.exists(file_path):
            os.startfile(file_path)
        else:
            messagebox.showerror(
                "File Not Found",
                "The uploaded file cannot be found."
            )




def create_database():
    """Creates the table used to store uploaded resource information."""

    connection = sqlite3.connect(DATABASE_PATH)    # Connects to the database
    cursor = connection.cursor()                   # Creates a cursor to run SQL commands

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            resource_type TEXT NOT NULL,
            title TEXT NOT NULL,
            file_path TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            is_deleted INTEGER NOT NULL DEFAULT 0,
            deleted_at TEXT,
            tags TEXT NOT NULL DEFAULT ''
        )
    """)

    # Checks whether the tags column already exists
    cursor.execute("PRAGMA table_info(resources)")
    columns = [column[1] for column in cursor.fetchall()]

    # Adds the tags column to an existing database
    if "tags" not in columns:
        cursor.execute("""
            ALTER TABLE resources
            ADD COLUMN tags TEXT NOT NULL DEFAULT ''
        """)

    connection.commit()        # Saves the table creation
    connection.close()         # Closes the database connection

def create_reminders_table():
    """Creates the table used to store study-resource reminders."""

    connection = sqlite3.connect(DATABASE_PATH)  # Connects to the database
    cursor = connection.cursor()  # Creates a cursor to run SQL commands

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id INTEGER NOT NULL,
            reminder_date TEXT NOT NULL,
            reminder_message TEXT NOT NULL,
            is_completed INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (resource_id) REFERENCES resources(id)
        )
    """)

    connection.commit()  # Saves the table creation
    connection.close()  # Closes the database connection


def move_to_trash(resource_id):
    """Moves a resource as deleted without removing it permanently."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE resources
        SET is_deleted = 1, deleted_at = ?
        WHERE id = ?
    """, (datetime.now().strftime("%Y-%m-%d %H:%M"), resource_id))

    connection.commit()
    connection.close()


def restore_resource(resource_id):
    """Restores a resource from the trash."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE resources
        SET is_deleted = 0, deleted_at = NULL
        WHERE id = ?
    """, (resource_id,))

    connection.commit()
    connection.close()


def clear_resource(resource_id):
    """Permanently deletes a resource and its uploaded file."""

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT file_path FROM resources WHERE id = ?",
            (resource_id,)
        )

        result = cursor.fetchone()

        if result:
            file_path = Path(result[0])

            # Deletes the physical file if it still exists
            if file_path.exists():
                file_path.unlink()

            # Deletes the database record
            cursor.execute(
                "DELETE FROM resources WHERE id = ?",
                (resource_id,)
            )

        connection.commit()

    except (OSError, sqlite3.Error) as error:
        connection.rollback()
        messagebox.showerror(
            "Delete Failed",
            f"Could not permanently delete this resource.\n{error}"
        )

    finally:
        connection.close()


# Stores the Trash table window
trash_table = None


def load_trash():
    """Loads deleted resources into the Trash table."""

    if trash_table is None or not trash_table.winfo_exists():
        return

    # Clears the old records
    for item in trash_table.get_children():
        trash_table.delete(item)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, subject, resource_type, title, deleted_at
        FROM resources
        WHERE is_deleted = 1
        ORDER BY id DESC
    """)

    resources = cursor.fetchall()
    connection.close()

    # Displays deleted resources
    for resource in resources:
        trash_table.insert(
            "",
            "end",
            iid=resource[0],
            values=resource[1:]
        )


def delete_selected_resource():
    """Moves the selected resource into the Trash."""

    selected = resources_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a resource first."
        )
        return

    resource_id = int(selected[0])

    confirm = messagebox.askyesno(
        "Move to Trash",
        "Are you sure you want to move this resource to Trash?"
    )

    if confirm:
        move_to_trash(resource_id)
        load_resources()
        load_trash()


def restore_selected_resource():
    """Restores the selected resource from Trash."""

    selected = trash_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a resource to restore."
        )
        return

    resource_id = int(selected[0])

    restore_resource(resource_id)

    load_trash()
    load_resources()

    messagebox.showinfo(
        "Restored",
        "Resource restored successfully."
    )


def permanently_delete_selected():
    """Permanently deletes the selected resource."""

    selected = trash_table.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select a resource first."
        )
        return

    resource_id = int(selected[0])

    confirm = messagebox.askyesno(
        "Permanently Delete",
        "This will permanently delete the file. Continue?"
    )

    if confirm:
        clear_resource(resource_id)
        load_trash()

        messagebox.showinfo(
            "Deleted",
            "Resource permanently deleted."
        )



def show_trash():
    """Opens the Trash window and hides the main SRO window."""

    global trash_table

    # Hides the main SRO window
    root.withdraw()

    trash_window = tk.Toplevel(root)
    trash_window.title("EduTrack - Recycle Bin")
    trash_window.geometry("750x450")

    # Restores SRO when Recycle Bin is closed
    def close_trash():
        trash_window.destroy()
        root.deiconify()

    trash_window.protocol("WM_DELETE_WINDOW", close_trash)

    main_frame = ttk.Frame(trash_window, padding=20)
    main_frame.pack(fill="both", expand=True)

    ttk.Label(
        main_frame,
        text="Recycle Bin",
        font=("Arial", 18, "bold")
    ).pack(anchor="w", pady=(0, 15))

    columns = ("subject", "type", "title", "deleted")

    trash_table = ttk.Treeview(
        main_frame,
        columns=columns,
        show="headings",
        selectmode="browse"
    )

    headings = {
        "subject": "Subject",
        "type": "Type",
        "title": "Title",
        "deleted": "Deleted At"
    }

    for column, heading in headings.items():
        trash_table.heading(column, text=heading)

    trash_table.column("subject", width=120)
    trash_table.column("type", width=130)
    trash_table.column("title", width=220)
    trash_table.column("deleted", width=140)

    trash_table.pack(
        fill="both",
        expand=True,
        pady=(0, 15)
    )

    button_frame = ttk.Frame(main_frame)
    button_frame.pack(fill="x")

    ttk.Button(
        button_frame,
        text="Restore Resource",
        command=restore_selected_resource
    ).pack(side="left", padx=5)

    ttk.Button(
        button_frame,
        text="Permanently Delete",
        command=permanently_delete_selected
    ).pack(side="left", padx=5)

    load_trash()



create_database()  # Creates the database table when this file runs
create_reminders_table()  # Creates the reminders table when the application starts


root = tk.Tk()                                          # Creates the main application window
root.title("EduTrack - Study Resources Organizer")      # Sets the window title
root.geometry("800x620")                                # Sets the starting window size
theme_manager.register_window(root)
theme_manager.apply_global_theme(root)
theme_manager.start_auto_refresh(root)
print("Current theme:", theme_manager.mode)
print("Config file:", theme_manager.config_file)
subject_var = tk.StringVar()                            # Stores the subject entered by the user
resource_type_var = tk.StringVar(value="Notes")         # Stores the selected resource type
title_var = tk.StringVar()                              # Stores the resource title
selected_file_var = tk.StringVar()                      # Stores the path of the selected file
tags_var = tk.StringVar()                               # Stores the tags entered by the user

# Stores the search filters
search_subject_var = tk.StringVar()
search_type_var = tk.StringVar(value="All")

main_frame = ttk.Frame(root, padding=20)                # Creates the main content area
main_frame.pack(fill="both", expand=True)

ttk.Label(
    main_frame,
    text="Study Resources Organizer",
    font=("Arial", 18, "bold")
).pack(anchor="w", pady=(0, 15))

form_frame = ttk.LabelFrame(
    main_frame,
    text="Upload Study Resource",
    padding=15
)
form_frame.pack(fill="x")

ttk.Label(form_frame, text="Subject:").grid(row=0, column=0, sticky="w", pady=6)
ttk.Entry(form_frame, textvariable=subject_var, width=45).grid(
    row=0, column=1, sticky="ew", padx=(10, 0), pady=6
)

ttk.Label(form_frame, text="Resource Type:").grid(row=1, column=0, sticky="w", pady=6)
ttk.Combobox(
    form_frame,
    textvariable=resource_type_var,
    values=["Notes", "Slides", "Past Year Questions"],
    state="readonly",
    width=42
).grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=6)

ttk.Label(form_frame, text="Title:").grid(row=2, column=0, sticky="w", pady=6)
ttk.Entry(form_frame, textvariable=title_var, width=45).grid(
    row=2, column=1, sticky="ew", padx=(10, 0), pady=6
)

ttk.Label(form_frame, text="File:").grid(row=3, column=0, sticky="w", pady=6)
ttk.Entry(
    form_frame,
    textvariable=selected_file_var,
    state="readonly",
    width=35
).grid(row=3, column=1, sticky="ew", padx=(10, 8), pady=6)

# Tags
ttk.Label(form_frame, text="Tags:").grid(
    row=4, column=0, sticky="w", pady=6
)

ttk.Entry(
    form_frame,
    textvariable=tags_var,
    width=45
).grid(
    row=4, column=1, sticky="ew", padx=(10, 0), pady=6
)

ttk.Button(
    form_frame,
    text="Choose File",
    command=choose_file
).grid(row=3, column=2, pady=6)

ttk.Button(
    form_frame,
    text="Upload Resource",
    command=upload_resource            # Runs the upload function when clicked
).grid(row=5, column=2, sticky="e", pady=(10, 0))

form_frame.columnconfigure(1, weight=1)  # Lets input fields expand with the window

# Resource management buttons
action_frame = ttk.Frame(main_frame)
action_frame.pack(fill="x", pady=10)

ttk.Button(
    action_frame,
    text="Edit Resource",
    command=edit_selected_resource,
    width=20
).pack(side="left", padx=5)

ttk.Button(
    action_frame,
    text="Move to Trash",
    command=delete_selected_resource,
    width=20
).pack(side="left", padx=5)

ttk.Button(
    action_frame,
    text="View Recycle Bin",
    command=show_trash,
    width=20
).pack(side="left", padx=5)


list_frame = ttk.LabelFrame(
    main_frame,
    text="Uploaded Resources",
    padding=15
)
list_frame.pack(fill="both", expand=True, pady=(20, 0))


# Search section
search_frame = ttk.Frame(list_frame)
search_frame.pack(fill="x", pady=(0, 10))

# Subject Search
ttk.Label(search_frame, text="Subject:").pack(side="left", padx=(0, 5))

ttk.Entry(
    search_frame,
    textvariable=search_subject_var,
    width=18
).pack(side="left", padx=(0, 10))

# Type Search
ttk.Label(search_frame, text="Type:").pack(side="left", padx=(0, 5))

ttk.Combobox(
    search_frame,
    textvariable=search_type_var,
    values=["All", "Notes", "Slides", "Past Year Questions"],
    state="readonly",
    width=20
).pack(side="left", padx=(0, 10))

# Search Button
ttk.Button(
    search_frame,
    text="Search",
    command=load_resources
).pack(side="left", padx=5)

# Clear Button
ttk.Button(
    search_frame,
    text="Clear",
    command=lambda: (
        search_subject_var.set(""),
        search_type_var.set("All"),
        load_resources()
    )
).pack(side="left", padx=5)



columns = ("subject", "type", "title","tags", "uploaded")  # Defines table columns

resources_table = ttk.Treeview(
    list_frame,
    columns=columns,
    show="headings",
    selectmode="browse"
)

resources_table.heading("subject", text="Subject")
resources_table.heading("type", text="Type")
resources_table.heading("title", text="Title")
resources_table.heading("tags", text="Tags")
resources_table.heading("uploaded", text="Uploaded At")

resources_table.column("subject", width=90)
resources_table.column("type", width=100)
resources_table.column("title", width=150)
resources_table.column("tags", width=140)
resources_table.column("uploaded", width=120)

scrollbar = ttk.Scrollbar(
    list_frame,
    orient="vertical",
    command=resources_table.yview
)
resources_table.configure(yscrollcommand=scrollbar.set)

resources_table.pack(side="left", fill="both", expand=True)
resources_table.bind("<Double-1>", open_resource)
scrollbar.pack(side="right", fill="y")


load_resources()  # Loads existing resources when the application starts
root.mainloop()   # Keeps the window open and listens for user actions