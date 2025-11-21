#!/usr/bin/env python3
"""
Classroom Video Capture System
Records 8-minute clips optimized for capturing 60+ students clearly
"""

import cv2
import os
import time
import threading
import datetime
from typing import Dict, Optional

# Lazy import type guard to avoid circulars at module import time
try:
    from face_extraction_system import FaceExtractionSystem  # type: ignore
except Exception:
    FaceExtractionSystem = None  # Will check at runtime

try:
    from face_recognition_attendance import FaceRecognitionAttendance  # type: ignore
except Exception:
    FaceRecognitionAttendance = None  # Will check at runtime

class ClassroomVideoCapture:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.video_storage = os.path.join(self.base_dir, "ClassroomVideos")
        
        # Create video storage directory
        os.makedirs(self.video_storage, exist_ok=True)
        
        # **OPTIMIZED SETTINGS FOR 60+ STUDENTS**
        self.video_duration = 8 * 60  # 8 minutes (480 seconds)
        self.fps = 30  # 30 FPS for smooth capture
        self.resolution = (1280, 720)  # HD resolution for better face clarity
        
        # **STUDENT CAPTURE OPTIMIZATION**
        self.estimated_students = 60
        self.seconds_per_student = self.video_duration / self.estimated_students  # 8 seconds per student
        self.min_face_detection_time = 3  # Minimum 3 seconds to detect and capture face clearly
        
        # Current session
        self.current_session = None
        self.recording = False
        
        print(f"🎓 Classroom Video Capture System Initialized")
        print(f"📁 Video storage: {self.video_storage}")
        print(f"⏱️ Duration: {self.video_duration//60} minutes ({self.video_duration} seconds)")
        print(f"📐 Resolution: {self.resolution[0]}x{self.resolution[1]} (HD)")
        print(f"🎬 FPS: {self.fps}")
        print(f"👥 Optimized for: {self.estimated_students}+ students")
        print(f"⏱️ Time per student: {self.seconds_per_student:.1f} seconds")
        print(f"🔍 Min detection time: {self.min_face_detection_time} seconds")
    
    def initialize_camera(self) -> Optional[cv2.VideoCapture]:
        """Initialize camera with HD settings"""
        camera = None
        
        # Try default camera first (index 0)
        try:
            camera = cv2.VideoCapture(0)
            if camera.isOpened():
                print("✅ Camera initialized with default (index 0)")
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
                camera.set(cv2.CAP_PROP_FPS, self.fps)
                camera.set(cv2.CAP_PROP_AUTOFOCUS, 1)  # Enable autofocus
                camera.set(cv2.CAP_PROP_BRIGHTNESS, 0.5)  # Balanced brightness
                return camera
            else:
                camera.release()
        except Exception as e:
            print(f"Default camera failed: {e}")
            if camera:
                camera.release()
        
        # Try alternative backends for Windows
        if hasattr(cv2, 'CAP_DSHOW'):
            try:
                camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
                if camera.isOpened():
                    print("✅ Camera initialized with DirectShow backend")
                    camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
                    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
                    camera.set(cv2.CAP_PROP_FPS, self.fps)
                    camera.set(cv2.CAP_PROP_AUTOFOCUS, 1)
                    camera.set(cv2.CAP_PROP_BRIGHTNESS, 0.5)
                    return camera
                else:
                    camera.release()
            except Exception as e:
                print(f"DirectShow backend failed: {e}")
                if camera:
                    camera.release()
        
        print("❌ Could not initialize camera with any backend")
        return None
    
    def start_classroom_recording(self, subject: str, class_type: str = "entry", 
                                duration: int = None, expected_students: int = None) -> bool:
        """Start recording classroom video optimized for student capture"""
        if self.recording:
            print("❌ Already recording! Stop current session first.")
            return False
        
        # Use custom duration if provided, otherwise use default
        if duration is None:
            duration = self.video_duration
        
        # Update expected students count
        if expected_students:
            self.estimated_students = expected_students
            self.seconds_per_student = duration / self.estimated_students
        
        camera = self.initialize_camera()
        if not camera:
            print("❌ Could not initialize camera")
            return False
        
        # Create session info
        timestamp = datetime.datetime.now()
        session_id = f"{subject}_{class_type}_{timestamp.strftime('%Y%m%d_%H%M%S')}"
        video_filename = f"{session_id}.mp4"
        video_path = os.path.join(self.video_storage, video_filename)
        
        # Initialize video writer with HD settings
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(video_path, fourcc, self.fps, self.resolution)
        
        if not out.isOpened():
            print("❌ Could not create video writer")
            camera.release()
            return False
        
        # Start recording in separate thread
        self.recording = True
        self.current_session = {
            'session_id': session_id,
            'subject': subject,
            'class_type': class_type,
            'start_time': timestamp,
            'video_path': video_path,
            'camera': camera,
            'writer': out,
            'duration': duration,
            'expected_students': self.estimated_students
        }
        
        print(f"\n🎓 Started {class_type} recording for {subject}")
        print(f"⏱️ Duration: {duration//60} minutes ({duration} seconds)")
        print(f"👥 Expected students: {self.estimated_students}")
        print(f"⏱️ Time per student: {self.seconds_per_student:.1f} seconds")
        print(f"📁 Saving to: {video_filename}")
        print(f"💡 Press 'q' in camera window to stop early")
        print(f"💡 Ensure camera covers main entry/exit point")
        
        # Start recording thread
        recording_thread = threading.Thread(
            target=self._record_classroom_video,
            args=(session_id,),
            daemon=True
        )
        recording_thread.start()
        
        return True
    
    def _record_classroom_video(self, session_id: str):
        """Record classroom video with student capture optimization"""
        session = self.current_session
        if not session:
            return
        
        camera = session['camera']
        writer = session['writer']
        duration = session['duration']
        start_time = time.time()
        
        try:
            while self.recording and (time.time() - start_time) < duration:
                ret, frame = camera.read()
                if ret:
                    # Add comprehensive overlays for classroom recording
                    current_time = datetime.datetime.now().strftime("%H:%M:%S")
                    elapsed = int(time.time() - start_time)
                    remaining = int(duration - elapsed)
                    
                    # **STUDENT CAPTURE GUIDANCE OVERLAYS**
                    cv2.putText(frame, f"CLASSROOM RECORDING: {session_id}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    cv2.putText(frame, f"Subject: {session['subject']} | Type: {session['class_type']}", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(frame, f"Time: {current_time}", (10, 90), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(frame, f"Elapsed: {elapsed//60}:{elapsed%60:02d}", (10, 120), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, f"Remaining: {remaining//60}:{remaining%60:02d}", (10, 150), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    
                    # **STUDENT COUNT ESTIMATION**
                    estimated_captured = min(self.estimated_students, int(elapsed / self.seconds_per_student))
                    cv2.putText(frame, f"Students Captured: ~{estimated_captured}/{self.estimated_students}", (10, 180), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    
                    # **CAPTURE QUALITY INDICATORS**
                    if elapsed < 60:  # First minute
                        cv2.putText(frame, "SETUP PHASE: Position camera at entry/exit", (10, 210), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 165, 0), 2)
                    elif elapsed < 120:  # First 2 minutes
                        cv2.putText(frame, "EARLY CAPTURE: Students entering", (10, 210), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    elif remaining < 60:  # Last minute
                        cv2.putText(frame, "FINAL PHASE: Late students", (10, 210), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
                    else:
                        cv2.putText(frame, "ACTIVE CAPTURE: Recording in progress", (10, 210), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    
                    # **CAMERA GUIDANCE**
                    cv2.putText(frame, "Ensure students face camera clearly", (10, 240), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    cv2.putText(frame, "Avoid fast movements for better face detection", (10, 260), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    
                    # Write frame to video
                    writer.write(frame)
                    
                    # Show preview
                    cv2.imshow(f"Classroom Recording: {session_id}", frame)
                    
                    # Check for quit key
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        print(f"⏹️ Recording stopped early by user")
                        break
                else:
                    print("❌ Failed to read frame")
                    break
                
                # Small delay to maintain FPS
                time.sleep(1/self.fps)
                
        except Exception as e:
            print(f"❌ Recording error: {e}")
        
        finally:
            # Cleanup
            self.stop_classroom_recording()
            print(f"✅ Classroom recording completed: {session_id}")
    
    def stop_classroom_recording(self):
        """Stop current classroom recording"""
        if not self.recording or not self.current_session:
            return
        
        session = self.current_session
        
        # Stop recording
        self.recording = False
        
        # Release resources
        if session['writer']:
            session['writer'].release()
        if session['camera']:
            session['camera'].release()
        
        cv2.destroyAllWindows()
        
        # Update session end time
        session['end_time'] = datetime.datetime.now()
        actual_duration = (session['end_time'] - session['start_time']).total_seconds()
        
        print(f"🛑 Classroom recording stopped: {session['session_id']}")
        print(f"📊 Actual duration: {actual_duration:.1f} seconds")
        print(f"📁 Video saved: {os.path.basename(session['video_path'])}")
        
        # **CAPTURE ANALYSIS**
        estimated_captured = min(session['expected_students'], 
                               int(actual_duration / self.seconds_per_student))
        print(f"👥 Estimated students captured: ~{estimated_captured}/{session['expected_students']}")
        
        if estimated_captured >= session['expected_students'] * 0.9:
            print(f"✅ Excellent capture rate: {estimated_captured/session['expected_students']*100:.1f}%")
        elif estimated_captured >= session['expected_students'] * 0.7:
            print(f"⚠️ Good capture rate: {estimated_captured/session['expected_students']*100:.1f}%")
        else:
            print(f"❌ Low capture rate: {estimated_captured/session['expected_students']*100:.1f}%")
            print(f"💡 Consider longer recording time or better camera positioning")
        
        # Check file size
        if os.path.exists(session['video_path']):
            file_size = os.path.getsize(session['video_path'])
            print(f"📊 File size: {file_size / (1024*1024):.1f} MB")
            # Auto-trigger face extraction on the freshly saved video
            try:
                if FaceExtractionSystem is None:
                    # Attempt late import if earlier failed
                    from face_extraction_system import FaceExtractionSystem as _FES  # type: ignore
                else:
                    _FES = FaceExtractionSystem  # type: ignore

                print("\n🔁 Auto-trigger: Starting face extraction for the recorded video...")
                extractor = _FES()
                report = extractor.extract_faces_from_video(session['video_path'])
                # Persist report if available
                if report:
                    report_filename = f"extraction_report_{os.path.basename(session['video_path']).replace('.mp4', '')}.json"
                    report_path = os.path.join(extractor.faces_storage, report_filename)
                    try:
                        import json
                        with open(report_path, 'w', encoding='utf-8') as f:
                            json.dump(report, f, indent=2, default=str, ensure_ascii=False)
                        print(f"📝 Extraction report saved: {report_filename}")
                    except Exception as e:
                        print(f"❌ Failed to save extraction report: {e}")
                    # Auto-trigger recognition and pending attendance generation
                    try:
                        if FaceRecognitionAttendance is None:
                            from face_recognition_attendance import FaceRecognitionAttendance as _FRA  # type: ignore
                        else:
                            _FRA = FaceRecognitionAttendance  # type: ignore

                        print("🔁 Auto-trigger: Starting face recognition & pending attendance...")
                        fra = _FRA()
                        if fra.load_student_database() and fra.load_face_recognition_model():
                            summary = fra.process_extracted_faces(report_path)
                            if summary:
                                fra.save_pending_attendance(summary)
                                print("✅ Pending attendance generated for admin review.")
                            else:
                                print("⚠️ No attendance summary produced from extraction report.")
                        else:
                            print("❌ Could not load student DB or recognition model; skipping pending attendance.")
                    except Exception as e:
                        print(f"❌ Auto-trigger recognition failed: {e}")
                else:
                    print("⚠️ No faces extracted or report unavailable.")
            except Exception as e:
                print(f"❌ Auto-trigger face extraction failed: {e}")
        
        self.current_session = None
    
    def get_recording_status(self) -> Dict:
        """Get current recording status"""
        if not self.recording:
            return {'status': 'not_recording'}
        
        session = self.current_session
        elapsed = (datetime.datetime.now() - session['start_time']).total_seconds()
        remaining = session['duration'] - elapsed
        
        estimated_captured = min(session['expected_students'], 
                               int(elapsed / self.seconds_per_student))
        
        return {
            'status': 'recording',
            'subject': session['subject'],
            'class_type': session['class_type'],
            'elapsed': elapsed,
            'remaining': remaining,
            'session_id': session['session_id'],
            'estimated_students_captured': estimated_captured,
            'total_expected': session['expected_students']
        }

def demo_classroom_capture():
    """Demonstrate the classroom video capture system"""
    print("🎓 Classroom Video Capture System Demo")
    print("=" * 60)
    
    system = ClassroomVideoCapture()
    
    # **REALISTIC CLASSROOM SCENARIO**
    print(f"\n📚 Classroom Recording Scenario:")
    print(f"   Subject: Computer Science")
    print(f"   Students: 65")
    print(f"   Duration: 8 minutes")
    print(f"   Purpose: Entry attendance")
    
    # Start classroom recording
    print(f"\n🎥 Starting classroom recording...")
    
    if system.start_classroom_recording("Computer Science", "entry", 
                                      duration=60,  # 1 minute for demo
                                      expected_students=65):
        print(f"\n✅ Classroom recording started!")
        print(f"📹 Camera window should be open")
        print(f"⏱️ Recording for 1 minute (demo mode)")
        print(f"💡 Press 'q' in camera window to stop early")
        print(f"💡 This simulates 8-minute recording for 65 students")
        
        # Monitor recording status
        start_time = time.time()
        while system.recording:
            status = system.get_recording_status()
            if status['status'] == 'recording':
                remaining = status['remaining']
                captured = status['estimated_students_captured']
                total = status['total_expected']
                
                if remaining > 0:
                    print(f"\r⏱️ Recording... {remaining:.0f}s remaining | Students: ~{captured}/{total}", 
                          end="", flush=True)
                time.sleep(1)
            else:
                break
        
        print(f"\n✅ Classroom recording completed!")
        
        # Show final video list
        if os.path.exists(system.video_storage):
            videos = [f for f in os.listdir(system.video_storage) if f.endswith('.mp4')]
            if videos:
                latest = videos[-1]
                print(f"📁 Latest video: {latest}")
    
    else:
        print("❌ Failed to start classroom recording")

def main():
    """Main function"""
    try:
        demo_classroom_capture()
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")

if __name__ == "__main__":
    main()
