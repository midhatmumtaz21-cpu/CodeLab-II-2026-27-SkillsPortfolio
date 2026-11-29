import os
import glob
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

SIDEBAR = "#6B2A22"
BG = "#EAD7C6"
DARK = "#3B1F1A"
CREAM = "#F6E7DC"
SOFT = "#D9B8A6"
BTN = "#8C3B2E"
BTN_HOVER = "#A8503F"
COPPER = "#B5651D"
BOX = "#F3E6DA"

GRADE_COLOURS = {"A": "#4F7A4A", "B": "#7A8B3A", "C": COPPER,
                 "D": "#C0803A", "F": "#A33A2E"}

class Student:  # stores student marks and computes grades

    def __init__(self, code, name, mark1, mark2, mark3, exam):
        self.code = code
        self.name = name
        self.marks = [mark1, mark2, mark3]
        self.exam = exam

    def coursework_total(self):  # sum coursework marks out of 60
        return sum(self.marks)

    def percentage(self):  # calculate overall percentage out of 160 total points
        return (self.coursework_total() + self.exam) / 160 * 100

    def grade(self):  # convert percentage into letter grade
        pct = self.percentage()
        if pct >= 70:
            return "A"
        elif pct >= 60:
            return "B"
        elif pct >= 50:
            return "C"
        elif pct >= 40:
            return "D"
        else:
            return "F"

    def summary(self):  # format full student record string
        return (f"Student name:      {self.name}\n"
                f"Student number:    {self.code}\n"
                f"Coursework total:  {self.coursework_total()} / 60\n"
                f"Exam mark:         {self.exam} / 100\n"
                f"Overall:           {self.percentage():.1f}%\n"
                f"Grade:             {self.grade()}\n")

def load_students(path):  # parse csv marks file into Student objects
    students = []
    with open(path, "r", encoding="utf-8") as file:
        lines = file.read().splitlines()
    for line in lines[1:]:
        if line.strip() == "":
            continue
        parts = line.split(",")
        students.append(Student(parts[0].strip(), parts[1].strip(),
                                int(parts[2]), int(parts[3]),
                                int(parts[4]), int(parts[5])))
    return students 


def save_students(path, students):  # rewrite csv file, keeping the original header line
    with open(path, "r", encoding="utf-8") as file:
        header = file.readline().rstrip("\n")
    with open(path, "w", encoding="utf-8") as file:
        file.write(header + "\n")
        for s in students:
            file.write(f"{s.code},{s.name},{s.marks[0]},{s.marks[1]},"
                       f"{s.marks[2]},{s.exam}\n")
            
base_folder = os.path.dirname(os.path.abspath(__file__))
found = glob.glob(os.path.join(base_folder, "**", "studentMarks.txt"), recursive=True)
marks_path = found[0] if found else os.path.join(base_folder, "studentMarks.txt")

window = tk.Tk()
window.title("Student Manager")
window.geometry("920x760")
window.configure(bg=BG)

try:  # load dataset on startup or exit on missing file
    students = load_students(marks_path)
except FileNotFoundError:
    messagebox.showerror("Missing file", "Couldn't find studentMarks.txt")
    window.destroy()
    raise SystemExit

style = ttk.Style()
style.theme_use("clam")
style.configure("Side.TButton", background=BTN, foreground=CREAM,
                font=("Arial", 13, "bold"), padding=10, borderwidth=0,
                focuscolor=BTN, anchor="w")
style.map("Side.TButton", background=[("active", BTN_HOVER)])
style.configure("Find.TButton", background=COPPER, foreground="white",
                font=("Arial", 12, "bold"), padding=8, borderwidth=0,
                focuscolor=COPPER)
style.map("Find.TButton", background=[("active", "#CF7A2E")])
style.configure("Small.TButton", background=BTN, foreground=CREAM,
                font=("Arial", 12, "bold"), padding=8, borderwidth=0,
                focuscolor=BTN)
style.map("Small.TButton", background=[("active", BTN_HOVER)])

sidebar = tk.Frame(window, bg=SIDEBAR, width=270)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar, text="STUDENT\nMANAGER", font=("Arial", 24, "bold"),
         bg=SIDEBAR, fg=CREAM, justify="left").pack(anchor="w", padx=24, pady=(30, 2))
tk.Label(sidebar, text="class marks overview", font=("Arial", 11),
         bg=SIDEBAR, fg=SOFT).pack(anchor="w", padx=24, pady=(0, 22))

mainArea = tk.Frame(window, bg=BG)
mainArea.pack(side="right", fill="both", expand=True)

