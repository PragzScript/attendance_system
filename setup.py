#!/usr/bin/env python3
"""
🔧 Attendance Management System - Setup Script
Automatically sets up the project structure and initializes required components
"""

import os
import sys
import csv
import shutil
from datetime import datetime

def create_directory_structure():
    """Create all required directories"""
    directories = [
        "TrainingImage",
        "TrainingImageLabel", 
        "StudentDetails",
        "Attendance",
        "ClassroomVideos",
        "ExtractedFaces",
        "VideoStorage",
        "FinalAttendance",
        "AttendancePending",
        "UI_Image"
    ]
    
    print("📁 Creating directory structure...")
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created: {directory}")
        else:
            print(f"📁 Exists: {directory}")

def initialize_student_database():
    """Initialize the student database CSV file"""
    student_file = "StudentDetails/studentdetails.csv"
    
    if not os.path.exists(student_file):
        print("📊 Initializing student database...")
        with open(student_file, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Enrollment', 'Name', 'Email', 'Phone', 'Course', 'Semester'])
        print(f"✅ Created: {student_file}")
    else:
        print(f"📊 Student database exists: {student_file}")

def initialize_attendance_structure():
    """Initialize attendance directory structure for subjects"""
    subjects = [
        "Data Visualization",
        "Parallel Computing", 
        "Cryptography & Network Security",
        "Power Plant Engineering",
        "Project Work Phase-I",
        "Research Methodology",
        "Career Prospect and Planning",
        "CNS Lab A",
        "CNS Lab B",
        "Forum Session"
    ]
    
    print("📚 Setting up subject attendance folders...")
    for subject in subjects:
        subject_dir = os.path.join("Attendance", subject)
        if not os.path.exists(subject_dir):
            os.makedirs(subject_dir)
            print(f"✅ Created: {subject_dir}")
        else:
            print(f"📁 Exists: {subject_dir}")

def check_required_files():
    """Check if all required files are present"""
    required_files = [
        "haarcascade_frontalface_default.xml",
        "haarcascade_frontalface_alt.xml",
        "seventh_semester_timetable.csv",
        "timetable.csv"
    ]
    
    print("🔍 Checking required files...")
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ Found: {file}")
        else:
            print(f"⚠️ Missing: {file}")
            missing_files.append(file)
    
    return missing_files

def create_sample_timetable():
    """Create a sample timetable if it doesn't exist"""
    timetable_file = "timetable.csv"
    
    if not os.path.exists(timetable_file):
        print("📅 Creating sample timetable...")
        sample_data = [
            ["Day", "Subject", "Start_Time", "End_Time", "Room", "Teacher"],
            ["Monday", "Data Visualization", "10:00", "10:55", "248", "Mrs. Bharti Chamat"],
            ["Monday", "Parallel Computing", "10:55", "11:50", "248", "Mrs. Ketakee Ghawade"],
            ["Monday", "BREAK", "11:50", "12:00", "248", ""],
            ["Monday", "Cryptography & Network Security", "12:00", "12:55", "248", "Mr. Piyoosh Awathare"],
            ["Monday", "LUNCH BREAK", "13:00", "14:00", "248", ""],
            ["Monday", "CNS Lab A", "14:00", "15:55", "264", "Mr. Koustubh Sonar"],
            ["Monday", "CNS Lab Tutorial", "15:55", "16:50", "248", "Dr. D.C. Katptal"]
        ]
        
        with open(timetable_file, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerows(sample_data)
        print(f"✅ Created: {timetable_file}")
    else:
        print(f"📅 Timetable exists: {timetable_file}")

def create_startup_script():
    """Create a convenient startup script"""
    startup_script = """@echo off
echo 🎯 Starting Attendance Management System...
echo.
echo 📋 Available Commands:
echo   python attendance.py              - Main Application
echo   python timetable_manager.py        - Timetable Manager  
echo   python seventh_semester_timetable_viewer_fixed.py - Schedule Viewer
echo   python takeImage.py               - Register Students
echo   python trainImage.py              - Train Model
echo   python automaticAttendance.py     - Take Attendance
echo   python show_attendance.py         - View Reports
echo.
echo 🚀 Launching main application...
python attendance.py
pause
"""
    
    with open("start_attendance_system.bat", 'w') as file:
        file.write(startup_script)
    print("✅ Created: start_attendance_system.bat")

def create_readme():
    """Create a comprehensive README for the project"""
    readme_content = """# 🎯 Attendance Management System

## 🚀 Quick Start

### 1. Run Setup (First Time Only)
```bash
python setup.py
```

### 2. Launch Main Application
```bash
python attendance.py
```

## 📋 System Features

### Core Functions
- **📸 Student Registration** - Add new students with face capture
- **🤖 Model Training** - Train face recognition AI model
- **📊 Attendance Tracking** - Real-time face recognition attendance
- **📈 Reports & Analytics** - View attendance statistics

### Advanced Features
- **📅 Timetable Integration** - Smart attendance validation
- **📹 Video Recording** - Record classes during attendance
- **👥 Face Extraction** - Extract faces from recorded videos
- **🔍 Admin Review** - Review and manage attendance data

## 🏗️ Project Structure

```
📁 Project Root/
├── 📁 TrainingImage/           # Student face photos
├── 📁 TrainingImageLabel/       # Trained AI models
├── 📁 StudentDetails/          # Student database
├── 📁 Attendance/             # Attendance records by subject
├── 📁 ClassroomVideos/         # Recorded class videos
├── 📁 ExtractedFaces/          # Faces extracted from videos
├── 📄 attendance.py            # Main application launcher
├── 📄 seventh_semester_timetable.csv # Your class schedule
└── 📄 setup.py                # Setup script
```

## 🎓 Your Seventh Semester Schedule

The system is pre-configured with your actual seventh semester timetable:
- **Data Visualization** (DV)
- **Parallel Computing** (PC) 
- **Cryptography & Network Security** (CNS)
- **Power Plant Engineering** (OE-II)
- **Project Work Phase-I** (PROJECT)
- **Research Methodology** (RM)
- **Career Prospect and Planning** (CPP)

## 🔧 System Requirements

- **Python 3.6+** ✅
- **OpenCV** ✅ (opencv-python)
- **Pandas** ✅
- **NumPy** ✅
- **Pillow** ✅
- **Tkinter** ✅ (built-in)
- **Camera Access** 📷

## 📚 Documentation

- `PROJECT_FLOW_DOCUMENTATION.md` - Complete system overview
- `TIMETABLE_SYSTEM_README.md` - Timetable features
- `FACE_DUPLICATE_CHECK_README.md` - Face recognition details

## 🎯 Usage Workflow

### For New Students:
1. **Register** → `takeImage.py` → Capture 50+ face images
2. **Train Model** → `trainImage.py` → Train AI recognition model
3. **Ready for Attendance** ✅

### For Daily Attendance:
1. **Check Timetable** → Current class active?
2. **Take Attendance** → `automaticAttendance.py` → Face recognition
3. **View Reports** → `show_attendance.py` → Statistics

### For Teachers:
1. **Manage Schedule** → `timetable_manager.py`
2. **Monitor Attendance** → Real-time tracking
3. **Generate Reports** → Analytics and insights

## 🚀 Advanced Features

### Video Integration
- Record classes during attendance
- Extract faces from recorded videos
- Batch processing for multiple students
- Manual review for edge cases

### Smart Timetable
- Time-based attendance validation
- Subject matching verification
- Real-time class status
- Automatic attendance closure

### Analytics & Reporting
- Individual attendance percentages
- Class-wide statistics
- Subject-wise tracking
- Export capabilities

## 🔒 Security Features

- **Face Duplicate Prevention** - One face per student
- **Time Validation** - Attendance only during class hours
- **Subject Verification** - Must match current class
- **Audit Trail** - Complete attendance history

## 🛠️ Troubleshooting

### Camera Issues
```bash
python test_camera_robust.py
```

### Face Recognition Problems
```bash
python test_face_check.py
```

### Timetable Issues
```bash
python demo_timetable.py
```

## 📞 Support

For technical issues or questions:
1. Check the documentation files
2. Run the test scripts
3. Review the system status in main application

---

**🎓 Seventh Semester Computer Science Project**
**Face Recognition Attendance Management System**

Built with ❤️ using Python, OpenCV, and modern UI design principles.
"""
    
    with open("README.md", 'w', encoding='utf-8') as file:
        file.write(readme_content)
    print("✅ Created: README.md")

def main():
    """Main setup function"""
    print("🎯 Attendance Management System - Setup")
    print("=" * 50)
    
    # Create directory structure
    create_directory_structure()
    print()
    
    # Initialize database
    initialize_student_database()
    print()
    
    # Setup attendance structure
    initialize_attendance_structure()
    print()
    
    # Check required files
    missing_files = check_required_files()
    print()
    
    # Create sample timetable
    create_sample_timetable()
    print()
    
    # Create startup script
    create_startup_script()
    print()
    
    # Create README
    create_readme()
    print()
    
    print("🎉 Setup Complete!")
    print("=" * 50)
    print("📋 Next Steps:")
    print("1. Run: python attendance.py")
    print("2. Register students using 'Register New Student'")
    print("3. Train the model using 'Train Face Recognition Model'")
    print("4. Start taking attendance!")
    print()
    
    if missing_files:
        print("⚠️ Missing Files:")
        for file in missing_files:
            print(f"   - {file}")
        print("   Please ensure these files are present for full functionality.")
    
    print("\n🚀 Ready to launch your Attendance Management System!")

if __name__ == "__main__":
    main()


