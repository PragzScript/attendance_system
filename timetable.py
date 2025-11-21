#!/usr/bin/env python3
"""
Timetable Management System
Manages class schedules and ensures attendance is only marked during valid class times
"""

import csv
import os
import datetime
import json
from typing import Dict, List, Optional, Tuple

class Timetable:
    def __init__(self, timetable_file: str = "timetable.csv"):
        self.timetable_file = timetable_file
        self.schedule = self.load_timetable()
        self.days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        
    def load_timetable(self) -> Dict:
        """Load timetable from CSV file or create default if not exists"""
        if os.path.exists(self.timetable_file):
            try:
                schedule = {}
                with open(self.timetable_file, 'r', newline='', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    for row in reader:
                        day = row['Day']
                        if day not in schedule:
                            schedule[day] = []
                        
                        schedule[day].append({
                            'Subject': row['Subject'],
                            'Start_Time': row['Start_Time'],
                            'End_Time': row['End_Time'],
                            'Room': row.get('Room', 'N/A'),
                            'Teacher': row.get('Teacher', 'N/A')
                        })
                return schedule
            except Exception as e:
                print(f"Error loading timetable: {e}")
                return self.create_default_timetable()
        else:
            return self.create_default_timetable()
    
    def create_default_timetable(self) -> Dict:
        """Create a default timetable structure"""
        default_schedule = {
            "Monday": [
                {"Subject": "Mathematics", "Start_Time": "09:00", "End_Time": "10:00", "Room": "101", "Teacher": "Dr. Smith"},
                {"Subject": "Physics", "Start_Time": "10:15", "End_Time": "11:15", "Room": "102", "Teacher": "Prof. Johnson"},
                {"Subject": "Computer Science", "Start_Time": "11:30", "End_Time": "12:30", "Room": "103", "Teacher": "Ms. Davis"}
            ],
            "Tuesday": [
                {"Subject": "English", "Start_Time": "09:00", "End_Time": "10:00", "Room": "104", "Teacher": "Mr. Wilson"},
                {"Subject": "Chemistry", "Start_Time": "10:15", "End_Time": "11:15", "Room": "105", "Teacher": "Dr. Brown"},
                {"Subject": "Mathematics", "Start_Time": "11:30", "End_Time": "12:30", "Room": "101", "Teacher": "Dr. Smith"}
            ],
            "Wednesday": [
                {"Subject": "Physics", "Start_Time": "09:00", "End_Time": "10:00", "Room": "102", "Teacher": "Prof. Johnson"},
                {"Subject": "Computer Science", "Start_Time": "10:15", "End_Time": "11:15", "Room": "103", "Teacher": "Ms. Davis"},
                {"Subject": "English", "Start_Time": "11:30", "End_Time": "12:30", "Room": "104", "Teacher": "Mr. Wilson"}
            ],
            "Thursday": [
                {"Subject": "Chemistry", "Start_Time": "09:00", "End_Time": "10:00", "Room": "105", "Teacher": "Dr. Brown"},
                {"Subject": "Mathematics", "Start_Time": "10:15", "End_Time": "11:15", "Room": "101", "Teacher": "Dr. Smith"},
                {"Subject": "Physics", "Start_Time": "11:30", "End_Time": "12:30", "Room": "102", "Teacher": "Prof. Johnson"}
            ],
            "Friday": [
                {"Subject": "Computer Science", "Start_Time": "09:00", "End_Time": "10:00", "Room": "103", "Teacher": "Ms. Davis"},
                {"Subject": "English", "Start_Time": "10:15", "End_Time": "11:15", "Room": "104", "Teacher": "Mr. Wilson"},
                {"Subject": "Chemistry", "Start_Time": "11:30", "End_Time": "12:30", "Room": "105", "Teacher": "Dr. Brown"}
            ],
            "Saturday": [
                {"Subject": "Mathematics", "Start_Time": "09:00", "End_Time": "10:00", "Room": "101", "Teacher": "Dr. Smith"},
                {"Subject": "Computer Science", "Start_Time": "10:15", "End_Time": "11:15", "Room": "103", "Teacher": "Ms. Davis"}
            ]
        }
        
        # Save default timetable
        self.save_timetable(default_schedule)
        return default_schedule
    
    def save_timetable(self, schedule: Dict) -> None:
        """Save timetable to CSV file"""
        try:
            with open(self.timetable_file, 'w', newline='', encoding='utf-8') as file:
                fieldnames = ['Day', 'Subject', 'Start_Time', 'End_Time', 'Room', 'Teacher']
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                
                for day, classes in schedule.items():
                    for class_info in classes:
                        row = {'Day': day, **class_info}
                        writer.writerow(row)
            print(f"Timetable saved to {self.timetable_file}")
        except Exception as e:
            print(f"Error saving timetable: {e}")
    
    def get_current_class(self) -> Optional[Dict]:
        """Get the currently active class based on current time and day"""
        now = datetime.datetime.now()
        current_day = now.strftime("%A")
        current_time = now.strftime("%H:%M")
        
        # Check if it's a weekday
        if current_day not in self.days:
            return None
        
        # Check if there are classes today
        if current_day not in self.schedule:
            return None
        
        # Find current class
        for class_info in self.schedule[current_day]:
            start_time = class_info['Start_Time']
            end_time = class_info['End_Time']
            
            if start_time <= current_time <= end_time:
                return {
                    **class_info,
                    'Day': current_day,
                    'Time_Remaining': self.calculate_time_remaining(end_time)
                }
        
        return None
    
    def calculate_time_remaining(self, end_time: str) -> str:
        """Calculate time remaining in current class"""
        now = datetime.datetime.now()
        end = datetime.datetime.strptime(end_time, "%H:%M").replace(
            year=now.year, month=now.month, day=now.day
        )
        
        if end < now:
            return "Class ended"
        
        remaining = end - now
        minutes = int(remaining.total_seconds() / 60)
        
        if minutes < 60:
            return f"{minutes} minutes"
        else:
            hours = minutes // 60
            mins = minutes % 60
            return f"{hours}h {mins}m"
    
    def get_next_class(self) -> Optional[Dict]:
        """Get the next class for today"""
        now = datetime.datetime.now()
        current_day = now.strftime("%A")
        current_time = now.strftime("%H:%M")
        
        if current_day not in self.schedule:
            return None
        
        for class_info in self.schedule[current_day]:
            if class_info['Start_Time'] > current_time:
                return {
                    **class_info,
                    'Day': current_day,
                    'Time_Until': self.calculate_time_until(class_info['Start_Time'])
                }
        
        return None
    
    def calculate_time_until(self, start_time: str) -> str:
        """Calculate time until next class starts"""
        now = datetime.datetime.now()
        start = datetime.datetime.strptime(start_time, "%H:%M").replace(
            year=now.year, month=now.month, day=now.day
        )
        
        if start < now:
            return "Class started"
        
        remaining = start - now
        minutes = int(remaining.total_seconds() / 60)
        
        if minutes < 60:
            return f"{minutes} minutes"
        else:
            hours = minutes // 60
            mins = minutes % 60
            return f"{hours}h {mins}m"
    
    def is_class_time(self, subject: str = None) -> bool:
        """Check if it's currently class time for a specific subject or any subject"""
        current_class = self.get_current_class()
        if not current_class:
            return False
        
        if subject:
            return current_class['Subject'].lower() == subject.lower()
        return True
    
    def get_today_schedule(self) -> List[Dict]:
        """Get today's complete schedule"""
        now = datetime.datetime.now()
        current_day = now.strftime("%A")
        
        if current_day not in self.schedule:
            return []
        
        return self.schedule[current_day]
    
    def add_class(self, day: str, subject: str, start_time: str, end_time: str, room: str = "N/A", teacher: str = "N/A") -> bool:
        """Add a new class to the timetable"""
        if day not in self.days:
            print(f"Invalid day: {day}. Valid days: {', '.join(self.days)}")
            return False
        
        if day not in self.schedule:
            self.schedule[day] = []
        
        # Check for time conflicts
        for existing_class in self.schedule[day]:
            if self.time_conflict(start_time, end_time, existing_class['Start_Time'], existing_class['End_Time']):
                print(f"Time conflict with existing class: {existing_class['Subject']}")
                return False
        
        new_class = {
            'Subject': subject,
            'Start_Time': start_time,
            'End_Time': end_time,
            'Room': room,
            'Teacher': teacher
        }
        
        self.schedule[day].append(new_class)
        self.schedule[day].sort(key=lambda x: x['Start_Time'])  # Sort by start time
        self.save_timetable(self.schedule)
        return True
    
    def time_conflict(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """Check if two time slots conflict"""
        s1 = datetime.datetime.strptime(start1, "%H:%M")
        e1 = datetime.datetime.strptime(end1, "%H:%M")
        s2 = datetime.datetime.strptime(start2, "%H:%M")
        e2 = datetime.datetime.strptime(end2, "%H:%M")
        
        return not (e1 <= s2 or e2 <= s1)
    
    def remove_class(self, day: str, subject: str, start_time: str) -> bool:
        """Remove a class from the timetable"""
        if day not in self.schedule:
            return False
        
        for i, class_info in enumerate(self.schedule[day]):
            if (class_info['Subject'] == subject and 
                class_info['Start_Time'] == start_time):
                del self.schedule[day][i]
                self.save_timetable(self.schedule)
                return True
        
        return False
    
    def display_timetable(self, day: str = None) -> None:
        """Display the timetable for a specific day or all days"""
        if day:
            if day not in self.schedule:
                print(f"No classes scheduled for {day}")
                return
            
            print(f"\n📅 {day} Schedule:")
            print("=" * 50)
            for i, class_info in enumerate(self.schedule[day], 1):
                print(f"{i}. {class_info['Subject']}")
                print(f"   Time: {class_info['Start_Time']} - {class_info['End_Time']}")
                print(f"   Room: {class_info['Room']}")
                print(f"   Teacher: {class_info['Teacher']}")
                print()
        else:
            print("\n📅 Complete Weekly Timetable:")
            print("=" * 60)
            for day in self.days:
                if day in self.schedule and self.schedule[day]:
                    print(f"\n{day}:")
                    print("-" * 30)
                    for class_info in self.schedule[day]:
                        print(f"  {class_info['Start_Time']}-{class_info['End_Time']}: {class_info['Subject']} ({class_info['Room']})")
    
    def get_current_status(self) -> Dict:
        """Get current timetable status"""
        current_class = self.get_current_class()
        next_class = self.get_next_class()
        
        return {
            'current_class': current_class,
            'next_class': next_class,
            'is_class_time': current_class is not None,
            'current_time': datetime.datetime.now().strftime("%H:%M"),
            'current_day': datetime.datetime.now().strftime("%A")
        }

# Example usage and testing
if __name__ == "__main__":
    # Create timetable instance
    tt = Timetable()
    
    # Display current status
    status = tt.get_current_status()
    print("🕐 Current Timetable Status:")
    print(f"Time: {status['current_time']}")
    print(f"Day: {status['current_day']}")
    print(f"Class in session: {status['is_class_time']}")
    
    if status['current_class']:
        print(f"Current class: {status['current_class']['Subject']}")
        print(f"Time remaining: {status['current_class']['Time_Remaining']}")
    
    if status['next_class']:
        print(f"Next class: {status['next_class']['Subject']} at {status['next_class']['Start_Time']}")
        print(f"Time until: {status['next_class']['Time_Until']}")
    
    # Display today's schedule
    tt.display_timetable(status['current_day']) 