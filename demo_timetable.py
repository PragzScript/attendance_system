#!/usr/bin/env python3
"""
Timetable System Demo
This demonstrates the new timetable-based attendance tracking
"""

from timetable import Timetable
import datetime

def demo_timetable():
    """Demonstrate the timetable system"""
    print("=== Timetable System Demo ===\n")
    
    # Create timetable instance
    tt = Timetable()
    
    print("📅 Current Timetable Status:")
    print("=" * 50)
    
    # Get current status
    status = tt.get_current_status()
    print(f"🕐 Current Time: {status['current_time']}")
    print(f"📅 Current Day: {status['current_day']}")
    print(f"🎓 Class in Session: {status['is_class_time']}")
    
    if status['current_class']:
        current = status['current_class']
        print(f"\n✅ Currently in: {current['Subject']}")
        print(f"⏰ Time: {current['Start_Time']} - {current['End_Time']}")
        print(f"🏠 Room: {current['Room']}")
        print(f"👨‍🏫 Teacher: {current['Teacher']}")
        print(f"⏳ Time Remaining: {current['Time_Remaining']}")
    else:
        print("\n❌ No class currently in session")
    
    if status['next_class']:
        next_class = status['next_class']
        print(f"\n⏭️ Next Class: {next_class['Subject']}")
        print(f"⏰ Starts at: {next_class['Start_Time']}")
        print(f"⏳ Time until: {next_class['Time_Until']}")
    
    # Display today's schedule
    print(f"\n📋 Today's Schedule ({status['current_day']}):")
    print("=" * 50)
    
    today_schedule = tt.get_today_schedule()
    if today_schedule:
        for i, class_info in enumerate(today_schedule, 1):
            status_icon = "🟢" if status['current_class'] and status['current_class']['Subject'] == class_info['Subject'] else "⚪"
            print(f"{status_icon} {i}. {class_info['Subject']}")
            print(f"   ⏰ {class_info['Start_Time']} - {class_info['End_Time']}")
            print(f"   🏠 {class_info['Room']} | 👨‍🏫 {class_info['Teacher']}")
            print()
    else:
        print("No classes scheduled for today")
    
    # Demonstrate attendance validation
    print("🎯 Attendance Validation Examples:")
    print("=" * 50)
    
    test_subjects = ["Mathematics", "Physics", "Computer Science"]
    for subject in test_subjects:
        is_valid = tt.is_class_time(subject)
        status_text = "✅ Valid" if is_valid else "❌ Invalid"
        print(f"{subject}: {status_text}")
    
    # Show how to use the system
    print("\n💡 How to Use the Timetable System:")
    print("=" * 50)
    print("1. 📅 View current class status")
    print("2. 🎯 Only mark attendance during valid class times")
    print("3. ⏰ Automatic time validation")
    print("4. 🚫 Prevents attendance outside class hours")
    print("5. 📊 Tracks attendance by subject and time")
    
    print("\n🔧 Management Features:")
    print("=" * 50)
    print("• Add/remove classes")
    print("• Modify schedules")
    print("• View weekly timetable")
    print("• Export to CSV")
    print("• Room and teacher management")
    
    print("\n🎉 Benefits:")
    print("=" * 50)
    print("✅ Accurate attendance tracking")
    print("✅ Prevents fraud and errors")
    print("✅ Organized by subject and time")
    print("✅ Easy schedule management")
    print("✅ Real-time class status")
    
    return True

if __name__ == "__main__":
    try:
        demo_timetable()
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("Make sure the timetable.py file is in the same directory") 