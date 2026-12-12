import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
import os
import calendar
import datetime
import date, datetime

DB_FILE = os.path.join(os.path.dirname(__file__), "edutrack.db")

curruent_date = date.today()
current_year = curruent_date.year
current_month = curruent_date.month

#Connect to database
def connect_db():
    conn = sqlite3.connect(DB_FILE)

    #Create subjects table if it does not exist
    conn.execute('''
        CREATE TABLE IF NOT EXISTS planner_subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            study_hours REAL NOT NULL
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS planner_calender_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            study_day TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL
        )
    ''')

    conn.commit()
    return conn


#Add a new subject
def add_subject():
    subject_name = subject_entry.get().strip() #Get subject name

    if not subject_name:
        messagebox.showerror("Error", "Subject name cannot be empty.")
        return

    try:
        study_hours = float(hours_entry.get()) #Get study hours

        if study_hours <= 0:
            messagebox.showerror("Error", "Study hours cannot be zero.")
            return

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number.")
        return

    #Connect to the database
    conn = connect_db()

    #Insert subject into the database
    conn.execute("""
        INSERT INTO planner_subjects (subject_name, study_hours)
        VALUES (?, ?)
    """, (subject_name, study_hours)
    )
    
    conn.commit()  # Commit the changes
    conn.close()  # Close the connection

    subject_entry.delete(0, tk.END)  # Clear the subject entry field
    hours_entry.delete(0, tk.END)  # Clear the hours entry field

    messagebox.showinfo("Success", f"{subject_name} added successfully!")


#View subject
def view_subjects():

    #Connect to database
    conn = connect_db()

    #Retrive saved subjects from database
    cursor = conn.execute("""
        SELECT subject_name, study_hours FROM planner_subjects
    """)

    subjects = cursor.fetchall()
    conn.close()

    output.delete(1.0, tk.END)  # Clear previous output
    output.insert(tk.END, "==== Your Subjects ====\n\n")

    if not subjects:
        output.insert(tk.END, "No subjects found.")
        return

    #Display subjects and study hours
    for index, subject in enumerate(subjects, start=1):
        output.insert(
            tk.END, f"{index}. {subject[0]} - {subject[1]} hours\n"
            )




#View timetable
def view_timetable():
    conn = connect_db()

    #Retrieve timetable from database
    cursor = conn.execute(
        "SELECT subject_name, day, time FROM planner_timetable"
    )

    timetable = cursor.fetchall()
    conn.close()

    output.delete(1.0, tk.END)  # Clear previous output
    output.insert(tk.END, "==== Your Timetable ====\n\n")

    if not timetable:
        output.insert(tk.END, "No timetable found.")
        return

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    #Display timetable
    for day in days:
        output.insert(tk.END, f"{day}\n")

        for subject, timetable_day, time in timetable:
            if timetable_day == day:
                output.insert(tk.END, f"  {time} - {subject}\n")

        output.insert(tk.END, "\n")

#UI
window = tk.Tk()
window.title("Study Planner")
window.geometry("400x550")

tk.Label(window, text="Study Planner", font=("Helvetica", 16)).pack(pady=10)

tk.Label(window, text="Subject Name:").pack()
subject_entry = tk.Entry(window)
subject_entry.pack()

tk.Label(window, text="Study Hours:").pack()
hours_entry = tk.Entry(window)
hours_entry.pack()

tk.Button(window, text="Add Subject", command=add_subject).pack(pady=10)
tk.Button(window, text="View Subjects", command=view_subjects).pack(pady=10)
tk.Button(window, text="Generate Timetable", command=generate_timetable).pack(pady=10)
tk.Button(window, text="View Timetable", command=view_timetable).pack(pady=10)
output = tk.Text(window, height=10, width=40)
output.pack(pady=10)

window.mainloop()

#################Edit calander events####################