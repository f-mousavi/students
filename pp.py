import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


# DATABASE
with sqlite3.connect("courses.db") as conn:
    conn.execute('''
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        capacity INTEGER NOT NULL,
        remaining INTEGER NOT NULL
    )
    ''')

    conn.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        mobile TEXT NOT NULL,
        course_id INTEGER NOT NULL
    )
    ''')


# FUNCTIONS

def refresh_course_dropdown():
    with sqlite3.connect("courses.db") as conn:
        cursor = conn.execute("SELECT id, name, remaining FROM courses")
        data = cursor.fetchall()

    course_list = []

    for cid, name, remaining in data:
        if remaining > 0:
            course_list.append(f"{name} (ظرفیت: {remaining})")
        else:
            course_list.append(f"{name} (تکمیل)")

    course_combobox['values'] = course_list

    if course_list:
        course_combobox.current(0)
    else:
        course_combobox.set("")

    refresh_student_list()


def add_course():
    name = entry_course_name.get().strip()
    capacity = entry_capacity.get().strip()

    if not name:
        messagebox.showerror("خطا", "لطفاً نام دوره را وارد کنید.")
        return
    elif not capacity:
        messagebox.showerror("خطا", "لطفاً ظرفیت دوره را وارد کنید.")
        return

    try:
        capacity = int(capacity)
        if capacity <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("خطا", "ظرفیت باید یک عدد صحیح مثبت باشد.")
        return

    with sqlite3.connect("courses.db") as conn:
        conn.execute(
            "INSERT INTO courses VALUES (NULL, ?, ?, ?)",
            (name, capacity, capacity)
        )

    entry_course_name.delete(0, tk.END)
    entry_capacity.delete(0, tk.END)

    messagebox.showinfo("موفقیت", "دوره اضافه شد")
    refresh_course_dropdown()


def register_student():
    name = entry_student_name.get().strip()
    age = entry_age.get().strip()
    mobile = entry_mobile.get().strip()
    selected = course_combobox.get()

    if not name:
        messagebox.showerror("خطا", "لطفاً نام دانشجو را وارد کنید.")
        return
    if not age:
        messagebox.showerror("خطا", "لطفاً سن دانشجو را وارد کنید.")
        return
        
    if not age.isdigit():
        messagebox.showerror("خطا", "سن باید عدد باشد")
        return

    age = int(age)

    if not mobile:
        messagebox.showerror("خطا", "لطفاً شماره موبایل را وارد کنید.")
        return
    if not (mobile.isdigit()):
        messagebox.showerror("خطا", "لطفاً شماره موبایل را درست وارد کنید.")
        return
    if not selected:
        messagebox.showerror("خطا", "لطفاً یک دوره انتخاب کنید.")
        return

    course_name = selected.split(" (")[0]

    with sqlite3.connect("courses.db") as conn:
        cursor = conn.execute(

            "SELECT id, remaining FROM courses WHERE name = ?",
            (course_name,)
        )
        course = cursor.fetchone()

        if not course:
            messagebox.showerror("خطا", "دوره پیدا نشد")
            return

        course_id, remaining = course

        if remaining <= 0:
            messagebox.showerror("خطا", "ظرفیت پر است")
            return

        conn.execute(
            "INSERT INTO students VALUES (NULL, ?, ?, ?, ?)",

            (name, age, mobile, course_id)
        )

        conn.execute(
            "UPDATE courses SET remaining = remaining - 1 WHERE id = ?",
            (course_id,)
        )

    entry_student_name.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)

    messagebox.showinfo("موفقیت", "دانشجو ثبت شد")
    refresh_course_dropdown()

def refresh_student_list():
    
    for item in student_tree.get_children():
        student_tree.delete(item)

    with sqlite3.connect("courses.db") as conn:
        cursor = conn.execute('''
            SELECT students.name, students.age, students.mobile, courses.name 
            FROM students 
            JOIN courses ON students.course_id = courses.id
            ORDER BY students.id DESC
        ''')
        students_data = cursor.fetchall()

    for student_row in students_data:
        student_tree.insert("", tk.END, values=student_row)

# UI

root = tk.Tk()
root.title("سیستم ثبت نام دوره")
root.geometry("500x400")
root.resizable(False, False)


# COURSE FRAME 
frame1 = tk.LabelFrame(root, text="افزودن دوره")
frame1.pack(fill="x", padx=10, pady=10)

tk.Label(frame1, text="نام دوره").grid(row=0, column=0)
entry_course_name = tk.Entry(frame1)
entry_course_name.grid(row=0, column=1)

tk.Label(frame1, text="ظرفیت").grid(row=1, column=0)
entry_capacity = tk.Entry(frame1)
entry_capacity.grid(row=1, column=1)

tk.Button(frame1, text="ثبت", command=add_course).grid(row=2, column=0, columnspan=2)


#STUDENT FRAME 
frame2 = tk.LabelFrame(root, text="ثبت دانشجو")
frame2.pack(fill="x", padx=10, pady=10)

tk.Label(frame2, text="نام").grid(row=0, column=0)
entry_student_name = tk.Entry(frame2)
entry_student_name.grid(row=0, column=1)

tk.Label(frame2, text="سن").grid(row=1, column=0)
entry_age = tk.Entry(frame2)
entry_age.grid(row=1, column=1)

tk.Label(frame2, text="موبایل").grid(row=2, column=0)
entry_mobile = tk.Entry(frame2)
entry_mobile.grid(row=2, column=1)

tk.Label(frame2, text="دوره").grid(row=3, column=0)
course_combobox = ttk.Combobox(frame2, state="readonly")
course_combobox.grid(row=3, column=1)

tk.Button(frame2, text="ثبت نام", command=register_student).grid(row=4, column=0, columnspan=2)

# ----- بخش 3: لیست دانشجوها (جدید) -----
frame_list = tk.LabelFrame(root, text="لیست دانشجویان ثبت نام شده", padx=10, pady=10)
frame_list.pack(padx=10, pady=10, fill="both", expand=True)

# ایجاد اسکرول بار برای جدول
scrollbar = tk.Scrollbar(frame_list)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)


# ایجاد جدول برای نمایش دانشجوها
columns = ("نام دانشجو", "سن", "شماره موبایل", "نام دوره")
student_tree = ttk.Treeview(frame_list, columns=columns, show="headings", yscrollcommand=scrollbar.set)
scrollbar.config(command=student_tree.yview)

# تنظیم عنوان ستون‌ها
student_tree.heading("نام دانشجو", text="نام دانشجو")
student_tree.heading("سن", text="سن")
student_tree.heading("شماره موبایل", text="شماره موبایل")
student_tree.heading("نام دوره", text="نام دوره")

# تنظیم عرض ستون‌ها
student_tree.column("نام دانشجو", 

width=120)
student_tree.column("سن", width=60)
student_tree.column("شماره موبایل", width=100)
student_tree.column("نام دوره", width=120)

student_tree.pack(fill=tk.BOTH, expand=True)


# START 
refresh_course_dropdown()
root.mainloop()
