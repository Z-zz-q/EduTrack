import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from menu import show_main_menu

DB_NAME = "edutrack.db"


GRADE_POINT = {
    "A+": 4.00,
    "A": 4.00,
    "A-": 3.67,
    "B+": 3.33,
    "B": 3.00,
    "B-": 2.67,
    "C+": 2.33,
    "C": 2.00,
    "C-": 1.67,
    "D+": 1.33,
    "D": 1.00,
    "F": 0.00
}

GRADES = list(GRADE_POINT.keys())


def init_grade_table():
    
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            subject TEXT NOT NULL,
            credit_hour INTEGER NOT NULL,
            grade TEXT NOT NULL,
            semester TEXT DEFAULT 'Current'
        )
    """)

    conn.commit()
    conn.close()


class CGPAPage:
    def __init__(self, root, username):
        self.root = root
        self.username = username

        init_grade_table()

        self.root.title("GPA / CGPA Calculator")
        self.root.geometry("820x620")

        # ===== Title =====
        title = tk.Label(
            root,
            text="GPA & CGPA Calculator",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=10)

        sub_title = tk.Label(
            root,
            text=f"Logged in as: {username}",
            font=("Arial", 10)
        )
        sub_title.pack()

        # ===== Table area =====
        table_frame = tk.Frame(root)
        table_frame.pack(padx=20, pady=15, fill="x")

        columns = ("subject", "credit", "grade", "point", "action")

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=8
        )

        self.tree.heading("subject", text="Subject")
        self.tree.heading("credit", text="Credit Hour")
        self.tree.heading("grade", text="Grade")
        self.tree.heading("point", text="Grade Point")
        self.tree.heading("action", text="Action")

        self.tree.column("subject", width=260)
        self.tree.column("credit", width=110, anchor="center")
        self.tree.column("grade", width=90, anchor="center")
        self.tree.column("point", width=110, anchor="center")
        self.tree.column("action", width=90, anchor="center")

        self.tree.pack(fill="x")

        # Delete button
        delete_btn = tk.Button(
            table_frame,
            text="Delete Selected",
            command=self.delete_subject
        )
        delete_btn.pack(anchor="e", pady=5)

        # ===== Add new subject box  =====
        add_frame = tk.LabelFrame(
            root,
            text="Add New Subject",
            font=("Arial", 11, "bold"),
            padx=10,
            pady=10
        )
        add_frame.pack(padx=20, fill="x")

        tk.Label(add_frame, text="Subject Name:").grid(
            row=0, column=0, padx=5, pady=5
        )
        self.entry_subject = tk.Entry(add_frame, width=25)
        self.entry_subject.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(add_frame, text="Credit Hour:").grid(
            row=0, column=2, padx=5, pady=5
        )
        self.entry_credit = tk.Entry(add_frame, width=10)
        self.entry_credit.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(add_frame, text="Grade:").grid(
            row=0, column=4, padx=5, pady=5
        )
        self.combo_grade = ttk.Combobox(
            add_frame,
            values=GRADES,
            width=6,
            state="readonly"
        )
        self.combo_grade.current(0)
        self.combo_grade.grid(row=0, column=5, padx=5, pady=5)

        add_btn = tk.Button(
            add_frame,
            text="Add Subject",
            command=self.add_subject
        )
        add_btn.grid(row=0, column=6, padx=10, pady=5)

        # ===== Result area =====
        result_frame = tk.LabelFrame(
            root,
            text="Result",
            font=("Arial", 11, "bold"),
            padx=10,
            pady=10
        )
        result_frame.pack(padx=20, pady=15, fill="x")

        self.label_total_credit = tk.Label(
            result_frame,
            text="Total Credit Hours: 0"
        )
        self.label_total_credit.pack(anchor="w")

        self.label_total_point = tk.Label(
            result_frame,
            text="Total Grade Points: 0.00"
        )
        self.label_total_point.pack(anchor="w")

        self.label_gpa = tk.Label(
            result_frame,
            text="Current GPA / CGPA: 0.00",
            font=("Arial", 13, "bold")
        )
        self.label_gpa.pack(anchor="w", pady=5)

        # Load data
        self.load_subjects()

    def add_subject(self):
        subject = self.entry_subject.get().strip()
        credit_text = self.entry_credit.get().strip()
        grade = self.combo_grade.get()

        # Validation
        if not subject:
            messagebox.showwarning("Error", "Please enter subject name.")
            return

        try:
            credit = int(credit_text)
            if credit <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Error", "Credit hour must be a positive number.")
            return

        # Insert into database
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO grades (username, subject, credit_hour, grade)
            VALUES (?, ?, ?, ?)
        """, (self.username, subject, credit, grade))

        conn.commit()
        conn.close()

        # Clear inputs
        self.entry_subject.delete(0, tk.END)
        self.entry_credit.delete(0, tk.END)
        self.combo_grade.current(0)

        self.load_subjects()

    def load_subjects(self):
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT id, subject, credit_hour, grade
            FROM grades
            WHERE username = ?
            ORDER BY id ASC
        """, (self.username,))

        rows = cur.fetchall()
        conn.close()

        total_credit = 0
        total_points = 0.0

        for row in rows:
            record_id, subject, credit, grade = row
            point = GRADE_POINT[grade]
            grade_point_total = credit * point

            total_credit += credit
            total_points += grade_point_total

            self.tree.insert(
                "",
                tk.END,
                values=(
                    subject,
                    credit,
                    grade,
                    f"{grade_point_total:.2f}",
                    "Delete"
                ),
                tags=(str(record_id),)
            )

        # Calculate GPA / CGPA
        if total_credit > 0:
            gpa = total_points / total_credit
        else:
            gpa = 0.0

        self.label_total_credit.config(
            text=f"Total Credit Hours: {total_credit}"
        )
        self.label_total_point.config(
            text=f"Total Grade Points: {total_points:.2f}"
        )
        self.label_gpa.config(
            text=f"Current GPA / CGPA: {gpa:.2f}"
        )

    def delete_subject(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning("Error", "Please select a subject first.")
            return

        item = selected[0]
        tags = self.tree.item(item, "tags")
        record_id = int(tags[0])

        confirm = messagebox.askyesno(
            "Confirm",
            "Are you sure you want to delete this subject?"
        )

        if not confirm:
            return

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM grades
            WHERE id = ? AND username = ?
        """, (record_id, self.username))

        conn.commit()
        conn.close()

        self.load_subjects()


# Test run
if __name__ == "__main__":
    root = tk.Tk()

    # 测试用，之后换成你们登录成功后的 username
    test_username = "kai_xuan"

    app = CGPAPage(root, test_username)
    root.mainloop()