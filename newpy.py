# smart_study_planner_tk_fixed.py
# Author: Archit Baliyan (fixed & polished)
# Description: Smart Study Planner - Tkinter-only, balanced layout, improved Treeview styling

from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import csv
import matplotlib.pyplot as plt
import platform

# ---------------------------
# Global Data
# ---------------------------
subjects = []
difficulty_weight = {"Easy": 1, "Medium": 2, "Hard": 3}

# ---------------------------
# Core Functions
# ---------------------------
def add_subject():
    name = entry_name.get().strip()
    date = entry_date.get().strip()
    diff = combo_diff.get().strip()

    if name in ("", "Subject Name") or date in ("", "YYYY-MM-DD") or diff in ("Select Difficulty", ""):
        messagebox.showwarning("Missing Info", "Please fill all fields.")
        return

    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        messagebox.showerror("Invalid Date", "Use format YYYY-MM-DD.")
        return

    subjects.append({"name": name, "date": date, "difficulty": diff})
    refresh_table()
    reset_placeholders()

def delete_subject():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Select", "Select a subject to delete.")
        return
    for iid in selected:
        values = tree.item(iid, "values")
        # remove from data list
        for s in list(subjects):  # iterate copy to safely remove
            if s["name"] == values[0] and s["date"] == values[1] and s["difficulty"] == values[2]:
                subjects.remove(s)
                break
        tree.delete(iid)

def refresh_table():
    # Clear
    for i in tree.get_children():
        tree.delete(i)
    # Insert rows
    for s in subjects:
        tree.insert("", "end", values=(s["name"], s["date"], s["difficulty"]))

    # adjust column widths to content
    root.update_idletasks()
    # Set min widths based on tree width split
    total_w = tree.winfo_width() or 800
    tree.column("Subject", width=int(total_w * 0.40))
    tree.column("Exam Date", width=int(total_w * 0.30))
    tree.column("Difficulty", width=int(total_w * 0.25))

def generate_plan():
    if not subjects:
        messagebox.showerror("No Subjects", "Please add at least one subject.")
        return
    try:
        available_hours = float(entry_hours.get())
    except ValueError:
        messagebox.showerror("Invalid Input", "Please enter valid study hours (number).")
        return

    today = datetime.now()
    for s in subjects:
        exam_day = datetime.strptime(s["date"], "%Y-%m-%d")
        s["days_left"] = (exam_day - today).days

    # Sort by nearest exam then by difficulty
    subjects.sort(key=lambda x: (x["days_left"], -difficulty_weight[x["difficulty"]]))
    total_weight = sum(difficulty_weight[s["difficulty"]] for s in subjects) or 1
    for s in subjects:
        s["hours_per_day"] = round((difficulty_weight[s["difficulty"]] / total_weight) * available_hours, 2)

    # recommended subject
    recommended_subject = subjects[0]
    label_focus.config(text=f"🎯 Focus Today: {recommended_subject['name']} ({recommended_subject['difficulty']})")

    # show in text area
    text_plan.config(state="normal")
    text_plan.delete("1.0", tk.END)
    text_plan.insert(tk.END, "SMART STUDY PLAN\n")
    text_plan.insert(tk.END, "-"*55 + "\n")
    for s in subjects:
        # show negative day values as-is (user may have passed dates); teacher can mention validity
        text_plan.insert(tk.END, f"{s['name']:<15} | {s['hours_per_day']:<6} hrs/day | in {s['days_left']} days ({s['difficulty']})\n")
    text_plan.insert(tk.END, "-"*55 + f"\nTotal hours/day: {available_hours}\n\n")

    # insights
    total_subjects = len(subjects)
    nearest = min(subjects, key=lambda x: x["days_left"])
    hardest = max(subjects, key=lambda x: difficulty_weight[x["difficulty"]])
    text_plan.insert(tk.END, "📊 INSIGHTS:\n")
    text_plan.insert(tk.END, f"Total Subjects: {total_subjects}\n")
    text_plan.insert(tk.END, f"Nearest Exam: {nearest['name']} ({nearest['days_left']} days)\n")
    text_plan.insert(tk.END, f"Hardest Subject: {hardest['name']} ({hardest['difficulty']})\n")
    text_plan.config(state="disabled")

    # Save to files
    with open("study_plan.txt", "w", encoding="utf-8") as f:
        f.write(text_plan.get("1.0", tk.END))

    with open("study_plan.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Subject", "Hours/Day", "Days Left", "Difficulty"])
        for s in subjects:
            writer.writerow([s["name"], s["hours_per_day"], s["days_left"], s["difficulty"]])

    # after generating, ensure table columns fit
    refresh_table()
    messagebox.showinfo("Done", "Plan generated and saved (study_plan.txt, study_plan.csv).")

