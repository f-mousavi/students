# import tkinter as tk
# from tkinter import ttk
# import sqlite3

#slm

# root = tk.Tk()
# root.title("Expense Tracker")
# root.geometry("800x600")

# conn=sqlite3.connect("expenses.db")
# cursor=conn.cursor()

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS expenses(
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     amount TEXT,
#     description TEXT,
#     category TEXT)
# """)
# conn.commit()

# expenses=[]

# lable = tk.Label(root, text="مدیریت هزینه شخصی", font=("Arial,16"))
# lable.pack(pady=20)


# title = tk.Label(root,text="اضافه کردن هزینه", font=("Arial",14))
# title.pack(pady=20)

# amount_lable=tk.Label(root, text="مبلغ")
# amount_lable.pack()
# amount_entry = tk.Entry(root)
# amount_entry.pack(pady=5)

# desc_lable=tk.Label(root,text="توضیح")
# desc_lable.pack()
# desc_entry=tk.Entry(root)
# desc_entry.pack(pady=5)

# category_lable=tk.Label(root,text="دسته بندی")
# category_lable.pack()
# category = ttk.Combobox(root,values=["خوراکی","خرید","حمل و نقل","سایر"])
# category.pack(pady=5)


# def add_expense(*args):
#     amount=amount_entry.get()
#     desc=desc_entry.get()
#     cat=category.get()

#     expense=f"{amount} | {cat} | {desc}"
#     expenses.append(expense)

#     listbox.insert(tk.END,expense)

#     amount_entry.delete(0,tk.END)
#     desc_entry.delete(0,tk.END)
#     category.set("")

#     cursor.execute( 
#         "INSERT INTO expenses (amount, description,category) VALUE(? ,? ,?)",
#         (amount ,desc ,cat)
# )
# conn.commit()

# btn=tk.Button(root,text="اضافه کن",command=add_expense)
# btn.pack(pady=5)

# listbox=tk.Listbox(root,width=50, height=8)
# listbox.pack(pady=10)


# def delete_expense():
#     selected=listbox.curselection()
#     if selected:
#         index=selected[0]

#         listbox.delete(index)
#         expenses.pop(index)

# delete_btn=tk.Button(root,text="حذف",command=delete_expense)
# delete_btn.pack(pady=5)

# try:
#     cursor.execute("SELECT amount, description, category FROM expenses")
#     rows = cursor.fetchall()

#     for row in rows:
#         expense = f"{row[0]} | {row[1]} | {row[2]}"
#         expenses.append(expense)
#         listbox.insert(tk.END, expense)

# except Exception as e:
#     print("خطا در لود کردن داده‌ها:", e)
#     # اگر جدول وجود نداشت، ارور نده

# root.mainloop()


import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os

# ====================== تنظیم دیتابیس ======================
conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# حذف جدول قدیمی (فقط برای یک بار - برای جلوگیری از ارور ستون category)
cursor.execute("DROP TABLE IF EXISTS expenses")

# ساخت جدول جدید با همه ستون‌ها
cursor.execute("""
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL
)
""")
conn.commit()

print("✅ جدول با موفقیت ساخته شد")

expenses = []

# ====================== رابط کاربری ======================
root = tk.Tk()
root.title("Expense Tracker")
root.geometry("800x600")

tk.Label(root, text="مدیریت هزینه شخصی", font=("Arial", 18, "bold")).pack(pady=20)

tk.Label(root, text="اضافه کردن هزینه جدید", font=("Arial", 14)).pack(pady=10)

# فیلد مبلغ
tk.Label(root, text="مبلغ (تومان)").pack()
amount_entry = tk.Entry(root, width=30, font=("Arial", 11))
amount_entry.pack(pady=5)

# فیلد توضیح
tk.Label(root, text="توضیحات").pack()
desc_entry = tk.Entry(root, width=30, font=("Arial", 11))
desc_entry.pack(pady=5)

# دسته‌بندی
tk.Label(root, text="دسته‌بندی").pack()
category = ttk.Combobox(root, values=["خوراکی", "خرید", "حمل و نقل", "سایر"], 
                       state="readonly", width=27, font=("Arial", 11))
category.pack(pady=5)


def add_expense():
    amount = amount_entry.get().strip()
    desc = desc_entry.get().strip()
    cat = category.get().strip()

    if not amount or not cat:
        messagebox.showwarning("هشدار", "مبلغ و دسته‌بندی را وارد کنید!")
        return

    try:
        cursor.execute(
            "INSERT INTO expenses (amount, description, category) VALUES (?, ?, ?)",
            (amount, desc, cat)
        )
        conn.commit()

        # نمایش در لیست
        expense_text = f"{amount} | {cat} | {desc}"
        listbox.insert(tk.END, expense_text)
        expenses.append(expense_text)

        messagebox.showinfo("موفقیت", "هزینه با موفقیت ذخیره شد ✓")

        # پاک کردن فیلدها
        amount_entry.delete(0, tk.END)
        desc_entry.delete(0, tk.END)
        category.set("")

    except Exception as e:
        messagebox.showerror("خطا", f"خطا در ذخیره‌سازی:\n{e}")


# دکمه اضافه کردن
add_btn = tk.Button(root, text="اضافه کن", command=add_expense, 
                   bg="#4CAF50", fg="white", font=("Arial", 12), width=15)
add_btn.pack(pady=15)

# لیست هزینه‌ها
listbox = tk.Listbox(root, width=70, height=15, font=("Arial", 10))
listbox.pack(pady=10)

# دکمه حذف
def delete_expense():
    selected = listbox.curselection()
    if selected:
        listbox.delete(selected[0])

delete_btn = tk.Button(root, text="حذف مورد انتخابی", command=delete_expense,
                      bg="#f44336", fg="white", font=("Arial", 11))
delete_btn.pack(pady=5)


# لود کردن هزینه‌های قبلی
cursor.execute("SELECT amount, description, category FROM expenses ORDER BY id DESC")
for row in cursor.fetchall():
    text = f"{row[0]} | {row[1]} | {row[2]}"
    listbox.insert(tk.END, text)
    expenses.append(text)


root.mainloop()