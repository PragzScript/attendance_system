import tkinter as tk
import os
import csv
import pandas as pd
import datetime
import time
import subprocess
import sys

# Path Setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
manual_attendance_path = os.path.join(BASE_DIR, "Attendance(Manually)")

if not os.path.exists(manual_attendance_path):
    os.makedirs(manual_attendance_path)

def manually_fill():
    # Session variables
    records = {}
    index = 0
    ts = time.time()
    Date = datetime.datetime.fromtimestamp(ts).strftime("%Y_%m_%d")
    timeStamp = datetime.datetime.fromtimestamp(ts).strftime("%H:%M:%S")
    Hour, Minute, Second = timeStamp.split(":")

    sb = tk.Tk()
    sb.title("Enter subject name...")
    sb.geometry("580x320")
    sb.configure(background="snow")

    def err_screen_for_subject():
        ec = tk.Toplevel(sb)
        ec.geometry("300x100")
        ec.title("Warning!!")
        ec.configure(background="snow")
        tk.Label(
            ec,
            text="Please enter subject name!!!",
            fg="red",
            bg="white",
            font=("times", 16, "bold"),
        ).pack()
        tk.Button(
            ec, text="OK", command=ec.destroy, fg="black", bg="lawn green",
            width=9, height=1, activebackground="Red", font=("times", 15, "bold"),
        ).place(x=90, y=50)

    def fill_attendance():
        subb = SUB_ENTRY.get().strip()
        if subb == "":
            err_screen_for_subject()
        else:
            sb.destroy()
            MFW = tk.Tk()
            MFW.title(f"Manual Attendance of {subb}")
            MFW.geometry("880x470")
            MFW.configure(background="snow")

            def err_screen1():
                errsc2 = tk.Toplevel(MFW)
                errsc2.geometry("330x100")
                errsc2.title("Warning!!")
                errsc2.configure(background="snow")
                tk.Label(
                    errsc2,
                    text="Please enter Student & Enrollment!!!",
                    fg="red",
                    bg="white",
                    font=("times", 16, "bold"),
                ).pack()
                tk.Button(
                    errsc2, text="OK", command=errsc2.destroy, fg="black", bg="lawn green",
                    width=9, height=1, activebackground="Red", font=("times", 15, "bold"),
                ).place(x=90, y=50)

            def testVal(inStr, acttyp):
                if acttyp == "1":  # insert
                    return inStr.isdigit()
                return True

            ENR_ENTRY = tk.Entry(
                MFW, width=20, validate="key", bg="yellow", fg="red",
                font=("times", 23, "bold")
            )
            ENR_ENTRY["validatecommand"] = (ENR_ENTRY.register(testVal), "%P", "%d")
            ENR_ENTRY.place(x=290, y=105)

            STUDENT_ENTRY = tk.Entry(
                MFW, width=20, bg="yellow", fg="red", font=("times", 23, "bold")
            )
            STUDENT_ENTRY.place(x=290, y=205)

            Notifi = tk.Label(
                MFW, text="", bg="Green", fg="white",
                width=33, height=2, font=("times", 19, "bold"),
            )
            Notifi.place(x=180, y=380)

            def remove_enr():
                ENR_ENTRY.delete(0, "end")

            def remove_student():
                STUDENT_ENTRY.delete(0, "end")

            def enter_data_DB():
                nonlocal index
                ENROLLMENT = ENR_ENTRY.get().strip()
                STUDENT = STUDENT_ENTRY.get().strip()
                if ENROLLMENT == "" or STUDENT == "":
                    err_screen1()
                    return
                if any(str(entry["Enrollment"]) == str(ENROLLMENT) for entry in records.values()):
                    Notifi.configure(
                        text=f"Enrollment {ENROLLMENT} already entered!",
                        bg="red", fg="white", width=33, font=("times", 19, "bold"),
                    )
                    return
                records[index] = {"Enrollment": ENROLLMENT, "Name": STUDENT, Date: 1}
                index += 1
                remove_enr()
                remove_student()
                Notifi.configure(
                    text=f"Entry saved for {STUDENT} ({ENROLLMENT})",
                    bg="green", fg="white", width=33, font=("times", 19, "bold"),
                )

            def create_csv():
                if not records:
                    Notifi.configure(
                        text="No data to save!", bg="red", fg="white",
                        width=33, font=("times", 19, "bold"),
                    )
                    return
                df = pd.DataFrame.from_dict(records, orient='index')
                cols = ["Enrollment", "Name", Date]
                df = df[cols]
                csv_name = f"{subb}_{Date}_{Hour}-{Minute}-{Second}.csv"
                csv_full_path = os.path.join(manual_attendance_path, csv_name)
                df.to_csv(csv_full_path, index=False)
                Notifi.configure(
                    text="CSV created Successfully",
                    bg="Green", fg="white", width=33, font=("times", 19, "bold"),
                )

            def attf():
                # Open the Attendance(Manually) folder in file explorer
                if os.name == 'nt':
                    os.startfile(manual_attendance_path)
                elif os.name == 'posix':
                    opener = 'open' if sys.platform == 'darwin' else 'xdg-open'
                    subprocess.Popen([opener, manual_attendance_path])

            # Layout
            tk.Label(
                MFW, text="Enter Enrollment", width=15, height=2, fg="white", bg="blue2",
                font=("times", 15, "bold")
            ).place(x=30, y=100)
            tk.Label(
                MFW, text="Enter Student Name", width=15, height=2, fg="white", bg="blue2",
                font=("times", 15, "bold")
            ).place(x=30, y=200)

            tk.Button(
                MFW, text="Clear", command=remove_enr, fg="black", bg="deep pink",
                width=10, height=1, activebackground="Red", font=("times", 15, "bold"),
            ).place(x=690, y=100)

            tk.Button(
                MFW, text="Clear", command=remove_student, fg="black", bg="deep pink",
                width=10, height=1, activebackground="Red", font=("times", 15, "bold"),
            ).place(x=690, y=200)

            tk.Button(
                MFW, text="Enter Data", command=enter_data_DB, fg="black", bg="lime green",
                width=20, height=2, activebackground="Red", font=("times", 15, "bold"),
            ).place(x=170, y=300)

            tk.Button(
                MFW, text="Convert to CSV", command=create_csv, fg="black", bg="red",
                width=20, height=2, activebackground="Red", font=("times", 15, "bold"),
            ).place(x=570, y=300)

            tk.Button(
                MFW, text="Check Sheets", command=attf, fg="black", bg="lawn green",
                width=12, height=1, activebackground="Red", font=("times", 14, "bold"),
            ).place(x=730, y=410)

            MFW.mainloop()

    # Start/Toplevel window
    tk.Label(
        sb, text="Enter Subject",
        width=15, height=2, fg="white", bg="blue2", font=("times", 15, "bold")
    ).place(x=30, y=100)

    SUB_ENTRY = tk.Entry(
        sb, width=20, bg="yellow", fg="red", font=("times", 23, "bold")
    )
    SUB_ENTRY.place(x=250, y=105)

    tk.Button(
        sb, text="Fill Attendance", command=fill_attendance,
        fg="white", bg="deep pink", width=20, height=2,
        activebackground="Red", font=("times", 15, "bold"),
    ).place(x=250, y=160)

    sb.mainloop()
