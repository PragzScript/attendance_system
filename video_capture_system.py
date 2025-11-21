#!/usr/bin/env python3
"""
Phase 1: Video Capture System
Records 8-minute video clips for face detection and attendance
"""

import cv2
import os
import time
import threading
import datetime
from typing import Dict, Optional

class VideoCaptureSystem:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.video_storage = os.path.join(self.base_dir, "VideoStorage")
        
        # Create video storage directory
        os.makedirs(self.video_storage, exist_ok=True)
        
        # Video settings
        self.video_duration = 8 * 60  # 8 minutes in seconds
        self.fps = 30
        self.resolution = (640, 480)
        
        # Current session
        self.current_session = None
        self.recording = False
        
        print(f"🎥 Video Capture System Initialized")
        print(f"📁 Video storage: {self.video_storage}")
        print(f"⏱️ Default duration: {self.video_duration//60} minutes")
        print(f"📐 Resolution: {self.resolution[0]}x{self.resolution[1]}")
        print(f"🎬 FPS: {self.fps}")
    
    def initialize_camera(self) -> Optional[cv2.VideoCapture]:
        """Initialize camera with robust fallback"""
        camera = None
        
        # Try default camera first (index 0)
        try:
            camera = cv2.VideoCapture(0)
            if camera.isOpened():
                print("✅ Camera initialized with default (index 0)")
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
                camera.set(cv2.CAP_PROP_FPS, self.fps)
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
                    return camera
                else:
                    camera.release()
            except Exception as e:
                print(f"DirectShow backend failed: {e}")
                if camera:
                    camera.release()
        
        if hasattr(cv2, 'CAP_MSMF'):
            try:
                camera = cv2.VideoCapture(0, cv2.CAP_MSMF)
                if camera.isOpened():
                    print("✅ Camera initialized with Media Foundation backend")
                    camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
                    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
                    camera.set(cv2.CAP_PROP_FPS, self.fps)
                    return camera
                else:
                    camera.release()
            except Exception as e:
                print(f"Media Foundation backend failed: {e}")
                if camera:
                    camera.release()
        
        print("❌ Could not initialize camera with any backend")
        return None
    
    def start_video_capture(self, subject: str, class_type: str = "entry", duration: int = None) -> bool:
        """Start recording video clip"""
        if self.recording:
            print("❌ Already recording! Stop current session first.")
            return False
        
        # Use custom duration if provided, otherwise use default
        if duration is None:
            duration = self.video_duration
        
        camera = self.initialize_camera()
        if not camera:
            print("❌ Could not initialize camera")
            return False
        
        # Create session info
        timestamp = datetime.datetime.now()
        session_id = f"{subject}_{class_type}_{timestamp.strftime('%Y%m%d_%H%M%S')}"
        video_filename = f"{session_id}.mp4"
        video_path = os.path.join(self.video_storage, video_filename)
        
        # Initialize video writer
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
            'duration': duration
        }
        
        print(f"\n🎥 Started recording {class_type} video for {subject}")
        print(f"⏱️ Duration: {duration//60} minutes ({duration} seconds)")
        print(f"📁 Saving to: {video_filename}")
        print(f"💡 Press 'q' in camera window to stop early")
        
        # Start recording thread
        recording_thread = threading.Thread(
            target=self._record_video,
            args=(session_id,),
            daemon=True
        )
        recording_thread.start()
        
        return True
    
    def _record_video(self, session_id: str):
        """Record video for specified duration"""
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
                    # Add timestamp and session info to frame
                    current_time = datetime.datetime.now().strftime("%H:%M:%S")
                    elapsed = int(time.time() - start_time)
                    remaining = int(duration - elapsed)
                    
                    # Add text overlays
                    cv2.putText(frame, f"Recording: {session_id}", (10, 30), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.putText(frame, f"Time: {current_time}", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(frame, f"Elapsed: {elapsed//60}:{elapsed%60:02d}", (10, 90), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, f"Remaining: {remaining//60}:{remaining%60:02d}", (10, 120), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                    
                    # Write frame to video
                    writer.write(frame)
                    
                    # Show preview
                    cv2.imshow(f"Recording {session_id}", frame)
                    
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
            self.stop_video_capture()
            print(f"✅ Recording completed: {session_id}")
    
    def stop_video_capture(self):
        """Stop current video recording"""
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
        
        print(f"🛑 Recording stopped: {session['session_id']}")
        print(f"📊 Actual duration: {actual_duration:.1f} seconds")
        print(f"📁 Video saved: {os.path.basename(session['video_path'])}")
        
        # Check file size
        if os.path.exists(session['video_path']):
            file_size = os.path.getsize(session['video_path'])
            print(f"📊 File size: {file_size / (1024*1024):.1f} MB")
        
        self.current_session = None
    
    def get_recording_status(self) -> Dict:
        """Get current recording status"""
        if not self.recording:
            return {'status': 'not_recording'}
        
        session = self.current_session
        elapsed = (datetime.datetime.now() - session['start_time']).total_seconds()
        remaining = session['duration'] - elapsed
        
        return {
            'status': 'recording',
            'subject': session['subject'],
            'class_type': session['class_type'],
            'elapsed': elapsed,
            'remaining': remaining,
            'session_id': session['session_id']
        }
    
    def list_recorded_videos(self) -> list:
        """List all recorded videos"""
        videos = []
        
        if not os.path.exists(self.video_storage):
            return videos
        
        for filename in os.listdir(self.video_storage):
            if filename.endswith('.mp4'):
                file_path = os.path.join(self.video_storage, filename)
                file_size = os.path.getsize(file_path)
                file_time = datetime.datetime.fromtimestamp(os.path.getctime(file_path))
                
                videos.append({
                    'filename': filename,
                    'size_mb': file_size / (1024*1024),
                    'created': file_time,
                    'path': file_path
                })
        
        # Sort by creation time (newest first)
        videos.sort(key=lambda x: x['created'], reverse=True)
        return videos

def demo_video_capture():
    """Demonstrate the video capture system"""
    print("🎬 Video Capture System Demo")
    print("=" * 50)
    
    system = VideoCaptureSystem()
    
    # List existing videos
    existing_videos = system.list_recorded_videos()
    if existing_videos:
        print(f"\n📁 Found {len(existing_videos)} existing videos:")
        for video in existing_videos[:5]:  # Show first 5
            print(f"   - {video['filename']} ({video['size_mb']:.1f} MB)")
        if len(existing_videos) > 5:
            print(f"   ... and {len(existing_videos) - 5} more")
    else:
        print("\n📁 No existing videos found")
    
    # Start a test recording
    print(f"\n🎥 Starting test recording...")
    print("Subject: Test Subject")
    print("Type: Entry")
    print("Duration: 30 seconds (for testing)")
    
    if system.start_video_capture("Test Subject", "entry", duration=30):
        print("\n✅ Test recording started!")
        print("📹 Camera window should be open")
        print("⏱️ Recording for 30 seconds...")
        print("💡 Press 'q' in camera window to stop early")
        
        # Monitor recording status
        start_time = time.time()
        while system.recording:
            status = system.get_recording_status()
            if status['status'] == 'recording':
                remaining = status['remaining']
                if remaining > 0:
                    print(f"\r⏱️ Recording... {remaining:.0f}s remaining", end="", flush=True)
                time.sleep(1)
            else:
                break
        
        print("\n✅ Test recording completed!")
        
        # Show final video list
        final_videos = system.list_recorded_videos()
        if final_videos:
            latest = final_videos[0]
            print(f"📁 Latest video: {latest['filename']}")
            print(f"📊 Size: {latest['size_mb']:.1f} MB")
    
    else:
        print("❌ Failed to start test recording")

if __name__ == "__main__":
    try:
        demo_video_capture()
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("💡 Make sure your camera is working and not in use by other applications")
