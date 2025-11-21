#!/usr/bin/env python3
"""
🎯 Attendance Management System - Main Application Entry Point
A comprehensive face recognition-based attendance system with timetable integration
"""

import tkinter as tk
from tkinter import messagebox, ttk
import os
import sys
import threading
import subprocess
from PIL import Image, ImageTk
import datetime
import csv

class AttendanceSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("🎯 Attendance Management System")
        self.root.geometry("1000x800")
        self.root.configure(bg="#1c1c1c")
        self.root.resizable(True, True)
        
        # App state
        self.test_mode = False
        
        # Set window icon if available
        try:
            if os.path.exists("AMS.ico"):
                self.root.iconbitmap("AMS.ico")
        except:
            pass
        
        self.setup_ui()
        self.check_system_status()
        
        # Bind cleanup when window is closed
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        """Setup the main user interface"""
        # Create main canvas and scrollbar
        self.canvas = tk.Canvas(self.root, bg="#1c1c1c")
        self.scrollbar = tk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#1c1c1c")
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # Pack canvas and scrollbar
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Add keyboard shortcuts
        self.root.bind('<Control-q>', lambda e: self.on_closing())
        self.root.bind('<F1>', lambda e: self.show_help())
        
        # Title Frame
        title_frame = tk.Frame(self.scrollable_frame, bg="#2c2c2c", relief="ridge", bd=3)
        title_frame.pack(fill="x", padx=20, pady=10)
        
        title_label = tk.Label(
            title_frame,
            text="🎯 Attendance Management System",
            bg="#2c2c2c",
            fg="#00ff88",
            font=("Verdana", 24, "bold")
        )
        title_label.pack(pady=15)

        # Test mode toggle (top-right corner)
        toggle_frame = tk.Frame(title_frame, bg="#2c2c2c")
        toggle_frame.pack(side=tk.RIGHT, padx=10, pady=10)
        
        self.test_mode_var = tk.BooleanVar(value=False)
        def on_toggle():
            self.test_mode = bool(self.test_mode_var.get())
            state_text = "ON" if self.test_mode else "OFF"
            try:
                messagebox.showinfo("Test Mode", f"Test Mode is now {state_text}.")
            except Exception:
                pass
            # reflect in status label
            try:
                current_text = self.status_label.cget("text")
            except Exception:
                current_text = ""
            flag = "🧪 TestMode:ON" if self.test_mode else "🧪 TestMode:OFF"
            if current_text:
                # replace or append
                parts = [p for p in current_text.split(" | ") if not p.startswith("🧪 TestMode:")]
                parts.append(flag)
                self.status_label.config(text=" | ".join(parts))
        
        tk.Checkbutton(
            toggle_frame,
            text="🧪 Test Mode",
            variable=self.test_mode_var,
            command=on_toggle,
            bg="#2c2c2c",
            fg="#ffffff",
            selectcolor="#2c2c2c",
            font=("Verdana", 10, "bold")
        ).pack(side=tk.RIGHT)
        
        subtitle_label = tk.Label(
            title_frame,
            text="Face Recognition • Timetable Integration • Smart Analytics",
            bg="#2c2c2c",
            fg="#ffffff",
            font=("Verdana", 12)
        )
        subtitle_label.pack(pady=(0, 15))
        
        # Quick Navigation Frame
        nav_frame = tk.Frame(self.scrollable_frame, bg="#1c1c1c")
        nav_frame.pack(fill="x", padx=20, pady=5)
        
        nav_label = tk.Label(
            nav_frame,
            text="🚀 Quick Access:",
            bg="#1c1c1c",
            fg="#00ff88",
            font=("Verdana", 10, "bold")
        )
        nav_label.pack(side=tk.LEFT)
        
        # Quick access buttons
        quick_buttons = [
            ("📸 Register", self.register_student),
            ("🤖 Train", self.train_model),
            ("📊 Attendance", self.take_attendance),
            ("📈 Reports", self.view_attendance),
            ("📅 Timetable", self.timetable_manager)
        ]
        
        for text, command in quick_buttons:
            btn = tk.Button(
                nav_frame,
                text=text,
                command=command,
                bg="#333333",
                fg="white",
                font=("Verdana", 9),
                width=12,
                height=1
            )
            btn.pack(side=tk.LEFT, padx=2)
        
        # Status Frame
        status_frame = tk.Frame(self.scrollable_frame, bg="#2c2c2c", relief="ridge", bd=2)
        status_frame.pack(fill="x", padx=20, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="🔄 Checking system status...",
            bg="#2c2c2c",
            fg="#ffff00",
            font=("Verdana", 11),
            wraplength=800
        )
        self.status_label.pack(pady=10)
        
        # Main Buttons Frame
        main_frame = tk.Frame(self.scrollable_frame, bg="#1c1c1c")
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Core Functions Section
        core_frame = tk.LabelFrame(
            main_frame,
            text="🎯 Core Functions",
            bg="#1c1c1c",
            fg="#00ff88",
            font=("Verdana", 14, "bold"),
            relief="ridge",
            bd=2
        )
        core_frame.pack(fill="x", pady=(0, 15))
        
        # Core buttons grid
        core_buttons = [
            ("📸 Register New Student", self.register_student, "#4CAF50"),
            ("🤖 Train Face Recognition Model", self.train_model, "#2196F3"),
            ("📊 Take Attendance", self.take_attendance, "#FF9800"),
            ("📈 View Attendance Reports", self.view_attendance, "#9C27B0")
        ]
        
        for i, (text, command, color) in enumerate(core_buttons):
            btn = tk.Button(
                core_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Verdana", 12, "bold"),
                width=25,
                height=2,
                relief="raised",
                bd=3
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
        
        core_frame.grid_columnconfigure(0, weight=1)
        core_frame.grid_columnconfigure(1, weight=1)
        
        # Advanced Features Section
        advanced_frame = tk.LabelFrame(
            main_frame,
            text="🚀 Advanced Features",
            bg="#1c1c1c",
            fg="#00ff88",
            font=("Verdana", 14, "bold"),
            relief="ridge",
            bd=2
        )
        advanced_frame.pack(fill="x", pady=(0, 15))
        
        # Advanced buttons grid
        advanced_buttons = [
            ("📅 Timetable Manager", self.timetable_manager, "#607D8B"),
            ("🎓 Seventh Semester Schedule", self.view_timetable, "#795548"),
            ("📹 Video Capture System", self.video_system, "#E91E63"),
            ("👥 Face Extraction Tool", self.face_extraction, "#3F51B5")
        ]
        
        for i, (text, command, color) in enumerate(advanced_buttons):
            btn = tk.Button(
                advanced_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Verdana", 11, "bold"),
                width=25,
                height=2,
                relief="raised",
                bd=3
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
        
        advanced_frame.grid_columnconfigure(0, weight=1)
        advanced_frame.grid_columnconfigure(1, weight=1)
        
        # Utility Section
        utility_frame = tk.LabelFrame(
            main_frame,
            text="🔧 System Utilities",
            bg="#1c1c1c",
            fg="#00ff88",
            font=("Verdana", 14, "bold"),
            relief="ridge",
            bd=2
        )
        utility_frame.pack(fill="x", pady=(0, 15))
        
        # Utility buttons
        utility_buttons = [
            ("📋 Manual Attendance Entry", self.manual_attendance, "#FF5722"),
            ("🔍 Admin Review Interface", self.admin_review, "#673AB7"),
            ("📊 View Extracted Faces", self.view_faces, "#009688"),
            ("❓ Help & Documentation", self.show_help, "#607D8B")
        ]
        
        for i, (text, command, color) in enumerate(utility_buttons):
            btn = tk.Button(
                utility_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Verdana", 11, "bold"),
                width=25,
                height=2,
                relief="raised",
                bd=3
            )
            btn.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
        
        utility_frame.grid_columnconfigure(0, weight=1)
        utility_frame.grid_columnconfigure(1, weight=1)
        
        # Footer
        footer_frame = tk.Frame(self.scrollable_frame, bg="#1c1c1c")
        footer_frame.pack(fill="x", padx=20, pady=10)
        
        footer_label = tk.Label(
            footer_frame,
            text="🎓 Seventh Semester Computer Science • Face Recognition Attendance System",
            bg="#1c1c1c",
            fg="#888888",
            font=("Verdana", 10)
        )
        footer_label.pack()
    
    def check_system_status(self):
        """Check the status of various system components"""
        def status_check():
            status_messages = []
            
            # Check required directories
            required_dirs = [
                "TrainingImage",
                "TrainingImageLabel", 
                "StudentDetails",
                "Attendance"
            ]
            
            for dir_name in required_dirs:
                if os.path.exists(dir_name):
                    status_messages.append(f"✅ {dir_name} directory exists")
                else:
                    status_messages.append(f"⚠️ {dir_name} directory missing")
            
            # Check required files
            required_files = [
                "haarcascade_frontalface_default.xml",
                "seventh_semester_timetable.csv"
            ]
            
            for file_name in required_files:
                if os.path.exists(file_name):
                    status_messages.append(f"✅ {file_name} found")
                else:
                    status_messages.append(f"⚠️ {file_name} missing")
            
            # Check training data
            if os.path.exists("TrainingImageLabel/Trainner.yml"):
                status_messages.append("✅ Face recognition model trained")
            else:
                status_messages.append("⚠️ Face recognition model not trained")
            
            # Check student data
            if os.path.exists("StudentDetails/studentdetails.csv"):
                status_messages.append("✅ Student database exists")
            else:
                status_messages.append("⚠️ Student database empty")
            
            # Update status label
            status_text = " | ".join(status_messages)
            self.status_label.config(text=status_text)
        
        # Run status check in background
        threading.Thread(target=status_check, daemon=True).start()
    
    def on_closing(self):
        """Clean up when window is closed"""
        try:
            self.canvas.unbind_all("<MouseWheel>")
        except:
            pass
        self.root.destroy()
    
    def register_student(self):
        """Launch student registration interface"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "takeImage.py"], env=env)
            messagebox.showinfo("Success", "Student registration window opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open registration: {e}")
    
    def train_model(self):
        """Launch model training interface"""
        try:
            subprocess.Popen([sys.executable, "trainImage.py"])
            messagebox.showinfo("Success", "Model training window opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open training: {e}")
    
    def take_attendance(self):
        """Launch attendance taking interface"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "automaticAttendance.py"], env=env)
            messagebox.showinfo("Success", "Attendance system opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open attendance: {e}")
    
    def view_attendance(self):
        """Launch attendance viewing interface"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "show_attendance.py"], env=env)
            messagebox.showinfo("Success", "Attendance reports window opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open reports: {e}")
    
    def timetable_manager(self):
        """Launch timetable management interface"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "timetable_manager.py"], env=env)
            messagebox.showinfo("Success", "Timetable manager opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open timetable manager: {e}")
    
    def view_timetable(self):
        """Launch timetable viewer"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "seventh_semester_timetable_viewer_fixed.py"], env=env)
            messagebox.showinfo("Success", "Timetable viewer opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open timetable viewer: {e}")
    
    def video_system(self):
        """Open quick entry/exit video capture controller"""
        try:
            # Lazy imports
            from video_capture_system import VideoCaptureSystem
            from timetable import Timetable
        except Exception as e:
            messagebox.showerror("Error", f"Unable to import video or timetable modules: {e}")
            return

        controller = tk.Toplevel(self.root)
        controller.title("Quick Video Attendance")
        controller.geometry("420x360")
        controller.configure(bg="#1c1c1c")

        # State
        vc_system = VideoCaptureSystem()
        entry_session_meta = {"started": False, "session_id": None, "start_time": None}
        exit_session_meta = {"started": False, "session_id": None, "start_time": None}

        # Determine subject from timetable automatically
        tt = Timetable("seventh_semester_timetable.csv")
        chosen_subject = ""
        chosen_info = None
        try:
            current_class = tt.get_current_class()
            if current_class:
                chosen_subject = current_class.get('Subject', '')
                chosen_info = current_class
            else:
                today_schedule = tt.get_today_schedule() if hasattr(tt, 'get_today_schedule') else []
                if today_schedule:
                    chosen_info = today_schedule[0]
                    chosen_subject = chosen_info.get('Subject', '')
        except Exception:
            chosen_subject = ""
            chosen_info = None

        tk.Label(controller, text="Subject (auto from timetable)", bg="#1c1c1c", fg="white", font=("Verdana", 11, "bold")).pack(pady=(12, 4))
        subject_value_lbl = tk.Label(controller, text=(chosen_subject or "Not available"), bg="#1c1c1c", fg="#00ff88", font=("Verdana", 12, "bold"))
        subject_value_lbl.pack(pady=4)

        # Door camera mode: no per-student input required

        # Status
        status_lbl = tk.Label(controller, text="Ready", bg="#1c1c1c", fg="#ffff00", font=("Verdana", 10), wraplength=380)
        status_lbl.pack(pady=10)

        def write_pending_attendance(entry_time: datetime.datetime, exit_time: datetime.datetime, subject: str, enrollment: str, name: str):
            try:
                os.makedirs("AttendancePending", exist_ok=True)
                pending_csv = os.path.join("AttendancePending", "pending.csv")
                file_exists = os.path.exists(pending_csv)
                with open(pending_csv, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    if not file_exists:
                        writer.writerow(["Date", "Subject", "Enrollment", "Name", "EntryTime", "ExitTime", "DurationMinutes", "Status"])
                    duration_min = max(0, int((exit_time - entry_time).total_seconds() // 60))
                    writer.writerow([
                        entry_time.strftime("%Y-%m-%d"),
                        subject,
                        enrollment,
                        name,
                        entry_time.strftime("%H:%M:%S"),
                        exit_time.strftime("%H:%M:%S"),
                        duration_min,
                        "Pending"
                    ])
                return True
            except Exception as e:
                messagebox.showerror("Error", f"Failed to write pending attendance: {e}")
                return False

        def on_capture_click():
            subj = (chosen_subject or "").strip()
            if not subj:
                messagebox.showwarning("No Subject Found", "No subject found in today's timetable. Please update the timetable and try again.")
                return

            # First click → Entry recording
            if not entry_session_meta["started"]:
                status_lbl.config(text=f"🎥 Starting ENTRY recording for {subj}. Press 'q' in the video window to stop.")
                started = vc_system.start_video_capture(subj, class_type="entry")
                if started:
                    entry_session_meta["started"] = True
                    entry_session_meta["session_id"] = vc_system.current_session["session_id"] if vc_system.current_session else None
                    entry_session_meta["start_time"] = vc_system.current_session["start_time"] if vc_system.current_session else datetime.datetime.now()
                    capture_btn.config(text="Start EXIT Recording")
                else:
                    status_lbl.config(text="❌ Failed to start entry recording.")
                return

            # Second click → Exit recording, then compute gap and write pending
            if entry_session_meta["started"] and not exit_session_meta["started"]:
                status_lbl.config(text=f"🎥 Starting EXIT recording for {subj}. Press 'q' to stop.")
                started = vc_system.start_video_capture(subj, class_type="exit")
                if started:
                    exit_session_meta["started"] = True
                    exit_session_meta["session_id"] = vc_system.current_session["session_id"] if vc_system.current_session else None
                    exit_session_meta["start_time"] = vc_system.current_session["start_time"] if vc_system.current_session else datetime.datetime.now()

                    # Compute time gap using start times as proxy (end time will be slightly later)
                    entry_time = entry_session_meta["start_time"]
                    exit_time = exit_session_meta["start_time"]
                    name = ""
                    enrollment = ""
                    ok = write_pending_attendance(entry_time, exit_time, subj, enrollment, name)
                    if ok:
                        status_lbl.config(text=f"✅ Pending attendance recorded for {subj}. Duration: {max(0, int((exit_time-entry_time).total_seconds()//60))} minutes.")
                        messagebox.showinfo("Recorded", "Pending attendance created for admin review.")
                    capture_btn.config(state=tk.DISABLED)
                else:
                    status_lbl.config(text="❌ Failed to start exit recording.")

        capture_btn = tk.Button(controller, text="Start ENTRY Recording", command=on_capture_click, bg="#E91E63", fg="white", font=("Verdana", 12, "bold"))
        capture_btn.pack(pady=16)

        tk.Label(controller, text="Tip: Press 'q' in camera window to stop early", bg="#1c1c1c", fg="#bbbbbb", font=("Verdana", 9)).pack(pady=(0,10))
    
    def face_extraction(self):
        """Launch face extraction tool"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "face_extraction_system.py"], env=env)
            messagebox.showinfo("Success", "Face extraction tool opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open face extraction: {e}")
    
    def manual_attendance(self):
        """Launch manual attendance entry"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "takemanually.py"], env=env)
            messagebox.showinfo("Success", "Manual attendance entry opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open manual entry: {e}")
    
    def admin_review(self):
        """Launch admin review interface"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "admin_review_interface.py"], env=env)
            messagebox.showinfo("Success", "Admin review interface opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open admin interface: {e}")
    
    def view_faces(self):
        """Launch face viewing tool"""
        try:
            env = os.environ.copy()
            if self.test_mode:
                env["TEST_MODE"] = "1"
            else:
                env.pop("TEST_MODE", None)
            subprocess.Popen([sys.executable, "view_extracted_faces.py"], env=env)
            messagebox.showinfo("Success", "Face viewer opened!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open face viewer: {e}")
    
    def show_help(self):
        """Show help and documentation"""
        help_text = """
🎯 Attendance Management System - Help

🖱️ INTERFACE CONTROLS:
- Scroll with mouse wheel to see all features
- Use Quick Access buttons at the top for common tasks
- Press Ctrl+Q to quit or F1 for help
- All features are now accessible with scrolling

📋 QUICK START GUIDE:
1. Register New Student - Add students to the system
2. Train Face Recognition Model - Train the AI model
3. Take Attendance - Mark attendance during class
4. View Attendance Reports - See attendance statistics

📅 TIMETABLE FEATURES:
- Timetable Manager - Manage class schedules
- Seventh Semester Schedule - View your specific timetable
- Smart attendance validation based on class times

🚀 ADVANCED FEATURES:
- Video Capture System - Record classes
- Face Extraction Tool - Extract faces from videos
- Manual Attendance Entry - Backup attendance method
- Admin Review Interface - Review and manage data

🔧 SYSTEM REQUIREMENTS:
- Python 3.6+
- OpenCV for face recognition
- Camera access
- Good lighting for face recognition

📚 DOCUMENTATION:
- PROJECT_FLOW_DOCUMENTATION.md - Complete system overview
- TIMETABLE_SYSTEM_README.md - Timetable features
- FACE_DUPLICATE_CHECK_README.md - Face recognition details

💡 TIPS:
- Scroll down to access all features
- Use Quick Access buttons for faster navigation
- Ensure good lighting when taking attendance
- Train the model with multiple angles of each student
- Use timetable integration for accurate attendance
- Regular backup of attendance data recommended

⌨️ KEYBOARD SHORTCUTS:
- Ctrl+Q: Quit application
- F1: Show this help
- Mouse wheel: Scroll through features
        """
        
        help_window = tk.Toplevel(self.root)
        help_window.title("Help & Documentation")
        help_window.geometry("600x500")
        help_window.configure(bg="#1c1c1c")
        
        text_widget = tk.Text(
            help_window,
            bg="#2c2c2c",
            fg="white",
            font=("Consolas", 10),
            wrap=tk.WORD,
            padx=10,
            pady=10
        )
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        text_widget.insert("1.0", help_text)
        text_widget.config(state="disabled")

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = AttendanceSystem(root)
    
    # Center the window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()

if __name__ == "__main__":
    main()
