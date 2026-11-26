
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, datetime

from database import (
    create_tables,
    add_student_db,
    get_students,
    save_attendance,
    get_attendance_summary,
    get_monthly_attendance
)

# Initialize Database
create_tables()

# Main Window
root = tk.Tk()
root.title("Smart Attendance Analyzer")
root.geometry("1200x720")
root.minsize(1000, 650)
root.configure(bg="#F1F5F9")

today = str(date.today())
students = []

# ================= HEADER =================

header = tk.Frame(root, bg="#172554", height=85)
header.pack(fill="x")

tk.Label(
    header,
    text="SMART ATTENDANCE ANALYZER",
    font=("Arial", 23, "bold"),
    bg="#172554",
    fg="white"
).pack(pady=22)

# ================= DASHBOARD =================

dashboard = tk.Frame(root, bg="#F1F5F9")
dashboard.pack(fill="x", padx=20, pady=15)


def create_card(parent, title, value, color):

    card = tk.Frame(
        parent,
        bg=color,
        padx=15,
        pady=12
    )

    card.pack(
        side="left",
        expand=True,
        fill="x",
        padx=7
    )

    tk.Label(
        card,
        text=title,
        font=("Arial", 11, "bold"),
        bg=color,
        fg="white"
    ).pack()

    label = tk.Label(
        card,
        text=value,
        font=("Arial", 22, "bold"),
        bg=color,
        fg="white"
    )

    label.pack()

    return label


total_label = create_card(
    dashboard, "Total Students", "0", "#2563EB"
)

present_label = create_card(
    dashboard, "Present Today", "0", "#16A34A"
)

absent_label = create_card(
    dashboard, "Absent Today", "0", "#DC2626"
)

percentage_label = create_card(
    dashboard, "Overall Attendance", "0%", "#7C3AED"
)

# ================= DATE =================

tk.Label(
    root,
    text="Today's Date: " + today,
    font=("Arial", 12, "bold"),
    bg="#F1F5F9",
    fg="#334155"
).pack(pady=5)

# ================= SEARCH =================

search_frame = tk.Frame(root, bg="#F1F5F9")
search_frame.pack(fill="x", padx=25, pady=8)

search_entry = tk.Entry(
    search_frame,
    font=("Arial", 12),
    width=30
)

search_entry.pack(side="left", padx=5)


# ================= TABLE =================

table_frame = tk.Frame(root, bg="white")
table_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

columns = (
    "Roll No",
    "Student Name",
    "Today's Status",
    "Total Classes",
    "Present Classes",
    "Attendance %",
    "Alert"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=14
)

widths = {
    "Roll No": 85,
    "Student Name": 145,
    "Today's Status": 115,
    "Total Classes": 100,
    "Present Classes": 115,
    "Attendance %": 110,
    "Alert": 140
}

for col in columns:

    tree.heading(col, text=col)

    tree.column(
        col,
        anchor="center",
        width=widths[col]
    )

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


# ================= LOAD STUDENTS =================

def load_students():

    students.clear()

    for roll, name in get_students():

        students.append({
            "roll": roll,
            "name": name,
            "status": "Not Marked"
        })

    load_today_attendance()


# ================= LOAD TODAY ATTENDANCE =================