tk.Label(mainArea, text="Results", font=("Arial", 20, "bold"), bg=BG,
         fg=SIDEBAR).pack(anchor="w", padx=25, pady=(24, 8))

output_frame = tk.Frame(mainArea, bg=BG)
output_frame.pack(fill="both", expand=True, padx=(25, 25), pady=(0, 25))
scrollbar = tk.Scrollbar(output_frame)
scrollbar.pack(side="right", fill="y")
output_box = tk.Text(output_frame, font=("Courier", 12), bg=BOX, fg=DARK,
                     relief="flat", padx=16, pady=12, state="disabled",
                     yscrollcommand=scrollbar.set)
output_box.pack(side="left", fill="both", expand=True)
scrollbar.config(command=output_box.yview)

card_frame = tk.Frame(mainArea, bg=BG)  # holds the square card used by "view one student"

output_box.tag_config("name", font=("Courier", 12, "bold"), foreground=SIDEBAR)
output_box.tag_config("summary", font=("Courier", 12, "bold"), foreground=COPPER)

def show_text(text):  # write text to read only output box and highlight headers
    output_box.config(state="normal")
    card_frame.pack_forget()
    if not output_frame.winfo_ismapped():
        output_frame.pack(fill="both", expand=True, padx=(25, 25), pady=(0, 25))
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, text)

    lines = text.split("\n")
    for number in range(len(lines)):
        line = lines[number]
        position = str(number + 1)
        if line.startswith("Student name:"):
            output_box.tag_add("name", position + ".0", position + ".end")
        elif (line.startswith("HIGHEST") or line.startswith("LOWEST") or
              line.startswith("Number of students") or line.startswith("Average")):
            output_box.tag_add("summary", position + ".0", position + ".end")
    output_box.config(state="disabled")

def draw_bar(parent, label, value, maximum):  # labelled progress bar for one mark
    row = tk.Frame(parent, bg=BOX)
    row.pack(fill="x", pady=6)
    tk.Label(row, text=label, font=("Arial", 11, "bold"), bg=BOX,
             fg=DARK).pack(anchor="w")
    bar = tk.Canvas(row, height=18, bg=SOFT, highlightthickness=0)
    bar.pack(fill="x", pady=(2, 0))
    bar.bind("<Configure>", lambda e: (
        bar.delete("all"),
        bar.create_rectangle(0, 0, e.width * value / maximum, 18,
                             fill=COPPER, outline=""),
        bar.create_text(8, 9, anchor="w", text=f"{value} / {maximum}",
                        fill="white", font=("Arial", 10, "bold"))))


def show_card(s):  # square grade badge on the left, details and mark bars on the right
    output_frame.pack_forget()
    for child in card_frame.winfo_children():
        child.destroy()
    card_frame.pack(fill="both", expand=True, padx=25, pady=(0, 25))

    card = tk.Frame(card_frame, bg=BOX, padx=24, pady=24,
                    highlightbackground=SOFT, highlightthickness=2)
    card.pack(fill="x", anchor="n")

    badge = tk.Frame(card, bg=GRADE_COLOURS[s.grade()], width=170, height=170)
    badge.pack(side="left", anchor="n")
    badge.pack_propagate(False)
    tk.Label(badge, text=s.grade(), font=("Arial", 72, "bold"),
             bg=GRADE_COLOURS[s.grade()], fg="white").pack(expand=True)
    tk.Label(badge, text=f"{s.percentage():.1f}%", font=("Arial", 16, "bold"),
             bg=GRADE_COLOURS[s.grade()], fg="white").pack(pady=(0, 18))

    details = tk.Frame(card, bg=BOX)
    details.pack(side="left", fill="x", expand=True, padx=(28, 0))
    tk.Label(details, text=s.name, font=("Arial", 22, "bold"), bg=BOX,
             fg=SIDEBAR).pack(anchor="w")
    tk.Label(details, text=f"Student number  {s.code}", font=("Arial", 12),
             bg=BOX, fg=DARK).pack(anchor="w", pady=(0, 10))
    draw_bar(details, "Coursework", s.coursework_total(), 60)
    draw_bar(details, "Exam", s.exam, 100) 

show_text("Pick an option on the left to see the results.")
def view_all():  # render every student record plus class average stats
    text = ""
    for student in students:
        text += student.summary() + "\n"
    average = sum(s.percentage() for s in students) / len(students)
    text += f"Number of students in class: {len(students)}\n"
    text += f"Average percentage mark:     {average:.1f}%\n"
    show_text(text)

