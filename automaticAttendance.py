import tkinter as tk
from tkinter import messagebox, RIDGE
import os
import cv2
import csv
import pandas as pd
import numpy as np
import threading
import time
import datetime
import os
from PIL import Image
from timetable import Timetable

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
haarcasecade_path = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
trainimagelabel_path = os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml")
trainimage_path = os.path.join(BASE_DIR, "TrainingImage")
studentdetail_path = os.path.join(BASE_DIR, "StudentDetails", "studentdetails.csv")
attendance_path = os.path.join(BASE_DIR, "Attendance")

# Initialize timetable with your actual 7th semester schedule
timetable = Timetable("seventh_semester_timetable.csv")

# Test mode toggle from environment; default OFF
ALLOW_ATTENDANCE_ANYTIME = os.environ.get("TEST_MODE", "0") == "1"

def _build_test_class_info(subject_name: str):
    return {
        "Subject": subject_name,
        "Day": datetime.datetime.now().strftime("%A"),
        "Start_Time": datetime.datetime.now().strftime("%H:%M"),
        "End_Time": (datetime.datetime.now() + datetime.timedelta(hours=1)).strftime("%H:%M"),
        "Room": "N/A",
        "Teacher": "N/A",
        "Time_Remaining": "Test mode - no time limit",
    }

for folder in [
    trainimage_path,
    os.path.dirname(trainimagelabel_path),
    os.path.dirname(studentdetail_path),
    attendance_path,
]:
    if not os.path.exists(folder):
        os.makedirs(folder)

def initialize_camera():
    """
    Robust camera initialization that works with different OpenCV versions
    and camera backends
    """
    camera = None
    
    # First, try to release any existing camera instances
    try:
        temp_cap = cv2.VideoCapture(0)
        if temp_cap.isOpened():
            temp_cap.release()
            time.sleep(0.5)  # Give time for camera to be released
    except:
        pass
    
    # Fast path: try the simplest default that often works
    try:
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            print("Camera initialized with default (index 0)")
            return camera
        else:
            camera.release()
            time.sleep(0.2)
    except Exception as e:
        print(f"Default open failed: {e}")
        try:
            camera.release()
        except:
            pass
        time.sleep(0.2)

    # Try different camera indices and backends - check if attributes exist first
    camera_indices = [0, 1, 2, 3]
    backends = []
    
    # Check which OpenCV constants are available and build candidate list
    if hasattr(cv2, 'CAP_DSHOW'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_DSHOW))  # Windows DirectShow
    if hasattr(cv2, 'CAP_MSMF'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_MSMF))   # Windows Media Foundation
    if hasattr(cv2, 'CAP_ANY'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_ANY))    # Auto-detect
    if hasattr(cv2, 'CAP_V4L2'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_V4L2))   # Linux Video4Linux2
    
    # Always try default backend for each index
    for idx in camera_indices:
        backends.append((idx, None))  # Default
    
    print(f"Available camera candidates: {backends}")
    
    for camera_index, backend in backends:
        try:
            if backend is not None:
                camera = cv2.VideoCapture(camera_index, backend)
            else:
                camera = cv2.VideoCapture(camera_index)
            
            if camera.isOpened():
                print(f"Camera initialized successfully on index {camera_index} with backend: {backend}")
                return camera
            else:
                camera.release()
                time.sleep(0.2)
        except Exception as e:
            print(f"Failed to initialize camera on index {camera_index} with backend {backend}: {e}")
            if camera is not None:
                camera.release()
            time.sleep(0.2)
            continue
    
    # If all backends fail, try the simplest approach
    try:
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            print("Camera initialized with default backend")
            return camera
    except Exception as e:
        print(f"Failed to initialize camera with default backend: {e}")
    
    return None

def check_class_time(subject):
    """Check if it's currently class time for the given subject"""
    if ALLOW_ATTENDANCE_ANYTIME:
        return True
    return timetable.is_class_time(subject)

def get_current_class_info():
    """Get information about the currently active class"""
    return timetable.get_current_class()

