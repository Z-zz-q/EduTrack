import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import Calendar
from datetime import datetime, timedelta
import os
from theme import theme_manager


DB_FILE = os.path.join(os.path.dirname(__file__), "edutrack.db")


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

    conn.commit()
    return conn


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


# Create time dropdowns
def create_time_input(parent, label):
    tk.Label(parent, text=label).pack()

    frame = tk.Frame(parent)
    frame.pack(pady=5)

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



#Save schedule
def save_event():
    subject = subject_entry.get().strip()
    start_time = get_time(start_inputs)
    end_time = get_time(end_inputs)

    if not subject or not start_time or not end_time:
        messagebox.showerror("Error", "Please fill in all fields." , parent=editor)
        return

    try:
        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        if end <= start:
            messagebox.showerror("Error", "End time must be after start time.", parent=editor)
            return

    except ValueError:
        messagebox.showerror("Error", "Please enter valid time in HH:MM format.", parent=editor)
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
                end_time = ?
            WHERE id = ?
        """, (
            subject, start_time, end_time, current_event_id[0]
        ))

    else:
        conn.execute("""
            INSERT INTO planner_calendar_events
            (subject_name, study_date, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (
            subject, selected_date, start_time, end_time
        ))

    conn.commit()
    conn.close()

    refresh_calendar()
    load_day_events()

    messagebox.showinfo("Success", "Event saved successfully.", parent=editor)

    clear_fields()

#Load schedule for selected date
def load_day_events():
    event_listbox.delete(0, tk.END)

    conn = connect_db()
    cursor = conn.execute("""
        SELECT id, subject_name, start_time, end_time
        FROM planner_calendar_events
        WHERE study_date = ?
        ORDER BY start_time
    """, (selected_date,))

    events = cursor.fetchall()
    conn.close()

    for event in events:
        event_listbox.insert(
            tk.END,
            f"{event[1]} | {event[2]} - {event[3]}"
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
        SELECT subject_name, start_time, end_time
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

        current_event_id[0] = event_id


#Delete schedule
def delete_event():
    if not current_event_id[0]:
        messagebox.showerror("Error", "No event selected to delete.", parent=editor)
        return

    if not messagebox.askyesno("Confirm Delete", "Delete this schedule?", parent=editor):
        return

    conn = connect_db()
    conn.execute("""
        DELETE FROM planner_calendar_events
        WHERE id = ?
    """, (current_event_id[0],))
    conn.commit()
    conn.close()

    current_event_id[0] = None

    clear_fields()
    refresh_calendar()
    load_day_events()


#Clear input fields
def clear_fields():
    current_event_id[0] = None

    subject_entry.delete(0, tk.END)
    for inputs in [start_inputs, end_inputs]:
        inputs[0].set("12")
        inputs[1].set("0")
        inputs[2].set("0")
        inputs[3].set("AM")


#Open schedule editor
def open_day_editor(event=None):
    global editor, subject_entry, start_entry, end_entry
    global event_listbox, event_ids, current_event_id, selected_date
    global start_inputs, end_inputs

    selected_date = cal.selection_get().strftime("%Y-%m-%d")
    current_event_id = [None]  # Use a list to hold the current event ID
    event_ids = []  # List to hold event IDs for the selected date

    editor = tk.Toplevel(window)
    editor.title("Manage Schedule")
    editor.geometry("400x400")
    theme_manager.register_window(editor)
    theme_manager.apply_global_theme(editor)
    tk.Label(
        editor,
        text=f"Date: {selected_date}",
        font=("Helvetica", 12, "bold")
        ).pack(pady=5)

    tk.Label(editor, text="Subject:").pack()
    subject_entry = tk.Entry(editor, width=30)
    subject_entry.pack(pady=5)

    global start_inputs, end_inputs

    start_inputs = create_time_input(editor, "Start Time:")
    end_inputs = create_time_input(editor, "End Time:")

    tk.Button(
        editor,
        text="Save Event", command=save_event).pack(pady=10)

    tk.Label(
        editor,
        text="Scheduled on this date:",
        font=("Helvetica", 12, "bold")
        ).pack(pady=5)

    event_listbox = tk.Listbox(editor, width=42, height=6)
    event_listbox.pack(pady=5)
    event_listbox.bind("<<ListboxSelect>>", select_event)

    tk.Button(
        editor,
        text="Delete Selected Schedule", command=delete_event).pack(pady=8)

    load_day_events()  # Load events for the selected date when editor opens


#Generate timetable
def generate_timetable():
    selected = cal.selection_get()

    week_start = selected - timedelta(days=selected.weekday())
    week_end = week_start + timedelta(days=6)

    conn = connect_db()
    cursor = conn.execute("""
        SELECT subject_name, study_date, start_time, end_time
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
            event for event in events if event[1] == date_key
        ]

        if not day_events:
            timetable_table.insert(
                "",
                tk.END,
                values=(day, date_text, "No Schedule", "-", "-")
            )

        else:
            for subject, study_date, start, end in day_events:
                timetable_table.insert(
                    "",
                    tk.END,
                    values=(day, date_text, subject, start, end)
                )





#UI
window = tk.Tk()
window.title("Study Planner")
window.geometry("650x750")

theme_manager.register_window(window)
theme_manager.apply_global_theme(window)
theme_manager.start_auto_refresh(window)

tk.Label(window, text="Study Planner", font=("Helvetica", 16)).pack(pady=10)

tk.Label(window, text="Select a date to add or manage your schedule.").pack(pady=5)

cal = Calendar(window, selectmode="day", date_pattern="yyyy-mm-dd")
cal.pack(pady=10)

cal.bind("<<CalendarSelected>>", open_day_editor)

tk.Button(
    window, text="Generate Timetable",
    command=generate_timetable, width=25).pack(pady=10)


#Timetable Table
tk.Label(window, text="Weekly Timetable", font=("Arial", 12, "bold")).pack(pady=5)

columns = ("Day", "Date", "Subject", "Start Time", "End Time")

timetable_table = ttk.Treeview(window, columns=columns, show="headings", height=12)

for column in columns:
    timetable_table.heading(column, text=column)
    timetable_table.column(column, width=110, anchor="center")

timetable_table.pack(pady=10)

connect_db().close()
refresh_calendar()
window.mainloop()

###change time to drop down list and 24hr to am and pm