def show_chart():
    if not subjects:
        messagebox.showerror("No Data", "Please generate a plan first!")
        return
    labels = [s["name"] for s in subjects]
    hours = [s["hours_per_day"] for s in subjects]
    plt.figure(figsize=(6,6))
    plt.pie(hours, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title("Study Hours Distribution")
    plt.tight_layout()
    plt.savefig("study_chart.png")
    plt.show()

# ---------------------------
# Placeholder helpers
# ---------------------------
def add_placeholder(entry, text):
    entry.insert(0, text)
    entry.config(fg="gray")
    def on_focus_in(e):
        if entry.get() == text:
            entry.delete(0, 'end')
            entry.config(fg="black")
    def on_focus_out(e):
        if entry.get().strip() == "":
            entry.insert(0, text)
            entry.config(fg="gray")
    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

def reset_placeholders():
    entry_name.delete(0, tk.END)
    entry_date.delete(0, tk.END)
    entry_hours.delete(0, tk.END)
    combo_diff.set("Select Difficulty")
    add_placeholder(entry_name, "Subject Name")
    add_placeholder(entry_date, "YYYY-MM-DD")
    add_placeholder(entry_hours, "5")

# ---------------------------
# Build GUI
# ---------------------------
root = tk.Tk()
root.title("Smart Study Planner (Tkinter) - Fixed")
# Balanced window size (not too tall)
root.geometry("980x720")
root.configure(bg="#f2f6fb")
root.minsize(900, 640)

# Style adjustments for Treeview and ttk
style = ttk.Style()
# Use platform-specific default theme for consistent look
try:
    if platform.system() == "Windows":
        style.theme_use("vista")
    else:
        style.theme_use("default")
except Exception:
    pass

# Treeview font & row height
style.configure("Treeview",
                font=("Segoe UI", 10),
                rowheight=28)
style.configure("Treeview.Heading",
                font=("Segoe UI", 11, "bold"))

# Title header
header = tk.Frame(root, bg="#0b63b8", height=64)
header.pack(fill="x")
lbl_title = tk.Label(header, text="  Smart Study Planner", fg="white", bg="#0b63b8",
                     font=("Segoe UI", 20, "bold"))
lbl_title.pack(pady=12, padx=10, anchor="w")

# Input area (horizontal)
input_frame = tk.Frame(root, bg="#f2f6fb")
input_frame.pack(pady=12, padx=12, fill="x")

entry_name = tk.Entry(input_frame, width=28, font=("Segoe UI", 10), bd=1, relief="solid")
entry_name.grid(row=0, column=0, padx=(6,10), sticky="w")
add_placeholder(entry_name, "Subject Name")

entry_date = tk.Entry(input_frame, width=16, font=("Segoe UI", 10), bd=1, relief="solid")
entry_date.grid(row=0, column=1, padx=(6,10), sticky="w")
add_placeholder(entry_date, "YYYY-MM-DD")

combo_diff = ttk.Combobox(input_frame, values=["Easy", "Medium", "Hard"], width=14, state="readonly", font=("Segoe UI", 10))
combo_diff.set("Select Difficulty")
combo_diff.grid(row=0, column=2, padx=(6,10))

btn_add = ttk.Button(input_frame, text="➕ Add", command=add_subject)
btn_add.grid(row=0, column=3, padx=(6,8))
btn_del = ttk.Button(input_frame, text="🗑 Delete", command=delete_subject)
btn_del.grid(row=0, column=4, padx=6)
btn_gen = ttk.Button(input_frame, text="📅 Generate", command=generate_plan)
btn_gen.grid(row=0, column=5, padx=6)
btn_chart = ttk.Button(input_frame, text="📊 Chart", command=show_chart)
btn_chart.grid(row=0, column=6, padx=(6,2))

# Hours row
hours_frame = tk.Frame(root, bg="#f2f6fb")
hours_frame.pack(pady=6)
tk.Label(hours_frame, text="Study Hours/Day:", bg="#f2f6fb", font=("Segoe UI", 10)).pack(side="left", padx=(12,8))
entry_hours = tk.Entry(hours_frame, width=6, font=("Segoe UI", 10), bd=1, relief="solid")
entry_hours.pack(side="left")
add_placeholder(entry_hours, "5")

# Table area
table_frame = tk.Frame(root, bg="#f2f6fb")
table_frame.pack(padx=12, pady=12, fill="both", expand=False)

columns = ("Subject", "Exam Date", "Difficulty")
tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=8)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center")
tree.pack(fill="both", expand=True)

# Focus label
label_focus = tk.Label(root, text="🎯 Focus Today: None", font=("Segoe UI", 12, "bold"), bg="#f2f6fb", fg="#d9534f")
label_focus.pack(pady=6)

# Output box
output_frame = tk.Frame(root, bg="#f2f6fb")
output_frame.pack(padx=12, pady=(6,12), fill="both")
text_plan = tk.Text(output_frame, height=12, width=110, bg="#eef6ea", font=("Consolas", 10), bd=1, relief="solid")
text_plan.pack(fill="both", expand=True)

# Footer
footer = tk.Frame(root, bg="#0b63b8", height=30)
footer.pack(fill="x", side="bottom")
tk.Label(footer, text=" Developed in Python | Tkinter Edition by Archit Baliyan ", bg="#0b63b8", fg="white", font=("Segoe UI", 9)).pack(pady=5)

# initial refresh
refresh_table()

# keep window centered on screen
def center_window(win):
    win.update_idletasks()
    w = win.winfo_width()
    h = win.winfo_height()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")

root.after(200, lambda: center_window(root))

root.mainloop()
