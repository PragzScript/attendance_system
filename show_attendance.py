import pandas as pd
from glob import glob
import os
import tkinter as tk
from tkinter import messagebox, RIDGE, X
import csv

def subjectchoose(text_to_speech, parent_window=None):
    def calculate_attendance():
        subject_name = tx.get().strip()
        if subject_name == "":
            t = 'Please enter the subject name.'
            text_to_speech(t)
            return

        attendance_dir = os.path.join("Attendance", subject_name)
        if not os.path.exists(attendance_dir):
            text_to_speech("No attendance records found for this subject.")
            return

        filenames = glob(os.path.join(attendance_dir, f"{subject_name}*.csv"))
        if not filenames:
            text_to_speech("No attendance CSV files found for this subject.")
            return

        try:
            dfs = [pd.read_csv(f) for f in filenames]
            df = pd.concat(dfs, ignore_index=True)
        except Exception as e:
            text_to_speech(f"Error reading CSV files: {e}")
            return

        # Find all columns that are dates
        keep_cols = ["Enrollment", "Name"]
        attendance_columns = [col for col in df.columns if col not in keep_cols]
        # Replace non-binary values or NaN with 0
        for col in attendance_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int).clip(0,1)

        df = df.groupby(keep_cols, as_index=False)[attendance_columns].sum()  # Sum all occurrences
        df["Total_Present"] = df[attendance_columns].sum(axis=1)
        df["Total_Classes"] = df[attendance_columns].count(axis=1)
        # Avoid division by zero
        df["Attendance"] = df.apply(
            lambda row: f"{0 if row['Total_Classes']==0 else int(row['Total_Present']/row['Total_Classes']*100)}%", axis=1
        )

        output_csv = os.path.join(attendance_dir, "attendance_summary.csv")
        df_to_display = df[["Enrollment", "Name", "Attendance"]]
        df_to_display.to_csv(output_csv, index=False)

        att_window = tk.Toplevel(subject)
        att_window.title(f"Attendance Summary for {subject_name}")
        att_window.configure(background="black")
        with open(output_csv) as file:
            reader = csv.reader(file)
            for r, row in enumerate(reader):
                for c, val in enumerate(row):
                    label = tk.Label(
                        att_window,
                        width=15,
                        height=1,
                        fg="yellow",
                        font=("times", 15, "bold"),
                        bg="black",
                        text=val,
                        relief=RIDGE,
                    )
                    label.grid(row=r, column=c)

    def open_folder():
        subject_name = tx.get().strip()
        if subject_name == "":
            t = "Please enter the subject name!"
            text_to_speech(t)
        else:
            attendance_dir = os.path.join("Attendance", subject_name)
            if os.path.exists(attendance_dir):
                os.startfile(attendance_dir)
            else:
                text_to_speech("No attendance folder found for this subject.")

    # Main window for input
    subject = tk.Tk() if parent_window is None else tk.Toplevel(parent_window)
    subject.title("Subject...")
    subject.geometry("580x320")
    subject.resizable(0, 0)
    subject.configure(background="black")
    tk.Label(subject, bg="black", relief=RIDGE, bd=10, font=("arial", 30)).pack(fill=X)
    tk.Label(
        subject,
        text="Which Subject of Attendance?",
        bg="black",
        fg="green",
        font=("arial", 25),
    ).place(x=100, y=12)

    tk.Label(
        subject,
        text="Enter Subject",
        width=10,
        height=2,
        bg="black",
        fg="yellow",
        bd=5,
        relief=RIDGE,
        font=("times new roman", 15),
    ).place(x=50, y=100)

    tx = tk.Entry(
        subject,
        width=15,
        bd=5,
        bg="black",
        fg="yellow",
        relief=RIDGE,
        font=("times", 30, "bold"),
    )
    tx.place(x=190, y=100)

    tk.Button(
        subject,
        text="View Attendance",
        command=calculate_attendance,
        bd=7,
        font=("times new roman", 15),
        bg="black",
        fg="yellow",
        height=2,
        width=12,
        relief=RIDGE,
    ).place(x=195, y=170)

    tk.Button(
        subject,
        text="Check Sheets",
        command=open_folder,
        bd=7,
        font=("times new roman", 15),
        bg="black",
        fg="yellow",
        height=2,
        width=10,
        relief=RIDGE,
    ).place(x=360, y=170)

    subject.mainloop()

def main():
    """Main function to start the attendance viewing system"""
    try:
        subjectchoose(True)  # Enable text-to-speech
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start attendance viewer: {e}")

if __name__ == "__main__":
    main()