def load_today_attendance():

    import sqlite3

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT roll_no, status
        FROM attendance
        WHERE attendance_date = ?
        """,
        (today,)
    )

    records = dict(cursor.fetchall())

    conn.close()

    for student in students:

        student["status"] = records.get(
            student["roll"],
            "Not Marked"
        )


# ================= DASHBOARD UPDATE =================

def update_dashboard():

    total = len(students)

    present = sum(
        s["status"] == "Present"
        for s in students
    )

    absent = sum(
        s["status"] == "Absent"
        for s in students
    )

    records = get_attendance_summary()

    total_classes = sum(row[2] for row in records)
    total_present = sum(row[3] for row in records)

    overall_percentage = (
        total_present / total_classes * 100
        if total_classes else 0
    )

    total_label.config(text=str(total))
    present_label.config(text=str(present))
    absent_label.config(text=str(absent))

    percentage_label.config(
        text=f"{overall_percentage:.1f}%"
    )


# ================= REFRESH TABLE =================

def refresh_table():

    for item in tree.get_children():
        tree.delete(item)

    records = get_attendance_summary()

    for roll, name, total, present in records:

        percentage = (
            present / total * 100
            if total else 0
        )

        if total == 0:
            alert = "Not Marked"

        elif percentage < 75:
            alert = "Low Attendance"

        else:
            alert = "Good"

        current_status = next(
            (
                s["status"]
                for s in students
                if s["roll"] == roll
            ),
            "Not Marked"
        )

        tree.insert(
            "",
            "end",
            values=(
                roll,
                name,
                current_status,
                total,
                present,
                f"{percentage:.1f}%",
                alert
            ),
            tags=("low",) if alert == "Low Attendance" else ()
        )

    tree.tag_configure(
        "low",
        background="#FEE2E2",
        foreground="#991B1B"
    )

    update_dashboard()


# ================= ADD STUDENT =================

def add_student():

    roll = simpledialog.askstring(
        "Add Student",
        "Enter Roll Number:",
        parent=root
    )

    if not roll or not roll.strip():
        return

    roll = roll.strip()

    name = simpledialog.askstring(
        "Add Student",
        "Enter Student Name:",
        parent=root
    )

    if not name or not name.strip():
        return

    name = name.strip()

    success = add_student_db(roll, name)

    if success:

        students.append({
            "roll": roll,
            "name": name,
            "status": "Not Marked"
        })

        refresh_table()

        messagebox.showinfo(
            "Success",
            "Student Added Successfully!"
        )

    else:

        messagebox.showerror(
            "Error",
            "This Roll Number Already Exists!"
        )


# ================= MARK ATTENDANCE =================

def mark_attendance(status):

    selected = tree.selection()

    if not selected:

        messagebox.showwarning(
            "Warning",
            "Please select a student first!"
        )

        return

    item = selected[0]

    roll = tree.item(
        item,
        "values"
    )[0]

    save_attendance(
        roll,
        today,
        status
    )

    for student in students:

        if student["roll"] == roll:

            student["status"] = status
            break

    refresh_table()


# ================= SEARCH STUDENT =================

def search_student():

    keyword = search_entry.get().strip().lower()

    if not keyword:

        refresh_table()
        return

    for item in tree.get_children():
        tree.delete(item)

    records = get_attendance_summary()

    for roll, name, total, present in records:

        if keyword in roll.lower() or keyword in name.lower():

            percentage = (
                present / total * 100
                if total else 0
            )

            if total == 0:
                alert = "Not Marked"
            elif percentage < 75:
                alert = "Low Attendance"
            else:
                alert = "Good"

            current_status = next(
                (
                    s["status"]
                    for s in students
                    if s["roll"] == roll
                ),
                "Not Marked"
            )

            tree.insert(
                "",
                "end",
                values=(
                    roll,
                    name,
                    current_status,
                    total,
                    present,
                    f"{percentage:.1f}%",
                    alert
                )
            )


# ================= RESET SEARCH =================

def reset_search():

    search_entry.delete(0, tk.END)
    refresh_table()


# ================= MONTHLY ATTENDANCE GRAPH =================

def show_monthly_graph():

    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    month = simpledialog.askstring(
        "Monthly Report",
        "Enter Month (YYYY-MM):",
        initialvalue=date.today().strftime("%Y-%m"),
        parent=root
    )

    if not month:
        return

    try:
        datetime.strptime(month, "%Y-%m")

    except ValueError:

        messagebox.showerror(
            "Invalid Month",
            "Enter month in YYYY-MM format.\nExample: 2026-11"
        )

        return

    records = get_monthly_attendance(month)

    if not records:

        messagebox.showinfo(
            "No Data",
            "No attendance records found for this month."
        )

        return

    days = [
        row[0][-2:]
        for row in records
    ]

    present = [row[1] for row in records]
    absent = [row[2] for row in records]

    percentages = []

    for p, a in zip(present, absent):

        total = p + a

        percentage = (
            p / total * 100
            if total else 0
        )

        percentages.append(percentage)

    # Graph Window
    graph_window = tk.Toplevel(root)

    graph_window.title("Monthly Attendance Report")
    graph_window.geometry("950x650")
    graph_window.configure(bg="#F1F5F9")

    tk.Label(
        graph_window,
        text=f"Monthly Attendance Report - {month}",
        font=("Arial", 19, "bold"),
        bg="#F1F5F9",
        fg="#172554"
    ).pack(pady=15)

    figure = Figure(figsize=(9, 5), dpi=100)

    ax = figure.add_subplot(111)

    x = list(range(len(days)))
    width = 0.35

    ax.bar(
        [i - width / 2 for i in x],
        present,
        width,
        label="Present",
        color="#16A34A"
    )

    ax.bar(
        [i + width / 2 for i in x],
        absent,
        width,
        label="Absent",
        color="#DC2626"
    )

    ax.set_xlabel("Day of Month")
    ax.set_ylabel("Number of Students")

    ax.set_title("Daily Present vs Absent")

    ax.set_xticks(x)
    ax.set_xticklabels(days)

    ax.legend(loc="upper left")
    ax.grid(axis="y", alpha=0.25)

    # Percentage Line
    ax2 = ax.twinx()

    ax2.plot(
        x,
        percentages,
        color="#2563EB",
        marker="o",
        linewidth=2,
        label="Attendance %"
    )

    ax2.set_ylabel("Attendance Percentage")
    ax2.set_ylim(0, 105)

    ax2.legend(loc="upper right")

    figure.tight_layout()

    canvas = FigureCanvasTkAgg(
        figure,
        master=graph_window
    )

    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True,
        padx=15,
        pady=10
    )


# ================= BUTTONS =================

button_frame = tk.Frame(
    root,
    bg="#F1F5F9"
)

button_frame.pack(pady=15)


def create_button(text, command, color):

    tk.Button(
        button_frame,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        width=17,
        padx=5,
        pady=9,
        relief="flat",
        cursor="hand2"
    ).pack(side="left", padx=5)


create_button(
    "+ Add Student",
    add_student,
    "#2563EB"
)

create_button(
    "Mark Present",
    lambda: mark_attendance("Present"),
    "#16A34A"
)

create_button(
    "Mark Absent",
    lambda: mark_attendance("Absent"),
    "#DC2626"
)

create_button(
    "Search Student",
    search_student,
    "#7C3AED"
)

create_button(
    "Show All",
    reset_search,
    "#475569"
)

create_button(
    "Monthly Graph",
    show_monthly_graph,
    "#0F766E"
)


# ================= START APPLICATION =================

load_students()
refresh_table()

root.mainloop()
