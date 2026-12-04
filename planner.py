import sqlite3

DB_FILE = "edutrack.db"

#Connect to database
def connect_db():
    conn = sqlite3.connect(DB_FILE)

    #Create subjects table if it does not exist
    conn.execute('''
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_name TEXT NOT NULL,
            study_hours REAL NOT NULL
        )
    ''')

    return conn


#Save data to the JSON file
def save_data(data):
    with open(Data_File, "w") as file:
        json.dump(data, file, indent=4)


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
        INSERT INTO subjects (subject_name, study_hours)
        VALUES (?, ?)
        """,
        (subject_name, study_hours)
    )
    
    conn.commit()  # Commit the changes
    conn.close()  # Close the connection

    print(f"{subject_name} added successfully!")



def view_subjects():
    #Load saved subjects
    data = load_data()

    if not data["subjects"]:
        print("No subjects found.")
        return

    print("\n===== Your Subjects =====")

    #Display subjects with their study hours
    for index, subject in enumerate(data["subjects"], start=1):
        print(
            f"{index}. {subject['subject_name']} "
            f"- {subject['study_hours']} hours"
            )

#Test
if __name__ == "__main__":

    while True:
        print("\n===== Study Planner =====")
        print("1. Add Subject")
        print("2. View Subjects")
        print("3. Exit")

        choice = input("Enter your choice: ") #Get user input

        if choice == "1":
            add_subject()
        elif choice == "2":
            view_subjects()
        elif choice == "3":
            print("Exiting the planner. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")
