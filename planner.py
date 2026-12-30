import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter import font as tkfont
from tkcalendar import Calendar
from datetime import datetime, timedelta
import os
from theme import theme_manager


DB_FILE = os.path.join(os.path.dirname(__file__), "edutrack.db")

BASE_WIDTH = 650
BASE_HEIGHT = 750

ui_scale = 1.0
main_widgets = []


#Connect to database
def connect_db():
    conn = sqlite3.connect(DB_FILE)

    #Create subjects table if it does not exist
    conn.execute("""
        CREATE TABLE IF NOT EXISTS planner_calendar_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            study_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL
        )
    """)

    columns = [
        row[1] for row in conn.execute(
            "PRAGMA table_info(planner_calendar_events)"
        ).fetchall()
    ]

    if "status" not in columns:
        conn.execute("""
            ALTER TABLE planner_calendar_events
            ADD COLUMN status TEXT DEFAULT 'Pending'
        """)


    conn.commit()
    return conn


#UI scaling
def add_main_widget(widget, padx=0, pady=0):
    widget.pack(padx=padx, pady=pady)
    main_widgets.append((widget, padx, pady))

def resize_ui(event):
    global ui_scale

    if event.widget != window:
        return

    new_scale = min(
        event.width / BASE_WIDTH,
        event.height / BASE_HEIGHT
    )

    new_scale = max(0.7, min(new_scale, 1.8))

    if abs(new_scale - ui_scale) < 0.02:
        return

    ui_scale = new_scale

    #Resize fonts
    title_font.configure(size=max(10, int(16 * ui_scale)))
    normal_font.configure(size=max(8, int(10 * ui_scale)))
    heading_font.configure(size=max(8, int(12 * ui_scale)))
    calendar_font.configure(size=max(8, int(10 * ui_scale)))
    calendar_header_font.configure(size=max(9, int(11 * ui_scale)))

    # Resize calendar
    cal.configure(
        font=calendar_font,
        headerfont=calendar_header_font
    )

    # Resize timetable
    style.configure(
        "Treeview",
        font=normal_font,
        rowheight=int(25 * ui_scale)
    )

    style.configure(
        "Treeview.Heading",
        font=heading_font
    )

    for column in columns:
        timetable_table.column(
            column,
            width=int(110 * ui_scale)
        )

    # Resize spacing
    for widget, padx, pady in main_widgets:
        widget.pack_configure(
            padx=int(padx * ui_scale),
            pady=int(pady * ui_scale)
        )


#Refresh calendar events
def refresh_calendar():
    cal.calevent_remove('all')  # Remove all existing events

    conn = connect_db()
    cursor = conn.execute("""
        SELECT subject_name, study_date, start_time
        FROM planner_calendar_events
    """)
    events = cursor.fetchall()
    conn.close()

    for subject, study_date, start_time in events:
        event_date = datetime.strptime(
            study_date, "%Y-%m-%d"
            ).date()

        cal.calevent_create(
            event_date,
            f"{subject} {start_time}", "schedule")

    cal.tag_config("schedule", background="lightblue", foreground="black")


# Time dropdowns
def create_time_input(parent, label):
    tk.Label(parent, text=label, font=("Helvetica", max(8, int(10 * ui_scale)))
    ).pack()

    frame = tk.Frame(parent)
    frame.pack(pady=int(5 * ui_scale))

    width_scale = max(3, int(4 * ui_scale))

    hour = ttk.Combobox(
        frame, values=[f"{i:02d}" for i in range(1, 13)],
        width=4, state="readonly"
    )
    hour.set("12")
    hour.pack(side="left")

    tk.Label(frame, text=":").pack(side="left")

    minute1 = ttk.Combobox(
        frame, values=[str(i) for i in range(6)],
        width=2, state="readonly"
    )
    minute1.set("0")
    minute1.pack(side="left")

    minute2 = ttk.Combobox(
        frame, values=[str(i) for i in range(10)],
        width=2, state="readonly"
    )
    minute2.set("0")
    minute2.pack(side="left")

    period = ttk.Combobox(
        frame, values=["AM", "PM"],
        width=4, state="readonly"
    )
    period.set("AM")
    period.pack(side="left", padx=5)

    return hour, minute1, minute2, period
    

