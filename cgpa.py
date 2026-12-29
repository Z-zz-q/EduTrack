
import tkinter as tk
from tkinter import ttk
import sqlite3
from menu import show_main_menu
from theme import theme_manager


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
}

TRIMESTERS = [
    "Trimester 1",
    "Trimester 2",
    "Trimester 3"
]


class CGPAPage:

    def __init__(self, root, username):
        self.root = root
        self.username = username

        self.root.title("CGPA Calculator")
        self.root.geometry("820x620")
        # ===== Theme Manager =====
        theme_manager.register_window(self.root)
        theme_manager.apply_global_theme(self.root)
        theme_manager.start_auto_refresh(self.root)
        # ===== Title =====
        title = tk.Label(
            root,
            text="Cumulative GPA (CGPA)",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=15)

        subtitle = tk.Label(
            root,
            text=f"Logged in as: {username}",
            font=("Arial", 10)
        )
        subtitle.pack()

        # ===== Trimester Table =====
        table_frame = tk.Frame(root)
        table_frame.pack(padx=20, pady=20, fill="x")

        columns = (
            "trimester",
            "credit",
            "points",
            "gpa"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=5
        )

        self.tree.heading("trimester", text="Trimester")
        self.tree.heading("credit", text="Total Credit Hours")
        self.tree.heading("points", text="Total Grade Points")
        self.tree.heading("gpa", text="GPA")

        self.tree.column("trimester", width=150, anchor="center")
        self.tree.column("credit", width=160, anchor="center")
        self.tree.column("points", width=160, anchor="center")
        self.tree.column("gpa", width=120, anchor="center")

        self.tree.pack(fill="x")

        # ===== CGPA Result =====
        result_frame = tk.LabelFrame(
            root,
            text="Overall CGPA Result",
            font=("Arial", 11, "bold"),
            padx=15,
            pady=15
        )
        result_frame.pack(padx=20, pady=15, fill="x")

        self.label_total_credit = tk.Label(
            result_frame,
            text="Total Credit Hours: 0",
            font=("Arial", 11)
        )
        self.label_total_credit.pack(anchor="w", pady=5)

        self.label_total_points = tk.Label(
            result_frame,
            text="Total Grade Points: 0.00",
            font=("Arial", 11)
        )
        self.label_total_points.pack(anchor="w", pady=5)

        self.label_cgpa = tk.Label(
            result_frame,
            text="Overall CGPA: 0.00",
            font=("Arial", 16, "bold")
        )
        self.label_cgpa.pack(anchor="w", pady=10)

        # ===== Refresh Button =====
        refresh_btn = tk.Button(
            root,
            text="Refresh CGPA",
            command=self.load_cgpa
        )
        refresh_btn.pack(pady=10)

        self.load_cgpa()

    def load_cgpa(self):

        # Clear previous table
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()

        cur.execute("""
            SELECT semester, credit_hour, grade
            FROM grades
            WHERE username = ?
            AND semester IN (?, ?, ?)
        """, (
            self.username,
            TRIMESTERS[0],
            TRIMESTERS[1],
            TRIMESTERS[2]
        ))

        rows = cur.fetchall()
        conn.close()

        total_credit = 0
        total_points = 0.0

        # Calculate each trimester
        for trimester in TRIMESTERS:

            trimester_credit = 0
            trimester_points = 0.0

            for semester, credit, grade in rows:

                if semester == trimester:

                    point = GRADE_POINT.get(grade, 0)

                    trimester_credit += credit
                    trimester_points += credit * point

            if trimester_credit > 0:
                trimester_gpa = (
                    trimester_points / trimester_credit
                )
            else:
                trimester_gpa = 0.0

            self.tree.insert(
                "",
                tk.END,
                values=(
                    trimester,
                    trimester_credit,
                    f"{trimester_points:.2f}",
                    f"{trimester_gpa:.2f}"
                )
            )

            total_credit += trimester_credit
            total_points += trimester_points

        # Calculate overall CGPA
        if total_credit > 0:
            cgpa = total_points / total_credit
        else:
            cgpa = 0.0

        self.label_total_credit.config(
            text=f"Total Credit Hours: {total_credit}"
        )

        self.label_total_points.config(
            text=f"Total Grade Points: {total_points:.2f}"
        )

        self.label_cgpa.config(
            text=f"Overall CGPA: {cgpa:.2f}"
        )


# Test run
if __name__ == "__main__":

    root = tk.Tk()

    test_username = "kai_xuan"

    app = CGPAPage(root, test_username)

    root.mainloop()