ttk.Button(sidebar, text="1   View all students", style="Side.TButton",
           command=view_all).pack(fill="x", padx=20, pady=4)
def find_matches(search):  # exact code or partial name match, case insensitive
    search = search.strip().lower()
    return [s for s in students if search == s.code.lower() or search in s.name.lower()]

def view_one():  # one match shows the card, several matches fall back to the text list
    search = search_entry.get().strip()
    if search == "":
        messagebox.showwarning("Search", "Enter a student name or number first.")
        return
    matches = find_matches(search)
    if not matches:
        show_text("No student found.")
    elif len(matches) == 1:
        show_card(matches[0])
    else:
        show_text("\n".join(s.summary() for s in matches))

tk.Frame(sidebar, bg="#8C4A3E", height=1).pack(fill="x", padx=20, pady=14)

tk.Label(sidebar, text="2   VIEW ONE STUDENT", font=("Arial", 10, "bold"),
         bg=SIDEBAR, fg=SOFT).pack(anchor="w", padx=24)
tk.Label(sidebar, text="name or student number", font=("Arial", 11),
         bg=SIDEBAR, fg=SOFT).pack(anchor="w", padx=24, pady=(4, 2))
search_entry = tk.Entry(sidebar, font=("Arial", 13), bg=BOX, fg=DARK,
                        relief="flat", insertbackground=DARK)
search_entry.pack(fill="x", padx=24, pady=4, ipady=5)
search_entry.bind("<Return>", lambda event: view_one())
ttk.Button(sidebar, text="Search", style="Find.TButton",
           command=view_one).pack(fill="x", padx=20, pady=(6, 4))

def view_highest():  # find and display student with max percentage
    best = max(students, key=lambda s: s.percentage())
    show_text("HIGHEST SCORE\n\n" + best.summary())


def view_lowest():  # find and display student with min percentage
    worst = min(students, key=lambda s: s.percentage())
    show_text("LOWEST SCORE\n\n" + worst.summary())

tk.Frame(sidebar, bg="#8C4A3E", height=1).pack(fill="x", padx=20, pady=14)

ttk.Button(sidebar, text="3   Highest score", style="Side.TButton",
           command=view_highest).pack(fill="x", padx=20, pady=4)
ttk.Button(sidebar, text="4   Lowest score", style="Side.TButton",
           command=view_lowest).pack(fill="x", padx=20, pady=4)

def sort_students():  # option 5: choose field and direction, then list in the usual format
    win = tk.Toplevel(window)
    win.title("Sort student records")
    win.configure(bg=BG, padx=24, pady=20)
    win.resizable(False, False)
    win.grab_set()

    tk.Label(win, text="Sort by", font=("Arial", 12, "bold"), bg=BG,
             fg=DARK).grid(row=0, column=0, sticky="w", pady=6)
    field = ttk.Combobox(win, state="readonly", width=20,
                         values=["Name", "Student number", "Coursework total",
                                 "Exam mark", "Overall percentage"])
    field.current(0)
    field.grid(row=0, column=1, padx=(12, 0), pady=6)

    tk.Label(win, text="Order", font=("Arial", 12, "bold"), bg=BG,
             fg=DARK).grid(row=1, column=0, sticky="w", pady=6)
    order = ttk.Combobox(win, state="readonly", width=20,
                         values=["Ascending", "Descending"])
    order.current(0)
    order.grid(row=1, column=1, padx=(12, 0), pady=6)

    def apply_sort():
        keys = {"Name": lambda s: s.name.lower(),
                "Student number": lambda s: s.code,
                "Coursework total": lambda s: s.coursework_total(),
                "Exam mark": lambda s: s.exam,
                "Overall percentage": lambda s: s.percentage()}
        ordered = sorted(students, key=keys[field.get()],
                         reverse=(order.get() == "Descending"))
        text = ""
        for student in ordered:
            text += student.summary() + "\n"
        show_text(text)
        win.destroy()

    ttk.Button(win, text="Sort", style="Find.TButton",
               command=apply_sort).grid(row=2, column=0, columnspan=2,
                                        sticky="ew", pady=(14, 0))