# Convert dropdown values to 24-hour format
def get_time(inputs):
    hour, minute1, minute2, period = inputs

    h = int(hour.get())
    minute = minute1.get() + minute2.get()

    if period.get() == "AM":
        h = 0 if h == 12 else h
    else:
        h = 12 if h == 12 else h + 12

    return f"{h:02d}:{minute}"


# Set dropdown values from database time
def set_time(inputs, time_value):
    hour, minute1, minute2, period = inputs

    time_obj = datetime.strptime(time_value, "%H:%M")

    h = time_obj.hour
    minute = time_obj.strftime("%M")

    period.set("AM" if h < 12 else "PM")

    h = h % 12
    if h == 0:
        h = 12

    hour.set(f"{h:02d}")
    minute1.set(minute[0])
    minute2.set(minute[1])




#Save event
def save_event():
    subject = subject_entry.get().strip()
    start_time = get_time(start_inputs)
    end_time = get_time(end_inputs)
    status = status_combo.get()

    if not subject or not start_time or not end_time:
        messagebox.showerror("Error", "Please enter a subject." , parent=editor)
        return

    try:
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        if end <= start:
            messagebox.showerror("Error", "End time must be after start time.", parent=editor)
            return

    except ValueError:
        messagebox.showerror("Error", "Please select a valid time.", parent=editor)
        return

    conn = connect_db()

    #Check for overlapping events
    cursor = conn.execute("""
        SELECT id FROM planner_calendar_events
        WHERE study_date = ?
        AND id != ?
        AND start_time < ?
        AND end_time > ?
    """, (
        selected_date,
        current_event_id[0] if current_event_id[0] else -1,
        end_time,
        start_time
    ))

    if cursor.fetchone():
        conn.close()
        messagebox.showerror("Error", "This time slot overlaps with another event.", parent=editor)
        return

    if current_event_id[0]:
        conn.execute("""
            UPDATE planner_calendar_events
            SET subject_name = ?,
                start_time = ?,
                end_time = ?,
                status = ?
            WHERE id = ?
        """, (
            subject, start_time, end_time, status, current_event_id[0]
        ))

    else:
        conn.execute("""
            INSERT INTO planner_calendar_events
            (subject_name, study_date, start_time, end_time, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            subject, selected_date, start_time, end_time, status
        ))

    conn.commit()
    conn.close()

    refresh_calendar()
    load_day_events()
    update_completion_tracker()
    generate_timetable()

    messagebox.showinfo("Success", "Event saved successfully.", parent=editor)

    editor.destroy()

#Load event
def load_day_events():
    event_listbox.delete(0, tk.END)

    conn = connect_db()
    cursor = conn.execute("""
        SELECT id, subject_name, start_time, end_time, status
        FROM planner_calendar_events
        WHERE study_date = ?
        ORDER BY start_time
    """, (selected_date,))

    events = cursor.fetchall()
    conn.close()

    for event in events:
        event_listbox.insert(
            tk.END,
            f"{event[1]} | {event[2]} - {event[3]} | {event[4]}"
            )

    event_ids.clear()
    event_ids.extend([event[0] for event in events])


#Select an existing schedule
def select_event(event):
    selection = event_listbox.curselection()

    if not selection:
        return

    index = selection[0]
    event_id = event_ids[index]

    conn = connect_db()
    cursor = conn.execute("""
        SELECT subject_name, start_time, end_time, status
        FROM planner_calendar_events
        WHERE id = ?
    """, (event_id,))

    event_data = cursor.fetchone()
    conn.close()

    if event_data:
        subject_entry.delete(0, tk.END)
        subject_entry.insert(0, event_data[0])

        set_time(start_inputs, event_data[1])
        set_time(end_inputs, event_data[2])

        status_combo.set(event_data[3] or "Pending")

        current_event_id[0] = event_id


#Delete event
def delete_event():
    if not current_event_id[0]:
        messagebox.showerror("Error", "No event selected to delete.", parent=editor)
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        "Delete this schedule?",
        parent=editor
    )

    if not confirm:
        return

    conn = connect_db()
    conn.execute("""
        DELETE FROM planner_calendar_events
        WHERE id = ?
    """, (current_event_id[0],))

    conn.commit()
    conn.close()

    clear_fields()
    refresh_calendar()
    load_day_events()
    update_completion_tracker()


#Clear input fields
def clear_fields():
    current_event_id[0] = None

    subject_entry.delete(0, tk.END)

    for inputs in [start_inputs, end_inputs]:
        inputs[0].set("12")
        inputs[1].set("0")
        inputs[2].set("0")
        inputs[3].set("AM")

    status_combo.set("Pending")


#Open schedule editor
def open_day_editor(event=None):
    global editor, subject_entry
    global event_listbox, event_ids, current_event_id, selected_date
    global start_inputs, end_inputs
    global status_combo

    #Prevent open multiple editor window
    if "editor" in globals() and editor.winfo_exists():
        editor.lift()
        return

    selected_date = cal.selection_get().strftime("%Y-%m-%d")
    current_event_id = [None]  # Use a list to hold the current event ID
    event_ids = []  # List to hold event IDs for the selected date

    editor = tk.Toplevel(window)
    editor.title("Manage Schedule")

    editor.geometry(f"{int(400 * ui_scale)}x{int(400 * ui_scale)}")

    editor.transient(window)

    #Theme
    theme_manager.register_window(editor)
    theme_manager.apply_global_theme(editor)

    editor_font_size = max(8, int(10 * ui_scale))
    editor_heading_size = max(9, int(12 * ui_scale))

    tk.Label(
        editor,
        text=f"Date: {selected_date}",
        font=heading_font
        ).pack(pady=5)

    tk.Label(editor, text="Subject:", font=normal_font).pack(pady=5)

    subject_entry = tk.Entry(
        editor,
        width=30,
        font=normal_font)
    subject_entry.pack(pady=5)

    start_inputs = create_time_input(editor, "Start Time:")
    end_inputs = create_time_input(editor, "End Time:")

    #Status dropdown
    tk.Label(
        editor, text="Status:",
        font=normal_font).pack(pady=5)

    status_combo = ttk.Combobox(
        editor,
        values=["Pending", "In Progress", "Completed"],
        state="readonly",
        width=15)

    status_combo.set("Pending")
    status_combo.pack(pady=5)
    

    tk.Button(
        editor,
        text="Save Event", command=save_event).pack(pady=10)

    tk.Label(
        editor,
        text="Scheduled on this date:",
        font=heading_font
        ).pack(pady=5)

    event_listbox = tk.Listbox(
        editor,
        width=42, height=6,
        font=normal_font)
    event_listbox.pack(pady=5)
    event_listbox.bind("<<ListboxSelect>>", select_event)

    tk.Button(
        editor,
        text="Delete Selected Schedule", command=delete_event,
        font=("Helvetica", editor_font_size)).pack(pady=8)

    load_day_events()  # Load events for the selected date when editor opens



#Completion trackerr
def update_completion_tracker():
    conn = connect_db()

    cursor = conn.execute("""
        SELECT
            COUNT(*),
            SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END)
        FROM planner_calendar_events
    """)

    total, completed, pending = cursor.fetchone()
    conn.close()

    total = total or 0
    completed = completed or 0
    pending = pending or 0

    percentage = (
        (completed / total) * 100 if total > 0 else 0)

    completion_label.config(
        text=(
            f"Total Tasks: {total}    "
            f"Completed: {completed}   " 
            f"Pending: {pending}"
        )
    )

    progress_label.config(
        text=f"Completion Progress: {percentage:.1f}%"
    )

    progress_bar["value"] = percentage



#Generate timetable
def generate_timetable():
    selected = cal.selection_get()

    week_start = selected - timedelta(days=selected.weekday())
    week_end = week_start + timedelta(days=6)

    conn = connect_db()
    cursor = conn.execute("""
        SELECT id, subject_name, study_date, start_time, end_time, status
        FROM planner_calendar_events
        WHERE study_date BETWEEN ? AND ?
        ORDER BY study_date, start_time
    """, (
        week_start.strftime("%Y-%m-%d"),
        week_end.strftime("%Y-%m-%d")
    ))

    events = cursor.fetchall()
    conn.close()

    #Clear previous timetable
    for item in timetable_table.get_children():
        timetable_table.delete(item)

    #Show 7 days
    for index in range(7):
        current_date = week_start + timedelta(days=index)
        date_text = current_date.strftime("%d/%m/%Y")
        day = current_date.strftime("%A")
        date_key = current_date.strftime("%Y-%m-%d")

        day_events = [
            event for event in events if event[2] == date_key
        ]

        for event_id, subject, study_date, start, end, status in day_events:
            timetable_table.insert(
                "", tk.END,
                iid=str(event_id),
                values=(day, date_text, subject, start, end)
            )


#Edit schedule frm timetable
def edit_timetable_event(event):
    selected_item = timetable_table.selection()

    if not selected_item:
        return

    #Get event ID
    event_id = int(selected_item[0])

    #Get selected date
    values = timetable_table.item(selected_item[0], "values")
    selected_date_obj = datetime.strptime(
        values[1], "%d/%m/%Y"
    ).date()

    #Select same date on calendar
    cal.selection_set(selected_date_obj)

    #Open schedule editor
    open_day_editor()

    #Select matching schedule
    if event_id in event_ids:
        index = event_ids.index(event_id)
        event_listbox.selection_set(index)
        select_event(None)


ui_scale = 1.0
main_widgets = []

def add_main_widget(widget, padx=0, pady=0):
    widget.pack(padx=padx, pady=pady)
    main_widgets.append((widget, padx, pady))



#UI
window = tk.Tk()
window.title("Study Planner")
window.geometry("650x750")
window.minsize(455, 525)

theme_manager.register_window(window)
theme_manager.apply_global_theme(window)
theme_manager.start_auto_refresh(window)

#Fonts
title_font = tkfont.Font(
    family="Helvetica",
    size=16
)

normal_font = tkfont.Font(
    family="Helvetica",
    size=10
)

heading_font = tkfont.Font(
    family="Arial",
    size=12,
    weight="bold"
)

calendar_font = tkfont.Font(
    family="Helvetica",
    size=10
)

calendar_header_font = tkfont.Font(
    family="Helvetica",
    size=11
)

#Style
style = ttk.Style(window)

style.configure(
    "Treeview",
    font=normal_font,
    rowheight=25
)

style.configure(
    "Treeview.Heading",
    font=heading_font
)

#Main title
title_label = tk.Label(window, text="Study Planner", font=title_font)
add_main_widget(title_label, pady=10)


#Completion Tracker
completion_title = tk.Label(
    window, text="Study Completion Tracker",
    font=heading_font
)
add_main_widget(completion_title, pady=5)

completion_label = tk.Label(
    window, text="Total Tasks: 0    Completed: 0    Pending: 0",
    font=normal_font
)
add_main_widget(completion_label, pady=5)

progress_label = tk.Label(
    window, text="Completion Progress: 0%",
    font=normal_font
)
add_main_widget(progress_label, pady=5)

progress_bar = ttk.Progressbar(
    window,
    orient="horizontal",
    length=300,
    mode="determinate",
    maximum=100
)
add_main_widget(progress_bar, pady=5)


#INstruction
instruction_label = tk.Label(
    window, text="Select a date to add or manage your schedule.",
    font=normal_font)
add_main_widget(instruction_label, pady=5)

#Calendar
def bind_calendar_double_click(widget):
    widget.bind(
        "<Double-1>",
        lambda event: window.after_idle(open_day_editor),
        add="+"
    )

    for child in widget.winfo_children():
        bind_calendar_double_click(child)

cal = Calendar(window, selectmode="day", date_pattern="yyyy-mm-dd",
    font=calendar_font,
    headerfont=calendar_header_font)
add_main_widget(cal, pady=10)

bind_calendar_double_click(cal)




#Generate button
generate_button = tk.Button(
    window, text="Generate Timetable",
    command=generate_timetable, width=25,
    font=normal_font)
add_main_widget(generate_button, pady=10)

#Timetable Table
timetable_title = tk.Label(
    window,
    text="Weekly Timetable",
    font=heading_font)
add_main_widget(timetable_title, pady=5)

#Timetable table
columns = ("Day", "Date", "Subject", "Start Time", "End Time")

timetable_table = ttk.Treeview(window, columns=columns, show="headings", height=12)

for column in columns:
    timetable_table.heading(column, text=column)
    timetable_table.column(column, width=110, anchor="center")

add_main_widget(timetable_table, pady=10)

timetable_table.bind("<Double-1>", edit_timetable_event)

#initialize database and calendar
connect_db().close()
refresh_calendar()
update_completion_tracker()

#Resize event
window.bind("<Configure>", resize_ui)

window.mainloop()

##nothing

