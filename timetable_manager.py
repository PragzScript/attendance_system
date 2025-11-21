#!/usr/bin/env python3
"""
Timetable Manager GUI
Provides a user-friendly interface for managing class schedules
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from timetable import Timetable
import datetime

class TimetableManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Timetable Manager")
        self.root.geometry("800x600")
        self.root.configure(bg="#1c1c1c")
        
        self.timetable = Timetable()
        self.setup_ui()
        self.refresh_display()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Title
        title_label = tk.Label(
            self.root, 
            text="📅 Timetable Manager", 
            bg="#1c1c1c", 
            fg="white", 
            font=("Verdana", 20, "bold")
        )
        title_label.pack(pady=10)
        
        # Current Status Frame
        status_frame = tk.Frame(self.root, bg="#2c2c2c", relief="ridge", bd=2)
        status_frame.pack(fill="x", padx=20, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="Loading current status...",
            bg="#2c2c2c",
            fg="yellow",
            font=("Verdana", 12),
            wraplength=700
        )
        self.status_label.pack(pady=10)
        
        # Control Buttons Frame
        button_frame = tk.Frame(self.root, bg="#1c1c1c")
        button_frame.pack(pady=10)
        
        tk.Button(
            button_frame,
            text="➕ Add Class",
            command=self.add_class_dialog,
            bg="#4CAF50",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="🗑️ Remove Class",
            command=self.remove_class_dialog,
            bg="#f44336",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15,
            height=2
        ).pack(side=tk.LEFT, padx=5)
        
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
        
        # Day Selection Frame
        day_frame = tk.Frame(self.root, bg="#1c1c1c")
        day_frame.pack(pady=10)
        
        tk.Label(
            day_frame,
            text="Select Day:",
            bg="#1c1c1c",
            fg="white",
            font=("Verdana", 12)
        ).pack(side=tk.LEFT, padx=5)
        
        self.day_var = tk.StringVar(value="All Days")
        day_combo = ttk.Combobox(
            day_frame,
            textvariable=self.day_var,
            values=["All Days"] + self.timetable.days,
            state="readonly",
            width=15
        )
        day_combo.pack(side=tk.LEFT, padx=5)
        day_combo.bind("<<ComboboxSelected>>", self.on_day_selected)
        
        # Timetable Display Frame
        display_frame = tk.Frame(self.root, bg="#2c2c2c", relief="ridge", bd=2)
        display_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Create Treeview for timetable display
        self.tree = ttk.Treeview(
            display_frame,
            columns=("Day", "Subject", "Start", "End", "Room", "Teacher"),
            show="headings",
            height=15
        )
        
        # Define columns
        self.tree.heading("Day", text="Day")
        self.tree.heading("Subject", text="Subject")
        self.tree.heading("Start", text="Start Time")
        self.tree.heading("End", text="End Time")
        self.tree.heading("Room", text="Room")
        self.tree.heading("Teacher", text="Teacher")
        
        # Set column widths
        self.tree.column("Day", width=100)
        self.tree.column("Subject", width=150)
        self.tree.column("Start", width=80)
        self.tree.column("End", width=80)
        self.tree.column("Room", width=80)
        self.tree.column("Teacher", width=120)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(display_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")
        
        # Bottom Info Frame
        info_frame = tk.Frame(self.root, bg="#2c2c2c", relief="ridge", bd=2)
        info_frame.pack(fill="x", padx=20, pady=10)
        
        self.info_label = tk.Label(
            info_frame,
            text="Ready to manage timetable",
            bg="#2c2c2c",
            fg="lightgreen",
            font=("Verdana", 10)
        )
        self.info_label.pack(pady=5)
    
    def refresh_display(self):
        """Refresh the timetable display"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Update status
        self.update_status()
        
        # Display timetable
        selected_day = self.day_var.get()
        if selected_day == "All Days":
            self.display_all_days()
        else:
            self.display_single_day(selected_day)
        
        self.info_label.config(text=f"Timetable refreshed at {datetime.datetime.now().strftime('%H:%M:%S')}")
    
    def update_status(self):
        """Update the current status display"""
        status = self.timetable.get_current_status()
        
        status_text = f"🕐 {status['current_time']} | 📅 {status['current_day']}"
        
        if status['is_class_time']:
            current_class = status['current_class']
            status_text += f"\n✅ Currently in: {current_class['Subject']} | ⏰ {current_class['Time_Remaining']} remaining"
        else:
            status_text += "\n❌ No class in session"
        
        if status['next_class']:
            next_class = status['next_class']
            status_text += f"\n⏭️ Next: {next_class['Subject']} at {next_class['Start_Time']} | ⏳ {next_class['Time_Until']} until start"
        
        self.status_label.config(text=status_text)
    
    def display_all_days(self):
        """Display timetable for all days"""
        for day in self.timetable.days:
            if day in self.timetable.schedule:
                for class_info in self.timetable.schedule[day]:
                    self.tree.insert("", "end", values=(
                        day,
                        class_info['Subject'],
                        class_info['Start_Time'],
                        class_info['End_Time'],
                        class_info['Room'],
                        class_info['Teacher']
                    ))
    
    def display_single_day(self, day):
        """Display timetable for a specific day"""
        if day in self.timetable.schedule:
            for class_info in self.timetable.schedule[day]:
                self.tree.insert("", "end", values=(
                    day,
                    class_info['Subject'],
                    class_info['Start_Time'],
                    class_info['End_Time'],
                    class_info['Room'],
                    class_info['Teacher']
                ))
    
    def on_day_selected(self, event):
        """Handle day selection change"""
        self.refresh_display()
    
    def add_class_dialog(self):
        """Open dialog to add a new class"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Class - Fill All Fields")
        dialog.geometry("400x400")
        dialog.configure(bg="#1c1c1c")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Make dialog modal and focusable
        dialog.focus_force()
        
        # Day selection
        tk.Label(dialog, text="Day:", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        day_var = tk.StringVar()
        day_combo = ttk.Combobox(
            dialog,
            textvariable=day_var,
            values=self.timetable.days,
            state="readonly",
            width=20
        )
        day_combo.pack(pady=5)
        day_combo.set(self.timetable.days[0])
        
        # Subject entry
        tk.Label(dialog, text="Subject:", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        subject_var = tk.StringVar()
        subject_entry = tk.Entry(dialog, textvariable=subject_var, width=25, font=("Verdana", 12))
        subject_entry.pack(pady=5)
        
        # Start time
        tk.Label(dialog, text="Start Time (HH:MM):", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        start_var = tk.StringVar()
        start_entry = tk.Entry(dialog, textvariable=start_var, width=25, font=("Verdana", 12))
        start_entry.pack(pady=5)
        
        # End time
        tk.Label(dialog, text="End Time (HH:MM):", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        end_var = tk.StringVar()
        end_entry = tk.Entry(dialog, textvariable=end_var, width=25, font=("Verdana", 12))
        end_entry.pack(pady=5)
        
        # Room entry
        tk.Label(dialog, text="Room:", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        room_var = tk.StringVar()
        room_entry = tk.Entry(dialog, textvariable=room_var, width=25, font=("Verdana", 12))
        room_entry.pack(pady=5)
        
        # Teacher entry
        tk.Label(dialog, text="Teacher:", bg="#1c1c1c", fg="white", font=("Verdana", 12)).pack(pady=5)
        teacher_var = tk.StringVar()
        teacher_entry = tk.Entry(dialog, textvariable=teacher_var, width=25, font=("Verdana", 12), 
                               insertbackground="white", selectbackground="#4CAF50")
        teacher_entry.pack(pady=5)
        # Ensure teacher field is properly enabled and focusable
        teacher_entry.config(state="normal")
        # Add placeholder text
        teacher_entry.insert(0, "Enter teacher name")
        teacher_entry.bind("<FocusIn>", lambda e: teacher_entry.delete(0, tk.END) if teacher_var.get() == "Enter teacher name" else None)
        teacher_entry.bind("<FocusOut>", lambda e: teacher_entry.insert(0, "Enter teacher name") if not teacher_var.get() else None)
        
        # Add helpful instruction
        tk.Label(dialog, text="💡 Tip: Click in the teacher field to edit", bg="#1c1c1c", fg="lightblue", font=("Verdana", 9)).pack(pady=2)
        
        def add_class():
            day = day_var.get()
            subject = subject_var.get().strip()
            start_time = start_var.get().strip()
            end_time = end_var.get().strip()
            room = room_var.get().strip() or "N/A"
            teacher = teacher_var.get().strip() or "N/A"
            
            # Validate teacher name (allow empty but ensure it's properly handled)
            if not teacher or teacher.strip() == "" or teacher == "Enter teacher name":
                teacher = "N/A"
            
            if not all([day, subject, start_time, end_time]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            
            # Validate time format
            try:
                datetime.datetime.strptime(start_time, "%H:%M")
                datetime.datetime.strptime(end_time, "%H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid time format. Use HH:MM (e.g., 09:00)")
                return
            
            if self.timetable.add_class(day, subject, start_time, end_time, room, teacher):
                messagebox.showinfo("Success", f"Class {subject} added to {day}")
                dialog.destroy()
                self.refresh_display()
            else:
                messagebox.showerror("Error", "Failed to add class. Check for time conflicts.")
        
        # Add button
        tk.Button(
            dialog,
            text="Add Class",
            command=add_class,
            bg="#4CAF50",
            fg="white",
            font=("Verdana", 12, "bold"),
            width=15
        ).pack(pady=20)
    
    def remove_class_dialog(self):
        """Open dialog to remove a class"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Warning", "Please select a class to remove")
            return
        
        item = self.tree.item(selected_item[0])
        values = item['values']
        
        if messagebox.askyesno("Confirm", f"Remove {values[1]} class on {values[0]} at {values[2]}?"):
            if self.timetable.remove_class(values[0], values[1], values[2]):
                messagebox.showinfo("Success", "Class removed successfully")
                self.refresh_display()
            else:
                messagebox.showerror("Error", "Failed to remove class")

def main():
    root = tk.Tk()
    app = TimetableManager(root)
    root.mainloop()

if __name__ == "__main__":
    main() 