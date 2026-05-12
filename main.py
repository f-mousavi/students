import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

conn = sqlite3.connect('courses.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    capacity INTEGER NOT NULL,
    remaining INTEGER NOT NULL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    mobile TEXT NOT NULL,
    course_id INTEGER NOT NULL,
    FOREIGN KEY (course_id) REFERENCES courses (id)
)
''')
conn.commit()

def refresh_course_dropdown():
    cursor.execute("SELECT id, name, remaining FROM courses")
    courses = cursor.fetchall()
    
    course_info = {}
    display_list = []
    
    for cid, name, remaining in courses:
        course_info[name] = (cid, remaining)
        if remaining > 0:
            display_list.append(f"{name} (ظرفیت: {remaining} نفر)")
        else:
            display_list.append(f"{name} (ظرفیت تکمیل)")
    
    course_combobox['values'] = display_list
    
    if display_list:
        course_combobox.current(0)
    else:
        course_combobox.set('')
    
    return course_info

def add_course():
    name = entry_course_name.get().strip()
    capacity_str = entry_capacity.get().strip()

    if not name:
        messagebox.showerror("خطا", "لطفاً نام دوره را وارد کنید.")
        return
    if not capacity_str:
        messagebox.showerror("خطا", "لطفاً ظرفیت دوره را وارد کنید.")
        return
    try:
        capacity = int(capacity_str)
        if capacity <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("خطا", "ظرفیت باید یک عدد صحیح مثبت باشد.")
        return

    cursor.execute(
        "INSERT INTO courses (name, capacity, remaining) VALUES (?, ?, ?)",
        (name, capacity, capacity)
    )
    conn.commit()

    entry_course_name.delete(0, tk.END)
    entry_capacity.delete(0, tk.END)

    messagebox.showinfo("موفقیت", f"دوره '{name}' با ظرفیت {capacity} ثبت شد.")

    refresh_course_dropdown()

def register_student():
    name = entry_student_name.get().strip()
    age_str = entry_age.get().strip()
    mobile = entry_mobile.get().strip()
    selected_display_text = course_combobox.get()
    
    if not name:
        messagebox.showerror("خطا", "لطفاً نام دانشجو را وارد کنید.")
        return
    if not age_str:
        messagebox.showerror("خطا", "لطفاً سن دانشجو را وارد کنید.")
        return
        
    if not age_str.isdigit():
        messagebox.showerror("خطا", "سن باید عدد باشد")
        return

    age = int(age_str)

    if not mobile:
        messagebox.showerror("خطا", "لطفاً شماره موبایل را وارد کنید.")
        return
    if not (mobile.isdigit()):
        messagebox.showerror("خطا")
        return
    if not selected_display_text:
        messagebox.showerror("خطا", "لطفاً یک دوره انتخاب کنید.")
        return

    if " (" in selected_display_text:
        selected_course_name = selected_display_text.split(" (")[0]
    else:
        selected_course_name = selected_display_text

    cursor.execute("SELECT id, remaining FROM courses WHERE name = ?", (selected_course_name,))
    course = cursor.fetchone()
    
    if not course:
        messagebox.showerror("خطا", "دوره انتخاب شده معتبر نیست یا حذف شده است.")
        refresh_course_dropdown()
        return

    course_id, remaining = course
    
    if remaining <= 0:
        messagebox.showerror("خطا", f"متأسفانه ظرفیت دوره '{selected_course_name}' تکمیل شده است.\nلطفاً دوره دیگری را انتخاب کنید.")
        return

    cursor.execute(
        "INSERT INTO students (name, age, mobile, course_id) VALUES (?, ?, ?, ?)",
        (name, age, mobile, course_id)
    )
    cursor.execute(
        "UPDATE courses SET remaining = remaining - 1 WHERE id = ?",
        (course_id,)
    )
    conn.commit()

    entry_student_name.delete(0, tk.END)
    entry_age.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)

    messagebox.showinfo("موفقیت", f"دانشجو '{name}' با موفقیت در دوره '{selected_course_name}' ثبت‌نام شد.")

    refresh_course_dropdown()

root = tk.Tk()
root.title("سیستم ثبت‌نام دوره‌های آموزشی")
root.geometry("500x400")
root.resizable(False, False)

frame_course = tk.LabelFrame(root, text="تعریف دوره جدید", padx=10, pady=10)
frame_course.pack(padx=10, pady=10, fill="x")

tk.Label(frame_course, text="نام دوره:").grid(row=0, column=0, sticky="w", pady=5)
entry_course_name = tk.Entry(frame_course, width=30)
entry_course_name.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_course, text="ظرفیت:").grid(row=1, column=0, sticky="w", pady=5)
entry_capacity = tk.Entry(frame_course, width=30)
entry_capacity.grid(row=1, column=1, padx=5, pady=5)

btn_add_course = tk.Button(frame_course, text="ثبت دوره جدید", command=add_course, bg="#4CAF50", fg="white")
btn_add_course.grid(row=2, column=0, columnspan=2, pady=10)

frame_register = tk.LabelFrame(root, text="ثبت‌نام دانشجو", padx=10, pady=10)
frame_register.pack(padx=10, pady=10, fill="x")

tk.Label(frame_register, text="نام دانشجو:").grid(row=0, column=0, sticky="w", pady=5)
entry_student_name = tk.Entry(frame_register, width=30)
entry_student_name.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_register, text="سن:").grid(row=1, column=0, sticky="w", pady=5)
entry_age = tk.Entry(frame_register, width=30)
entry_age.grid(row=1, column=1, padx=5, pady=5)

tk.Label(frame_register, text="شماره موبایل:").grid(row=2, column=0, sticky="w", pady=5)
entry_mobile = tk.Entry(frame_register, width=30)
entry_mobile.grid(row=2, column=1, padx=5, pady=5)

tk.Label(frame_register, text="انتخاب دوره:").grid(row=3, column=0, sticky="w", pady=5)
course_combobox = ttk.Combobox(frame_register, state="readonly", width=27)
course_combobox.grid(row=3, column=1, padx=5, pady=5)

btn_register = tk.Button(frame_register, text="ثبت نام", command=register_student, bg="#2196F3", fg="white")
btn_register.grid(row=4, column=0, columnspan=2, pady=10)

refresh_course_dropdown()

root.mainloop()

conn.close()