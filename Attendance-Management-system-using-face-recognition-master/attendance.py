import tkinter as tk
from tkinter import *
from tkinter import messagebox, ttk
import os
import pandas as pd
import time
from PIL import ImageTk, Image

# SAFE IMPORTS - Won't crash if modules missing
try:
    import show_attendance
    import takeImage
    import trainImage
    import automaticAttedance

    MODULES_OK = True
except ImportError:
    MODULES_OK = False

# ---------------------------
# PATHS
# ---------------------------
attendance_path = "Attendance"
studentdetail_path = "./StudentDetails/studentdetails.csv"
haarcascade_path = "haarcascade_frontalface_default.xml"
trainimage_path = "./TrainingImage"
trainimagelabel_path = "./TrainingImageLabel/Trainner.yml"

# Create directories
os.makedirs(attendance_path, exist_ok=True)
os.makedirs(os.path.dirname(studentdetail_path) or ".", exist_ok=True)
os.makedirs(trainimage_path, exist_ok=True)
os.makedirs(os.path.dirname(trainimagelabel_path) or ".", exist_ok=True)

# ---------------------------
# COLORS - PERFECT FIT SCREEN
# ---------------------------
BG = "#f0f8ff"
CARD = "#ffffff"
GLASS = "#e8f4fd"
GLASS_DARK = "#1e40af"
ACCENT = "#3b82f6"
ACCENT_LIGHT = "#60a5fa"
TEXT_DARK = "#1e293b"
TEXT_LIGHT = "#64748b"


# ---------------------------
# HOVER EFFECT
# ---------------------------
def make_hover(btn, bg_normal, bg_hover):
    def on_enter(e): btn.configure(bg=bg_hover, relief='raised')

    def on_leave(e): btn.configure(bg=bg_normal, relief='flat')

    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)


# ---------------------------
# ERROR SCREEN
# ---------------------------
def err_screen(title, message):
    top = Toplevel(root)
    top.geometry("400x150")
    top.title(title)
    top.configure(bg=BG)
    top.transient(root)
    top.grab_set()

    Label(top, text=message, bg=BG, fg=TEXT_DARK, font=("Arial", 12)).pack(pady=20)
    Button(top, text="OK", command=top.destroy, bg=ACCENT, fg="white",
           font=("Arial", 12, "bold"), width=10, bd=0).pack(pady=10)


# ---------------------------
# 1. SHOW REGISTERED STUDENTS - FULLY WORKING
# ---------------------------
def show_registered_students():
    if not os.path.exists(studentdetail_path):
        messagebox.showerror("Error", "No student data found!\nRegister students first.")
        return

    try:
        df = pd.read_csv(studentdetail_path)
        win = Toplevel(root)
        win.title("👥 Registered Students")
        win.geometry("700x500")
        win.configure(bg=BG)

        Label(win, text="REGISTERED STUDENTS", font=("Arial", 20, "bold"),
              bg=GLASS_DARK, fg="white").pack(pady=20)

        cols = ("Enrollment", "Name")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=15)
        tree.heading("Enrollment", text="Enrollment No")
        tree.heading("Name", text="Student Name")
        tree.column("Enrollment", width=150)
        tree.column("Name", width=500)

        scrollbar = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side=LEFT, fill=BOTH, expand=True, padx=20, pady=10)
        scrollbar.pack(side=RIGHT, fill=Y, pady=10)

        for _, row in df.iterrows():
            tree.insert("", "end", values=(row.get("Enrollment", ""), row.get("Name", "")))

    except Exception as e:
        messagebox.showerror("Error", f"Cannot read student data:\n{str(e)}")


# ---------------------------
# 2. SHOW SUBJECTS - FULLY WORKING
# ---------------------------
def show_subjects():
    subjects = []
    if os.path.exists(attendance_path):
        for file in os.listdir(attendance_path):
            if file.endswith('.csv'):
                subject = file.split('_')[0]
                if subject not in subjects:
                    subjects.append(subject)

    win = Toplevel(root)
    win.title("📚 Available Subjects")
    win.geometry("400x400")
    win.configure(bg=BG)

    Label(win, text="AVAILABLE SUBJECTS", font=("Arial", 20, "bold"),
          bg=GLASS_DARK, fg="white").pack(pady=20)

    listbox = Listbox(win, font=("Arial", 14), bg=CARD, fg=TEXT_DARK, height=12)
    listbox.pack(fill=BOTH, expand=True, padx=30, pady=20)

    if subjects:
        for subject in sorted(subjects):
            listbox.insert(END, f"📖 {subject}")
    else:
        listbox.insert(END, "No attendance records found")


# ---------------------------
# 3. SAFE VIEW ATTENDANCE - FIXED ERROR
# ---------------------------
def view_attendance():
    if not MODULES_OK:
        err_screen("Module Error", "show_attendance.py not found!")
        return

    if not os.path.exists(attendance_path):
        err_screen("No Data", "No attendance folder!\nTake attendance first.")
        return

    csv_files = [f for f in os.listdir(attendance_path) if f.endswith('.csv')]
    if not csv_files:
        err_screen("No Data", "No CSV attendance files!\nTake attendance first.")
        return

    try:
        show_attendance.subjectchoose(lambda x: None)
    except Exception as e:
        err_screen("Error", f"Attendance view failed:\n{str(e)}\n\nTake attendance first!")


