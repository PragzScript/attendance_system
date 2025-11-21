#!/usr/bin/env python3
"""
Comprehensive Video Capture System Test
Tests video capture, face extraction, attendance marking, and admin overview
"""

import os
import sys
import cv2
import json
import datetime
import pandas as pd
from typing import Dict, List, Optional
import numpy as np
import time # Added missing import for time.time()

# Import your existing systems
try:
    from video_capture_system import VideoCaptureSystem
    from face_extraction_system import FaceExtractionSystem
    print("✅ Successfully imported video capture and face extraction systems")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Make sure all required files are in the same directory")
    sys.exit(1)

class ComprehensiveVideoTest:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.timetable_path = os.path.join(self.base_dir, "seventh_semester_timetable.csv")
        self.attendance_dir = os.path.join(self.base_dir, "Attendance")
        
        # Initialize systems
        self.video_system = VideoCaptureSystem()
        self.face_system = FaceExtractionSystem()
        
        # Test data
        self.test_subjects = ["DV", "PC", "CNS", "PROJECT", "RM", "CPP"]
        self.test_students = [
            {"id": "001", "name": "Test Student 1", "face_data": None},
            {"id": "002", "name": "Test Student 2", "face_data": None},
            {"id": "003", "name": "Test Student 3", "face_data": None}
        ]
        
        print("🧪 Comprehensive Video Test System Initialized")
        print("=" * 60)
    
    def load_timetable(self) -> pd.DataFrame:
        """Load and validate timetable"""
        try:
            if os.path.exists(self.timetable_path):
                timetable = pd.read_csv(self.timetable_path)
                print(f"✅ Timetable loaded: {len(timetable)} entries")
                return timetable
            else:
                print(f"❌ Timetable not found: {self.timetable_path}")
                return pd.DataFrame()
        except Exception as e:
            print(f"❌ Error loading timetable: {e}")
            return pd.DataFrame()
    
    def validate_class_time(self, subject: str, current_time: datetime.datetime) -> Dict:
        """Validate if current time matches scheduled class"""
        timetable = self.load_timetable()
        if timetable.empty:
            return {"valid": False, "reason": "Timetable not available"}
        
        # Get current day and time
        current_day = current_time.strftime("%A")
        current_time_str = current_time.strftime("%H:%M")
        
        # Filter timetable for current day and subject
        day_schedule = timetable[
            (timetable['Day'] == current_day) & 
            (timetable['Subject_Code'] == subject)
        ]
        
        if day_schedule.empty:
            return {
                "valid": False, 
                "reason": f"No {subject} class scheduled for {current_day}"
            }
        
        # Check if current time is within class hours
        for _, class_info in day_schedule.iterrows():
            start_time = class_info['Start_Time']
            end_time = class_info['End_Time']
            
            if start_time <= current_time_str <= end_time:
                return {
                    "valid": True,
                    "subject": class_info['Subject'],
                    "start_time": start_time,
                    "end_time": end_time,
                    "room": class_info['Room'],
                    "teacher": class_info['Teacher']
                }
        
        return {
            "valid": False,
            "reason": f"{subject} class not active at {current_time_str}"
        }
    
    def test_video_capture_with_timetable(self, subject: str, duration: int = 30):
        """Test video capture with timetable validation"""
        print(f"\n🎬 Testing Video Capture with Timetable Validation")
        print(f"📚 Subject: {subject}")
        print(f"⏱️ Duration: {duration} seconds")
        print("-" * 50)
        
        # Validate class time
        current_time = datetime.datetime.now()
        validation = self.validate_class_time(subject, current_time)
        
        print(f"🕐 Current Time: {current_time.strftime('%A, %H:%M:%S')}")
        print(f"📅 Timetable Validation: {'✅ Valid' if validation['valid'] else '❌ Invalid'}")
        
        if not validation['valid']:
            print(f"❌ Reason: {validation['reason']}")
            print("💡 This simulates a real scenario where attendance would be blocked")
            return False
        
        print(f"✅ Class Active: {validation['subject']}")
        print(f"⏰ Time: {validation['start_time']} - {validation['end_time']}")
        print(f"🏠 Room: {validation['room']}")
        if validation['teacher']:
            print(f"👨‍🏫 Teacher: {validation['teacher']}")
        
        # Start video capture
        print(f"\n🎥 Starting video capture...")
        if self.video_system.start_video_capture(subject, "entry", duration):
            print("✅ Video capture started successfully!")
            
            # Monitor recording
            start_time = time.time()
            while self.video_system.recording:
                status = self.video_system.get_recording_status()
                if status['status'] == 'recording':
                    remaining = status['remaining']
                    if remaining > 0:
                        print(f"\r⏱️ Recording... {remaining:.0f}s remaining", end="", flush=True)
                    time.sleep(1)
                else:
                    break
            
            print(f"\n✅ Video capture completed!")
            return True
        else:
            print("❌ Failed to start video capture")
            return False
    
    def test_face_extraction_and_uniqueness(self, video_path: str):
        """Test face extraction and uniqueness filtering"""
        print(f"\n🔍 Testing Face Extraction and Uniqueness Filtering")
        print(f"🎬 Video: {os.path.basename(video_path)}")
        print("-" * 50)
        
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return None
        
        # Extract faces
        print("🔍 Extracting faces from video...")
        extraction_report = self.face_system.extract_faces_from_video(video_path)
        
        if not extraction_report:
            print("❌ Face extraction failed")
            return None
        
        print(f"✅ Face extraction completed!")
        print(f"📊 Extracted {len(extraction_report['faces'])} faces")
        
        # Analyze face uniqueness
        unique_faces = self.analyze_face_uniqueness(extraction_report['faces'])
        
        print(f"👥 Unique faces detected: {len(unique_faces)}")
        print(f"🔄 Duplicate faces filtered: {len(extraction_report['faces']) - len(unique_faces)}")
        
        return {
            'extraction_report': extraction_report,
            'unique_faces': unique_faces
        }
    
    def analyze_face_uniqueness(self, extracted_faces: List[Dict]) -> List[Dict]:
        """Analyze and filter unique faces"""
        if not extracted_faces:
            return []
        
        unique_faces = []
        face_similarities = []
        
        for i, face1 in enumerate(extracted_faces):
            is_unique = True
            
            for j, face2 in enumerate(unique_faces):
                if i != j:
                    similarity = self.calculate_face_similarity(face1, face2)
                    face_similarities.append(similarity)
                    
                    # If similarity > 0.8, consider it a duplicate
                    if similarity > 0.8:
                        is_unique = False
                        break
            
            if is_unique:
                unique_faces.append(face1)
        
        return unique_faces
    
    def calculate_face_similarity(self, face1: Dict, face2: Dict) -> float:
        """Calculate similarity between two faces"""
        try:
            # Simple similarity based on face size and position
            # In a real system, you'd use more sophisticated face recognition
            size1 = face1['bbox'][2] * face1['bbox'][3]
            size2 = face2['bbox'][2] * face2['bbox'][3]
            
            size_similarity = min(size1, size2) / max(size1, size2)
            
            # Position similarity
            pos1 = (face1['bbox'][0] + face1['bbox'][2]/2, face1['bbox'][1] + face1['bbox'][3]/2)
            pos2 = (face2['bbox'][0] + face2['bbox'][2]/2, face2['bbox'][1] + face2['bbox'][3]/2)
            
            # Normalize position differences
            frame_size = 640 * 480  # Assuming standard frame size
            pos_diff = np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
            pos_similarity = max(0, 1 - pos_diff / np.sqrt(frame_size))
            
            # Combined similarity
            similarity = (size_similarity * 0.6 + pos_similarity * 0.4)
            
            return similarity
        except:
            return 0.0
    
    def test_attendance_marking(self, subject: str, unique_faces: List[Dict], video_timestamp: datetime.datetime):
        """Test attendance marking based on video timestamp and timetable"""
        print(f"\n📊 Testing Attendance Marking")
        print(f"📚 Subject: {subject}")
        print(f"👥 Unique faces: {len(unique_faces)}")
        print(f"🕐 Video timestamp: {video_timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 50)
        
        # Validate class time again
        validation = self.validate_class_time(subject, video_timestamp)
        
        if not validation['valid']:
            print(f"❌ Cannot mark attendance: {validation['reason']}")
            return False
        
        # Create attendance record
        attendance_data = {
            'subject': subject,
            'date': video_timestamp.strftime('%Y-%m-%d'),
            'time': video_timestamp.strftime('%H:%M:%S'),
            'class_start': validation['start_time'],
            'class_end': validation['end_time'],
            'room': validation['room'],
            'teacher': validation['teacher'],
            'unique_faces_detected': len(unique_faces),
            'attendance_marked': True,
            'timestamp': video_timestamp.isoformat()
        }
        
        # Save attendance record
        attendance_file = f"{subject}_{video_timestamp.strftime('%Y%m%d_%H%M%S')}.json"
        attendance_path = os.path.join(self.attendance_dir, attendance_file)
        
        os.makedirs(self.attendance_dir, exist_ok=True)
        
        try:
            with open(attendance_path, 'w') as f:
                json.dump(attendance_data, f, indent=2)
            
            print(f"✅ Attendance marked successfully!")
            print(f"📁 Saved to: {attendance_file}")
            print(f"📊 Record: {attendance_data}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving attendance: {e}")
            return False
    
    def run_comprehensive_test(self):
        """Run the complete test suite"""
        print("🚀 Starting Comprehensive Video System Test")
        print("=" * 60)
        
        # Test 1: Video Capture with Timetable Validation
        print("\n🧪 TEST 1: Video Capture + Timetable Validation")
        test_subject = "DV"  # Data Visualization
        
        if self.test_video_capture_with_timetable(test_subject, duration=30):
            print("✅ Test 1 PASSED: Video capture with timetable validation")
            
            # Get the latest video
            videos = self.video_system.list_recorded_videos()
            if videos:
                latest_video = videos[0]
                video_path = latest_video['path']
                
                # Test 2: Face Extraction and Uniqueness
                print("\n🧪 TEST 2: Face Extraction + Uniqueness Filtering")
                face_results = self.test_face_extraction_and_uniqueness(video_path)
                
                if face_results:
                    print("✅ Test 2 PASSED: Face extraction and uniqueness filtering")
                    
                    # Test 3: Attendance Marking
                    print("\n🧪 TEST 3: Attendance Marking with Timestamp")
                    video_timestamp = latest_video['created']
                    
                    if self.test_attendance_marking(test_subject, face_results['unique_faces'], video_timestamp):
                        print("✅ Test 3 PASSED: Attendance marking with timestamp")
                        
                        # Test 4: Admin Overview
                        print("\n🧪 TEST 4: Admin Overview Generation")
                        self.generate_admin_overview()
                        
                        print("\n🎉 ALL TESTS PASSED! Your video system is working correctly!")
                    else:
                        print("❌ Test 3 FAILED: Attendance marking")
                else:
                    print("❌ Test 2 FAILED: Face extraction")
            else:
                print("❌ No videos found for testing")
        else:
            print("❌ Test 1 FAILED: Video capture with timetable validation")
    
    def generate_admin_overview(self):
        """Generate comprehensive admin overview"""
        print("📊 Generating Admin Overview...")
        
        # Collect all data
        overview = {
            'timestamp': datetime.datetime.now().isoformat(),
            'system_status': 'Active',
            'video_capture': {
                'total_videos': len(self.video_system.list_recorded_videos()),
                'storage_location': self.video_system.video_storage
            },
            'face_extraction': {
                'total_faces': len(os.listdir(self.face_system.faces_storage)) if os.path.exists(self.face_system.faces_storage) else 0,
                'faces_location': self.face_system.faces_storage
            },
            'attendance': {
                'total_records': len(os.listdir(self.attendance_dir)) if os.path.exists(self.attendance_dir) else 0,
                'attendance_location': self.attendance_dir
            },
            'timetable': {
                'loaded': os.path.exists(self.timetable_path),
                'location': self.timetable_path
            }
        }
        
        # Save admin overview
        admin_file = "admin_overview.json"
        admin_path = os.path.join(self.base_dir, admin_file)
        
        try:
            with open(admin_path, 'w') as f:
                json.dump(overview, f, indent=2)
            
            print(f"✅ Admin overview generated: {admin_file}")
            print(f"📊 System Status: {overview['system_status']}")
            print(f"🎥 Videos: {overview['video_capture']['total_videos']}")
            print(f"👥 Faces: {overview['face_extraction']['total_faces']}")
            print(f"📊 Attendance Records: {overview['attendance']['total_records']}")
            print(f"📅 Timetable: {'✅ Loaded' if overview['timetable']['loaded'] else '❌ Not Found'}")
            
        except Exception as e:
            print(f"❌ Error generating admin overview: {e}")

def main():
    """Main test execution"""
    print("🧪 Comprehensive Video Capture System Test")
    print("=" * 60)
    
    try:
        tester = ComprehensiveVideoTest()
        tester.run_comprehensive_test()
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()