def subjectChoose(text_to_speech):
    """Subject selection with timetable validation"""
    def check_timetable_and_attendance():
        # Read selected subject
        sub = sub_var.get().strip()
        # Check current timetable status
        current_class = get_current_class_info()
        
        if ALLOW_ATTENDANCE_ANYTIME:
            # In test mode, bypass time restriction but enforce subject must be from today's timetable
            today_schedule = timetable.get_today_schedule()
            todays_subjects = [c['Subject'].lower() for c in today_schedule]
            if sub.lower() not in todays_subjects:
                messagebox.showwarning(
                    "Invalid Subject",
                    "In Test Mode, select a subject from today's timetable (seventh_semester_timetable.csv)."
                )
                return
            # Build class_info from today's schedule (first matching occurrence)
            matched = next((c for c in today_schedule if c['Subject'].lower() == sub.lower()), None)
            if matched is None:
                messagebox.showwarning("Subject Not Found", "Subject not found in today's timetable.")
                return
            class_info = {
                **matched,
                'Day': datetime.datetime.now().strftime("%A"),
                'Time_Remaining': 'Test mode - no time limit'
            }
            start_attendance(sub, class_info)
            return
        
        # Normal mode: enforce timetable
        if not current_class:
            messagebox.showwarning(
                "No Class in Session", 
                "There is no class currently in session.\n\n"
                "Please check the timetable and try again during class hours."
            )
            return
        
        # Validate subject matches current class
        if current_class['Subject'].lower() != sub.lower():
            messagebox.showwarning(
                "Subject Mismatch",
                f"Currently in session: {current_class['Subject']}\n"
                f"Selected subject: {sub}\n\n"
                "Attendance can only be marked for the currently active class."
            )
            return
        
        # Check if there's enough time left in class
        time_remaining = current_class['Time_Remaining']
        if "Class ended" in time_remaining:
            messagebox.showwarning(
                "Class Ended",
                "This class has already ended.\n"
                "Attendance cannot be marked after class time."
            )
            return
        
        # Proceed with attendance
        start_attendance(sub, current_class)
    
    def start_attendance(subject, class_info):
        """Start the attendance process"""
        # Create attendance window
        attendance_window = tk.Toplevel()
        attendance_window.title(f"Attendance - {subject}")
        attendance_window.geometry("600x400")
        attendance_window.configure(bg="#1c1c1c")
        
        # Class information
        info_frame = tk.Frame(attendance_window, bg="#2c2c2c", relief="ridge", bd=2)
        info_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(
            info_frame,
            text=f"📚 {subject} - {class_info['Day']}",
            bg="#2c2c2c",
            fg="white",
            font=("Verdana", 14, "bold")
        ).pack(pady=5)
        
        tk.Label(
            info_frame,
            text=f"⏰ {class_info['Start_Time']} - {class_info['End_Time']} | 🏠 {class_info['Room']}",
            bg="#2c2c2c",
            fg="lightblue",
            font=("Verdana", 12)
        ).pack(pady=5)
        
        tk.Label(
            info_frame,
            text=f"👨‍🏫 {class_info['Teacher']}",
            bg="#2c2c2c",
            fg="lightgreen",
            font=("Verdana", 12)
        ).pack(pady=5)
        
        # Time remaining
        time_label = tk.Label(
            info_frame,
            text=f"⏳ Time remaining: {class_info['Time_Remaining']}",
            bg="#2c2c2c",
            fg="yellow",
            font=("Verdana", 12, "bold")
        )
        time_label.pack(pady=5)
        
        # Update time remaining
        def update_time():
            if ALLOW_ATTENDANCE_ANYTIME:
                time_label.config(text="⏳ Time remaining: Test mode - no time limit")
                return
            current_class = get_current_class_info()
            if current_class and current_class['Subject'].lower() == subject.lower():
                time_label.config(text=f"⏳ Time remaining: {current_class['Time_Remaining']}")
                if "Class ended" not in current_class['Time_Remaining']:
                    attendance_window.after(1000, update_time)  # Update every second
                else:
                    time_label.config(text="⏰ Class ended - Attendance closed", fg="red")
            else:
                time_label.config(text="❌ Class no longer in session", fg="red")
        
        update_time()
        
        # Start attendance button
        tk.Button(
            attendance_window,
            text="🎥 Start Face Recognition Attendance",
            command=lambda: start_face_recognition(subject, class_info, attendance_window),
            bg="#4CAF50",
            fg="white",
            font=("Verdana", 14, "bold"),
            width=30,
            height=2
        ).pack(pady=20)
        
        # Instructions
        instruction_frame = tk.Frame(attendance_window, bg="#1c1c1c")
        instruction_frame.pack(fill="x", padx=20)
        
        tk.Label(
            instruction_frame,
            text="📋 Instructions:",
            bg="#1c1c1c",
            fg="white",
            font=("Verdana", 12, "bold")
        ).pack(anchor="w")
        
        instructions = [
            "1. Click 'Start Face Recognition Attendance'",
            "2. Camera will open for face detection",
            "3. Students look at camera to mark attendance",
            "4. Attendance is automatically saved",
            "5. Only students registered in the system will be marked present"
        ]
        
        for instruction in instructions:
            tk.Label(
                instruction_frame,
                text=instruction,
                bg="#1c1c1c",
                fg="lightgray",
                font=("Verdana", 10)
            ).pack(anchor="w", padx=20)
    
    # Subject selection window
    subject = tk.Tk()
    subject.title("Subject Selection")
    subject.geometry("400x300")
    subject.configure(bg="#1c1c1c")
    
    # Title
    tk.Label(
        subject,
        text="📚 Select Subject for Attendance",
        bg="#1c1c1c",
        fg="white",
        font=("Verdana", 16, "bold")
    ).pack(pady=20)
    
    # Current timetable status
    current_class = get_current_class_info()
    if ALLOW_ATTENDANCE_ANYTIME:
        status_text = "🧪 Test mode enabled: Attendance allowed anytime"
        status_color = "lightgreen"
    else:
        if current_class:
            status_text = f"✅ Currently in: {current_class['Subject']}\n⏰ {current_class['Time_Remaining']} remaining"
            status_color = "lightgreen"
        else:
            status_text = "❌ No class currently in session"
            status_color = "red"
    
    status_label = tk.Label(
        subject,
        text=status_text,
        bg="#1c1c1c",
        fg=status_color,
        font=("Verdana", 12),
        wraplength=350
    )
    status_label.pack(pady=10)
    
    # Subject entry
    tk.Label(
        subject,
        text="Enter Subject Name:",
        bg="#1c1c1c",
        fg="white",
        font=("Verdana", 12)
    ).pack(pady=10)
    
    sub_var = tk.StringVar()
    sub_entry = tk.Entry(
        subject,
        textvariable=sub_var,
        width=30,
        font=("Verdana", 12)
    )
    sub_entry.pack(pady=5)
    
    # Quick subject buttons based on current class
    if current_class:
        tk.Button(
            subject,
            text=f"🎯 Use Current Class: {current_class['Subject']}",
            command=lambda: [sub_var.set(current_class['Subject']), check_timetable_and_attendance()],
            bg="#2196F3",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=25
        ).pack(pady=10)
    
    # Manual subject entry
    tk.Button(
        subject,
        text="📝 Enter Subject Manually",
        command=lambda: check_timetable_and_attendance() if sub_var.get().strip() else messagebox.showwarning("Warning", "Please enter a subject name"),
        bg="#4CAF50",
        fg="white",
        font=("Verdana", 12, "bold"),
        width=20
    ).pack(pady=10)
    
    # View timetable button
    tk.Button(
        subject,
        text="📅 View Timetable",
        command=lambda: os.system("python timetable_manager.py"),
        bg="#FF9800",
        fg="white",
        font=("Verdana", 12, "bold"),
        width=20
    ).pack(pady=10)
    
    # Close button
    tk.Button(
        subject,
        text="❌ Close",
        command=subject.quit,
        bg="#f44336",
        fg="white",
        font=("Verdana", 12, "bold"),
        width=15
    ).pack(pady=10)
    
    subject.mainloop()

def start_face_recognition(subject, class_info, attendance_window):
    """Start the face recognition attendance process"""
    # Close the attendance window
    attendance_window.destroy()
    
    # Check if class is still in session
    if not ALLOW_ATTENDANCE_ANYTIME:
        if not check_class_time(subject):
            messagebox.showwarning(
                "Class Ended",
                "This class has ended. Attendance cannot be marked."
            )
            return
    
    # Start the face recognition process
    # (This will be the existing attendance logic)
    # For now, we'll show a message
    messagebox.showinfo(
        "Starting Attendance",
        f"Starting face recognition attendance for {subject}\n\n"
        f"Class: {class_info['Subject']}\n"
        f"Time: {class_info['Start_Time']} - {class_info['End_Time']}\n"
        f"Room: {class_info['Room']}"
    )
    
    # Here you would call your existing face recognition code
    # For now, we'll just show the message

def main():
    """Main function to start the attendance system"""
    try:
        subjectChoose(True)  # Enable text-to-speech
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start attendance system: {e}")

if __name__ == "__main__":
    main()