# ---------------------------
# 4. SAFE TAKE ATTENDANCE
# ---------------------------
def automatic_attendance():
    if not MODULES_OK:
        err_screen("Module Error", "automaticAttedance.py not found!")
        return
    try:
        automaticAttedance.subjectChoose(lambda x: None)
    except Exception as e:
        err_screen("Error", f"Attendance failed:\n{str(e)}")


# ---------------------------
# 5. REGISTER STUDENT (Safe version)
# ---------------------------
def register_student():
    if not MODULES_OK:
        err_screen("Module Error", "takeImage.py not found!")
        return

    win = Toplevel(root)
    win.title("👤 Register Student")
    win.geometry("500x300")
    win.configure(bg=BG)

    Label(win, text="REGISTER NEW STUDENT", font=("Arial", 18, "bold"),
          bg=GLASS_DARK, fg="white").pack(pady=20)

    Label(win, text="Enrollment No:", bg=BG, font=("Arial", 14)).pack(pady=10)
    enroll_entry = Entry(win, font=("Arial", 14), width=20)
    enroll_entry.pack(pady=5)

    Label(win, text="Student Name:", bg=BG, font=("Arial", 14)).pack(pady=10)
    name_entry = Entry(win, font=("Arial", 14), width=20)
    name_entry.pack(pady=5)

    def take_images():
        enroll = enroll_entry.get().strip()
        name = name_entry.get().strip()
        if not enroll or not name:
            messagebox.showerror("Error", "Enter both fields!")
            return
        try:
            takeImage.TakeImage(enroll, name, haarcascade_path, trainimage_path,
                                None, None, lambda x: None)
            messagebox.showinfo("Success", "Images captured!")
        except:
            messagebox.showerror("Error", "Image capture failed!")

    Button(win, text="📸 Take Images", command=take_images, bg=ACCENT, fg="white",
           font=("Arial", 14, "bold"), width=15, height=2).pack(pady=20)


# ---------------------------
# MAIN WINDOW - PERFECTLY FITS SCREEN
# ---------------------------
root = Tk()
root.title("CLASS VISION - Face Recognition Attendance")
root.geometry("1200x700")
root.configure(bg=BG)
root.resizable(False, False)

# Header
header = Frame(root, bg=GLASS_DARK, height=80)
header.pack(fill=X, padx=20, pady=(10, 5))
header.pack_propagate(False)

Label(header, text="CLASS VISION", font=("Arial", 28, "bold"),
      bg=GLASS_DARK, fg="white").pack(side=LEFT, pady=20, padx=30)

Label(header, text=time.strftime("%A, %d %B %Y  %I:%M %p"),
      font=("Arial", 14), bg=GLASS_DARK, fg="white").pack(side=RIGHT, pady=20, padx=30)

# Main content frame
main_frame = Frame(root, bg=BG)
main_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)

# Left side - Info
left_frame = Frame(main_frame, bg=CARD, relief="ridge", bd=2)
left_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 10))

Label(left_frame, text="🎯 FACE RECOGNITION", font=("Arial", 24, "bold"),
      bg=CARD, fg=TEXT_DARK).pack(pady=30)
Label(left_frame, text="Fast • Secure • Accurate", font=("Arial", 16),
      bg=CARD, fg=TEXT_LIGHT).pack(pady=10)

# Right side - ALL 5 BUTTONS VISIBLE
right_frame = Frame(main_frame, bg=CARD, relief="ridge", bd=2)
right_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=(10, 0))

Label(right_frame, text="SELECT ACTION", font=("Arial", 20, "bold"),
      bg=CARD, fg=TEXT_DARK).pack(pady=30)

# Button style
btn_config = {'font': ("Arial", 14, "bold"), 'fg': "white", 'width': 22, 'height': 2, 'bd': 0}

# ALL 5 MAIN BUTTONS - PERFECTLY VISIBLE
btn1 = Button(right_frame, text="👤 Register Student", command=register_student,
              bg=ACCENT, **btn_config)
btn1.pack(pady=8, padx=30, fill=X)
make_hover(btn1, ACCENT, ACCENT_LIGHT)

btn2 = Button(right_frame, text="📋 Take Attendance", command=automatic_attendance,
              bg=ACCENT_LIGHT, **btn_config)
btn2.pack(pady=8, padx=30, fill=X)
make_hover(btn2, ACCENT_LIGHT, ACCENT)

btn3 = Button(right_frame, text="📊 View Attendance", command=view_attendance,
              bg="#10b981", **btn_config)
btn3.pack(pady=8, padx=30, fill=X)
make_hover(btn3, "#10b981", "#059669")

btn4 = Button(right_frame, text="👥 Show Students", command=show_registered_students,
              bg="#8b5cf6", **btn_config)
btn4.pack(pady=8, padx=30, fill=X)
make_hover(btn4, "#8b5cf6", "#a78bfa")

btn5 = Button(right_frame, text="📚 Show Subjects", command=show_subjects,
              bg="#f59e0b", **btn_config)
btn5.pack(pady=8, padx=30, fill=X)
make_hover(btn5, "#f59e0b", "#fbbf24")

# Footer
footer = Frame(root, bg=GLASS_DARK, height=40)
footer.pack(side=BOTTOM, fill=X)
footer.pack_propagate(False)
Label(footer, text="© 2025 CLASS VISION - All Rights Reserved",
      font=("Arial", 12), bg=GLASS_DARK, fg="white").pack(pady=10)

root.mainloop()