def student_form(title, student, on_save):  # shared form used by add (empty) and update (prefilled)
    win = tk.Toplevel(window)
    win.title(title)
    win.configure(bg=BG, padx=24, pady=20)
    win.resizable(False, False)
    win.grab_set()

    labels = ["Student number", "Student name", "Coursework mark 1 (0-20)",
              "Coursework mark 2 (0-20)", "Coursework mark 3 (0-20)",
              "Exam mark (0-100)"]
    start = ["", "", "", "", "", ""]
    if student is not None:
        start = [student.code, student.name, student.marks[0], student.marks[1],
                 student.marks[2], student.exam]
    entries = []
    for i in range(len(labels)):
        tk.Label(win, text=labels[i], font=("Arial", 12), bg=BG,
                 fg=DARK).grid(row=i, column=0, sticky="w", pady=5)
        entry = tk.Entry(win, font=("Arial", 12), bg=BOX, fg=DARK, relief="flat",
                         width=24)
        entry.insert(0, str(start[i]))
        entry.grid(row=i, column=1, padx=(14, 0), pady=5, ipady=3)
        entries.append(entry)

    def save():
        code = entries[0].get().strip()
        name = entries[1].get().strip()
        if code == "" or name == "" or "," in code or "," in name:
            messagebox.showwarning("Invalid", "Enter a number and name (no commas).",
                                   parent=win)
            return
        try:
            nums = [int(e.get()) for e in entries[2:]]
        except ValueError:
            messagebox.showwarning("Invalid", "Marks must be whole numbers.",
                                   parent=win)
            return
        if not all(0 <= n <= 20 for n in nums[:3]) or not 0 <= nums[3] <= 100:
            messagebox.showwarning("Invalid", "Coursework marks are 0-20 and the exam is 0-100.",
                                   parent=win)
            return
        if on_save(code, name, nums):
            win.destroy()

    ttk.Button(win, text="Save", style="Find.TButton",
               command=save).grid(row=len(labels), column=0, columnspan=2,
                                  sticky="ew", pady=(14, 0))


def add_student():  # option 6: add a record and write it to the file
    def on_save(code, name, nums):
        if any(s.code.lower() == code.lower() for s in students):
            messagebox.showwarning("Duplicate", "That student number already exists.")
            return False
        new = Student(code, name, nums[0], nums[1], nums[2], nums[3])
        students.append(new)
        save_students(marks_path, students)
        show_text("Student added.\n\n" + new.summary())
        return True
    student_form("Add a student record", None, on_save)


def pick_student(action):  # ask for name or code and return exactly one matching student
    search = simpledialog.askstring(action, "Enter the student name or number:",
                                    parent=window)
    if search is None or search.strip() == "":
        return None
    matches = find_matches(search)
    if not matches:
        messagebox.showinfo(action, "No student found.")
        return None
    if len(matches) > 1:
        names = "\n".join(f"{s.code}  {s.name}" for s in matches)
        messagebox.showinfo(action, "More than one student matches. "
                            "Try the student number:\n\n" + names)
        return None
    return matches[0]


def delete_student():  # option 7: confirm, remove the record and rewrite the file
    target = pick_student("Delete a student record")
    if target is None:
        return
    if messagebox.askyesno("Confirm delete",
                           f"Delete {target.name} ({target.code})?"):
        students.remove(target)
        save_students(marks_path, students)
        show_text(f"Deleted {target.name} ({target.code}).")


def update_student():  # option 8: edit any field of one record and rewrite the file
    target = pick_student("Update a student record")
    if target is None:
        return

    def on_save(code, name, nums):
        for s in students:
            if s is not target and s.code.lower() == code.lower():
                messagebox.showwarning("Duplicate", "That student number already exists.")
                return False
        target.code = code
        target.name = name
        target.marks = nums[:3]
        target.exam = nums[3]
        save_students(marks_path, students)
        show_text("Student updated.\n\n" + target.summary())
        return True
    student_form("Update a student record", target, on_save)


tk.Label(sidebar, text="MANAGE RECORDS", font=("Arial", 10, "bold"),
         bg=SIDEBAR, fg=SOFT).pack(anchor="w", padx=24, pady=(0, 6))
manage = tk.Frame(sidebar, bg=SIDEBAR)
manage.pack(fill="x", padx=20)
manage.columnconfigure(0, weight=1, uniform="m")
manage.columnconfigure(1, weight=1, uniform="m")
ttk.Button(manage, text="5  Sort", style="Small.TButton",
           command=sort_students).grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=4)
ttk.Button(manage, text="6  Add", style="Small.TButton",
           command=add_student).grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=4)
ttk.Button(manage, text="7  Delete", style="Small.TButton",
           command=delete_student).grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=4)
ttk.Button(manage, text="8  Update", style="Small.TButton",
           command=update_student).grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=4)
window.mainloop()