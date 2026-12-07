import sqlite3
import tkinter as tk
from tkinter import messagebox
import os

DB_FILE = os.path.join(os.path.dirname(__file__), "edutrack.db")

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
        CREATE TABLE IF NOT EXISTS planner_timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            day TEXT NOT NULL,
            time TEXT NOT NULL
        )
    ''')

    return conn


#Add a new subject to the planner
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


#Generate timetable
def generate_timetable():
    conn = connect_db()

    #Retrieve subjects and study hours from database
    cursor = conn.execute(
        "SELECT subject_name, study_hours FROM planner_subjects"
    )
    subjects = cursor.fetchall()

    if not subjects:
        conn.close()
        messagebox.showerror("Error", "No subjects found. Please add subjects first.")
        return

    #Remove previous timetable
    conn.execute("DELETE FROM planner_timetable")

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    #Available study time slots
    time_slots = ["08:00", "10:00", "14:00", "16:00", "20:00"]

    day_count = [0] * 7

    for subject_name, study_hours in subjects:

        remaining_hours = study_hours

        while remaining_hours > 0:
            #Arrange 2 hour for each session
            duration = min(remaining_hours, 2)

            #Find the day with the fewest study sessions
            day_index = day_count.index(min(day_count))

            #Select an available time slot
            slot_index = day_count[day_index]

            if slot_index >= len(time_slots):
                conn.rollback()
                conn.close()
                messagebox.showerror("Error", f"Not enough time slots available for {subject_name}.")
                return

            day = days[day_index]
            start_time = time_slots[slot_index]

            start_hour, start_minute = map(int, start_time.split(":"))
            end_minute = (start_hour * 60 + start_minute + int(duration * 60))
            end_hour = end_minute // 60
            end_minute = end_minute % 60

            end_time = f"{end_hour:02d}:{end_minute:02d}"
            session_time = f"{start_time} - {end_time}"

            conn.execute("""
                INSERT INTO planner_timetable
                (subject_name, day, time)
                VALUES (?, ?, ?)
            """, (subject_name, day, session_time))

            day_count[day_index] += 1
            remaining_hours -= duration

    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Timetable generated successfully!")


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

            


##Test
#if __name__ == "__main__":

    #while True:
        #print("\n===== Study Planner =====")
        #print("1. Add Subject")
        #print("2. View Subjects")
        #print("3. Exit")

        #choice = input("Enter your choice: ") #Get user input

        #if choice == "1":
            #add_subject()
        #elif choice == "2":
            #view_subjects()
        #elif choice == "3":
            #print("Exiting the planner. Goodbye!")
            #break
        #else:
            #print("Invalid choice. Please try again.")
