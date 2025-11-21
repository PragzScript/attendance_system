#!/usr/bin/env python3
"""
Seventh Semester Computer Technology (Section-A) Timetable Viewer
Displays the complete class schedule for the 2025-26 academic year
"""

import tkinter as tk
from tkinter import ttk, messagebox
import csv
import datetime
from datetime import datetime as dt
import os

class SeventhSemesterTimetableViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Seventh Semester Computer Technology (Section-A) - Timetable")
        self.root.geometry("1200x800")
        self.root.configure(bg="#1c1c1c")
        
        # Academic year and semester info
        self.academic_year = "2025-26"
        self.semester = "Seventh Semester Computer Technology (Section-A)"
        self.effective_from = "16/06/2025"
        self.main_room = "248"
        
        self.timetable_data = []
        self.load_timetable()
        self.setup_ui()
        self.display_timetable()
        
    def load_timetable(self):
        """Load timetable data from CSV file"""
        csv_file = "seventh_semester_timetable.csv"
        if os.path.exists(csv_file):
            with open(csv_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                self.timetable_data = list(reader)
        else:
            messagebox.showerror("Error", f"Timetable file {csv_file} not found!")
            
    def setup_ui(self):
        """Setup the user interface"""
        # Header Frame
        header_frame = tk.Frame(self.root, bg="#2c2c2c", relief="ridge", bd=3)
        header_frame.pack(fill="x", padx=20, pady=10)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="📚 Seventh Semester Computer Technology (Section-A)",
            bg="#2c2c2c",
            fg="#4CAF50",
            font=("Verdana", 18, "bold")
        )
        title_label.pack(pady=5)
        
        # Academic Info
        info_frame = tk.Frame(header_frame, bg="#2c2c2c")
        info_frame.pack(pady=5)
        
        tk.Label(
            info_frame,
            text=f"Academic Year: {self.academic_year}",
            bg="#2c2c2c",
            fg="white",
            font=("Verdana", 12)
        ).pack(side=tk.LEFT, padx=20)
        
        tk.Label(
            info_frame,
            text=f"Effective From: {self.effective_from}",
            bg="#2c2c2c",
            fg="white",
            font=("Verdana", 12)
        ).pack(side=tk.LEFT, padx=20)
        
        tk.Label(
            info_frame,
            text=f"Main Room: {self.main_room}",
            bg="#2c2c2c",
            fg="white",
            font=("Verdana", 12)
        ).pack(side=tk.LEFT, padx=20)
        
        # Current Time Display
        time_frame = tk.Frame(self.root, bg="#1c1c1c")
        time_frame.pack(pady=5)
        
        self.time_label = tk.Label(
            time_frame,
            text="",
            bg="#1c1c1c",
            fg="#FFD700",
            font=("Verdana", 14, "bold")
        )
        self.time_label.pack()
        
        # Control Buttons
        button_frame = tk.Frame(self.root, bg="#1c1c1c")
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="🔄 Refresh",
            command=self.refresh_display,
            bg="#2196F3",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="📅 Today's Schedule",
            command=self.show_today_schedule,
            bg="#4CAF50",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="📊 Subject Summary",
            command=self.show_subject_summary,
            bg="#FF9800",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=5)
        
        # Main Timetable Display
        self.create_timetable_display()
        
        # Start time update
        self.update_time()
        
    def create_timetable_display(self):
        """Create the main timetable display"""
        # Create notebook for different views
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Weekly View Tab
        self.weekly_frame = tk.Frame(self.notebook, bg="#1c1c1c")
        self.notebook.add(self.weekly_frame, text="📅 Weekly View")
        
        # Daily View Tab
        self.daily_frame = tk.Frame(self.notebook, bg="#1c1c1c")
        self.notebook.add(self.daily_frame, text="📋 Daily View")
        
        # Subject View Tab
        self.subject_frame = tk.Frame(self.notebook, bg="#1c1c1c")
        self.notebook.add(self.subject_frame, text="📚 Subject View")
        
    def display_timetable(self):
        """Display the timetable in different views"""
        self.display_weekly_view()
        self.display_daily_view()
        self.display_subject_view()
        
    def display_weekly_view(self):
        """Display weekly timetable view"""
        # Clear previous content
        for widget in self.weekly_frame.winfo_children():
            widget.destroy()
            
        # Days of the week
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        time_slots = [
            "10:00-10:55", "10:55-11:50", "11:50-12:00", "12:00-12:55",
            "13:00-14:00", "14:00-14:55", "15:00-15:55", "15:55-16:50"
        ]
        
        # Time slot labels for display
        time_labels = [
            "10:00-10:55", "10:55-11:50", "BREAK", "12:00-12:55",
            "LUNCH BREAK", "14:00-14:55", "15:00-15:55", "15:55-16:50"
        ]
        
        # Create header
        header_frame = tk.Frame(self.weekly_frame, bg="#2c2c2c")
        header_frame.pack(fill="x", pady=5)
        
        # Time column header (fixed width)
        time_header_frame = tk.Frame(header_frame, bg="#2c2c2c", width=120, height=30)
        time_header_frame.pack(side=tk.LEFT, padx=1, fill="y")
        time_header_frame.pack_propagate(False)
        
        tk.Label(
            time_header_frame,
            text="Time",
            bg="#2c2c2c",
            fg="white",
            font=("Verdana", 10, "bold")
        ).pack(expand=True)
        
        # Day headers (equal width)
        for day in days:
            day_header_frame = tk.Frame(header_frame, bg="#2c2c2c", width=160, height=30)
            day_header_frame.pack(side=tk.LEFT, padx=1, fill="y")
            day_header_frame.pack_propagate(False)
            
            tk.Label(
                day_header_frame,
                text=day[:3],
                bg="#2c2c2c",
                fg="white",
                font=("Verdana", 10, "bold")
            ).pack(expand=True)
            
        # Create timetable grid with proper alignment
        for i, time_slot in enumerate(time_slots):
            row_frame = tk.Frame(self.weekly_frame, bg="#1c1c1c")
            row_frame.pack(fill="x", pady=1)
            
            # Time slot label with proper formatting
            time_label = time_labels[i]
            label_color = "#FFD700" if "BREAK" in time_label or "LUNCH" in time_label else "white"
            label_bg = "#3c3c3c" if "BREAK" in time_label or "LUNCH" in time_label else "#2c2c2c"
            
            # Time column (fixed width)
            time_label_frame = tk.Frame(row_frame, bg=label_bg, width=120, height=60)
            time_label_frame.pack(side=tk.LEFT, padx=1, fill="y")
            time_label_frame.pack_propagate(False)
            
            tk.Label(
                time_label_frame,
                text=time_label,
                bg=label_bg,
                fg=label_color,
                font=("Verdana", 9, "bold" if "BREAK" in time_label or "LUNCH" in time_label else "normal")
            ).pack(expand=True)
            
            # Day columns (equal width)
            for day in days:
                cell_frame = tk.Frame(row_frame, bg="#2c2c2c", relief="ridge", bd=1, width=160, height=60)
                cell_frame.pack(side=tk.LEFT, padx=1, fill="y")
                cell_frame.pack_propagate(False)
                
                # Find subject for this day and time
                subject_info = self.find_subject(day, time_slot)
                
                # Handle break and lunch break periods
                if "BREAK" in time_labels[i] or "LUNCH" in time_labels[i]:
                    if "LUNCH" in time_labels[i]:
                        tk.Label(
                            cell_frame,
                            text="🍽️ LUNCH",
                            bg="#FF9800",
                            fg="white",
                            font=("Verdana", 10, "bold")
                        ).pack(expand=True)
                    else:
                        tk.Label(
                            cell_frame,
                            text="☕ BREAK",
                            bg="#9C27B0",
                            fg="white",
                            font=("Verdana", 10, "bold")
                        ).pack(expand=True)
                elif subject_info:
                    # Subject name
                    tk.Label(
                        cell_frame,
                        text=subject_info['Subject_Code'],
                        bg="#2c2c2c",
                        fg="#4CAF50",
                        font=("Verdana", 10, "bold")
                    ).pack(expand=True)
                    
                    # Room (if different from main room)
                    if subject_info['Room'] != self.main_room:
                        tk.Label(
                            cell_frame,
                            text=f"Room {subject_info['Room']}",
                            bg="#2c2c2c",
                            fg="#FFD700",
                            font=("Verdana", 8)
                        ).pack()
                        
                    # Teacher information removed as requested
                else:
                    # Empty cell (free period)
                    tk.Label(
                        cell_frame,
                        text="📚 FREE",
                        bg="#424242",
                        fg="#BDBDBD",
                        font=("Verdana", 9, "italic")
                    ).pack(expand=True)
                    
    def display_daily_view(self):
        """Display daily timetable view"""
        # Clear previous content
        for widget in self.daily_frame.winfo_children():
            widget.destroy()
            
        # Day selection
        day_frame = tk.Frame(self.daily_frame, bg="#1c1c1c")
        day_frame.pack(pady=10)
        
        tk.Label(
            day_frame,
            text="Select Day:",
            bg="#1c1c1c",
            fg="white",
            font=("Verdana", 12)
        ).pack(side=tk.LEFT, padx=5)
        
        self.day_var = tk.StringVar(value="Monday")
        day_combo = ttk.Combobox(
            day_frame,
            textvariable=self.day_var,
            values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            state="readonly",
            font=("Verdana", 12)
        )
        day_combo.pack(side=tk.LEFT, padx=5)
        day_combo.bind("<<ComboboxSelected>>", lambda e: self.update_daily_view())
        
        # Daily schedule display
        self.daily_display_frame = tk.Frame(self.daily_frame, bg="#1c1c1c")
        self.daily_display_frame.pack(fill="both", expand=True, padx=20)
        
        self.update_daily_view()
        
    def update_daily_view(self):
        """Update the daily view display"""
        # Clear previous content
        for widget in self.daily_display_frame.winfo_children():
            widget.destroy()
            
        selected_day = self.day_var.get()
        
        # Header
        header_label = tk.Label(
            self.daily_display_frame,
            text=f"📅 {selected_day}'s Schedule",
            bg="#1c1c1c",
            fg="#4CAF50",
            font=("Verdana", 16, "bold")
        )
        header_label.pack(pady=10)
        
        # Get day's schedule
        day_schedule = [item for item in self.timetable_data if item['Day'] == selected_day]
        
        if not day_schedule:
            tk.Label(
                self.daily_display_frame,
                text="No classes scheduled for this day",
                bg="#1c1c1c",
                fg="white",
                font=("Verdana", 12)
            ).pack(pady=20)
            return
            
        # Create schedule display
        for item in day_schedule:
            if item['Subject'] == 'Free Period':
                continue
                
            # Special handling for breaks
            if item['Subject'] in ['BREAK', 'LUNCH BREAK']:
                break_color = "#FF9800" if "LUNCH" in item['Subject'] else "#9C27B0"
                break_icon = "🍽️" if "LUNCH" in item['Subject'] else "☕"
                
                break_frame = tk.Frame(self.daily_display_frame, bg=break_color, relief="ridge", bd=2)
                break_frame.pack(fill="x", pady=5, padx=10)
                
                tk.Label(
                    break_frame,
                    text=f"{break_icon} {item['Subject']}",
                    bg=break_color,
                    fg="white",
                    font=("Verdana", 14, "bold")
                ).pack(pady=10)
                continue
                
            class_frame = tk.Frame(self.daily_display_frame, bg="#2c2c2c", relief="ridge", bd=2)
            class_frame.pack(fill="x", pady=5, padx=10)
            
            # Time and subject
            time_subject_frame = tk.Frame(class_frame, bg="#2c2c2c")
            time_subject_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Label(
                time_subject_frame,
                text=f"🕐 {item['Start_Time']} - {item['End_Time']}",
                bg="#2c2c2c",
                fg="#FFD700",
                font=("Verdana", 12, "bold")
            ).pack(side=tk.LEFT)
            
            tk.Label(
                time_subject_frame,
                text=f"📚 {item['Subject']} ({item['Subject_Code']})",
                bg="#2c2c2c",
                fg="white",
                font=("Verdana", 12, "bold")
            ).pack(side=tk.LEFT, padx=20)
            
            # Room and teacher
            details_frame = tk.Frame(class_frame, bg="#2c2c2c")
            details_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Label(
                details_frame,
                text=f"🏠 Room: {item['Room']}",
                bg="#2c2c2c",
                fg="#87CEEB",
                font=("Verdana", 10)
            ).pack(side=tk.LEFT)
            
            # Teacher information removed as requested
                
    def display_subject_view(self):
        """Display subject-wise view with scrolling"""
        # Clear previous content
        for widget in self.subject_frame.winfo_children():
            widget.destroy()
            
        # Create scrollable frame
        canvas = tk.Canvas(self.subject_frame, bg="#1c1c1c", highlightthickness=0)
        scrollbar = tk.Scrollbar(self.subject_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#1c1c1c")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack scrollbar and canvas
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
            
        # Get unique subjects with proper grouping
        subjects = {}
        for item in self.timetable_data:
            if item['Subject'] not in ['BREAK', 'LUNCH BREAK', 'Free Period']:
                # Handle special cases for better grouping
                subject_key = item['Subject']
                if 'Project Work Phase-I' in subject_key:
                    subject_key = 'Project Work Phase-I'
                elif 'Cryptography & Network Security' in subject_key:
                    subject_key = 'Cryptography & Network Security'
                elif 'CNS Lab' in subject_key:
                    subject_key = 'CNS Lab'
                elif 'Power Plant Engineering' in subject_key:
                    subject_key = 'Power Plant Engineering'
                elif 'Research Methodology' in subject_key:
                    subject_key = 'Research Methodology'
                elif 'Career Prospect and Planning' in subject_key:
                    subject_key = 'Career Prospect and Planning'
                
                if subject_key not in subjects:
                    subjects[subject_key] = []
                subjects[subject_key].append(item)
        
        # Header for subject summary
        header_label = tk.Label(
            scrollable_frame,
            text="📊 Subject Summary - All Subjects",
            bg="#1c1c1c",
            fg="#4CAF50",
            font=("Verdana", 16, "bold")
        )
        header_label.pack(pady=10)
        
        # Count label
        count_label = tk.Label(
            scrollable_frame,
            text=f"Total Subjects: {len(subjects)}",
            bg="#1c1c1c",
            fg="#FFD700",
            font=("Verdana", 12)
        )
        count_label.pack(pady=5)
                
        # Display subjects
        for subject, classes in subjects.items():
            subject_frame_inner = tk.Frame(scrollable_frame, bg="#2c2c2c", relief="ridge", bd=2)
            subject_frame_inner.pack(fill="x", pady=5, padx=10)
            
            # Subject header
            header_frame = tk.Frame(subject_frame_inner, bg="#2c2c2c")
            header_frame.pack(fill="x", padx=10, pady=5)
            
            tk.Label(
                header_frame,
                text=f"📚 {subject} ({classes[0]['Subject_Code']})",
                bg="#2c2c2c",
                fg="#4CAF50",
                font=("Verdana", 14, "bold")
            ).pack(side=tk.LEFT)
            
            # Class count
            tk.Label(
                header_frame,
                text=f"({len(classes)} sessions)",
                bg="#2c2c2c",
                fg="#87CEEB",
                font=("Verdana", 10)
            ).pack(side=tk.RIGHT)
            
            # Teacher information removed as requested
                
            # Class schedule
            for class_item in classes:
                class_info_frame = tk.Frame(subject_frame_inner, bg="#2c2c2c")
                class_info_frame.pack(fill="x", padx=20, pady=2)
                
                tk.Label(
                    class_info_frame,
                    text=f"📅 {class_item['Day']}",
                    bg="#2c2c2c",
                    fg="#FFD700",
                    font=("Verdana", 10, "bold"),
                    width=15
                ).pack(side=tk.LEFT)
                
                tk.Label(
                    class_info_frame,
                    text=f"🕐 {class_item['Start_Time']} - {class_item['End_Time']}",
                    bg="#2c2c2c",
                    fg="white",
                    font=("Verdana", 10),
                    width=20
                ).pack(side=tk.LEFT, padx=10)
                
                tk.Label(
                    class_info_frame,
                    text=f"🏠 Room {class_item['Room']}",
                    bg="#2c2c2c",
                    fg="white",
                    font=("Verdana", 10),
                    width=15
                ).pack(side=tk.LEFT, padx=10)
                
    def find_subject(self, day, time_slot):
        """Find subject for a specific day and time slot"""
        for item in self.timetable_data:
            if item['Day'] == day:
                start_time = item['Start_Time']
                end_time = item['End_Time']
                if f"{start_time}-{end_time}" == time_slot:
                    return item
        return None
        
    def show_today_schedule(self):
        """Show today's schedule"""
        today = datetime.datetime.now().strftime("%A")
        if today in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]:
            self.day_var.set(today)
            self.notebook.select(1)  # Switch to daily view
            self.update_daily_view()
        else:
            messagebox.showinfo("Info", "No classes scheduled for today (Sunday)")
            
    def show_subject_summary(self):
        """Show subject summary"""
        self.notebook.select(2)  # Switch to subject view
        
    def refresh_display(self):
        """Refresh the timetable display"""
        self.load_timetable()
        self.display_timetable()
        messagebox.showinfo("Info", "Timetable refreshed successfully!")
        
    def update_time(self):
        """Update current time display"""
        current_time = dt.now().strftime("%H:%M:%S")
        current_date = dt.now().strftime("%A, %B %d, %Y")
        
        self.time_label.config(text=f"🕐 {current_time} | 📅 {current_date}")
        self.root.after(1000, self.update_time)

def main():
    root = tk.Tk()
    app = SeventhSemesterTimetableViewer(root)
    root.mainloop()

if __name__ == "__main__":
    main()
