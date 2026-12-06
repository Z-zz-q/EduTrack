import sqlite3
import tkinter as tk
import os

DB_FILE = "edutrack.db"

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

    create_timetable_table(conn)

    return conn

def create_timetable_table(conn):

    conn.execute('''
        CREATE TABLE IF NOT EXISTS planner_timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            time TEXT NOT NULL,
            FOREIGN KEY (subject_id) REFERENCES planner_subjects (id)
        )
    ''')



#Add a new subject to the planner
def add_subject():

    #Get subject name
    subject_name = input("Enter the subject name: ").strip()
    if not subject_name:
        print("Subject name cannot be empty.")
        return

    try:
        #Get study hours
        study_hours = float(input("Enter study hours: "))
        if study_hours <= 0:
            print("Study hours cannot be zero.")
            return
    except ValueError:
        print("Please enter a valid number.")
        return

    #Connect to the database
    conn = connect_db()

    #Insert subject into the database
    conn.execute(
        """
        INSERT INTO planner_subjects (subject_name, study_hours)
        VALUES (?, ?)
        """,
        (subject_name, study_hours)
    )
    
    conn.commit()  # Commit the changes
    conn.close()  # Close the connection

    print(f"{subject_name} added successfully!")



def view_subjects():

    #Connect to database
    conn = connect_db()

    #Retrive saved subjects from database
    cursor = conn.execute(
        "SELECT subject_name, study_hours FROM planner_subjects"
        )

    subjects = cursor.fetchall()
    conn.close()

    if not subjects:
        print("No subjects found.")
        return

    print("\n==== Your Subjects ====")

    #Display subjects and study hours
    for index, subject in enumerate(subjects, start=1):
        print(f"{index}. {subject[0]} - {subject[1]} hours")


#Generate timetable
def generate_timetable():
    conn = connect_db()

    #Retrieve subjects and study hours from database
    cursor = conn.execute(
        "SELECT subject_name, study_hours FROM planner_subjects"
    )
    subjects = cursor.fetchall()

    if not subjects:
        print("No subjects found. Please add subjects first.")
        conn.close()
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
            day = days[day_index]

            #Select an available time slot
            slot_index = day_count[day_index]

            if slot_index >= len(time_slots):
                print("Not enough available time slots.")
                conn.close()
                return

            start_time = time_slots[slot_index]

            start_hour, start_minute = map(int, start_time.split(":"))
            end_minute = (start_hour * 60 + start_minute + int(duration * 60))
            end_hour = end_minute // 60
            end_minute = end_minute % 60

            end_time = f"{end_hour:02d}:{end_minute:02d}"

            conn.execute("""
                INSERT INTO planner_timetable
                (subject_id, day, time)
                VALUES (?, ?, ?, ?)
            """, (subject_name, day, start_time, end_time))

            day_count[day_index] += 1
            remaining_hours -= duration

        conn.commit()
        conn.close()

        print("Timetable generated successfully!")



#UI
window = tk.Tk()
window.title("Study Planner")
window.geometry("350x400")

tk.Label(window, text="Subject Name:").pack()
subject_entry = tk.Entry(window)
subject_entry.pack()

tk.Label(window, text="Study Hours:").pack()
hours_entry = tk.Entry(window)
hours_entry.pack()

tk.Button(window, text="Add Subject").pack()
tk.Button(window, text="View Subjects").pack()

tk.Button(window, text="Generate Timetable").pack()

window.mainloop()


#Main
if __name__ == "__main__":
    create_ui()
                    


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
