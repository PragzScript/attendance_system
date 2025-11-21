#!/usr/bin/env python3
"""
Simple Video Capture Test
Basic test of the video recording functionality
"""

import cv2
import os
import time
import datetime

def test_video_capture():
    """Test basic video capture"""
    print("🎥 Simple Video Capture Test")
    print("=" * 40)
    
    # Create video storage directory
    video_storage = "VideoStorage"
    os.makedirs(video_storage, exist_ok=True)
    
    # Initialize camera
    print("🔍 Initializing camera...")
    camera = cv2.VideoCapture(0)
    
    if not camera.isOpened():
        print("❌ Could not open camera")
        return False
    
    print("✅ Camera opened successfully")
    
    # Set camera properties
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    camera.set(cv2.CAP_PROP_FPS, 30)
    
    # Create video file
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    video_filename = f"test_video_{timestamp}.mp4"
    video_path = os.path.join(video_storage, video_filename)
    
    # Initialize video writer
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(video_path, fourcc, 30, (640, 480))
    
    if not out.isOpened():
        print("❌ Could not create video writer")
        camera.release()
        return False
    
    print(f"✅ Video writer initialized")
    print(f"📁 Recording to: {video_filename}")
    print(f"⏱️ Recording for 10 seconds...")
    print(f"💡 Press 'q' to stop early")
    
    # Record video
    start_time = time.time()
    duration = 30  # 30 seconds for testing (still short, but better for demo)
    
    try:
        while (time.time() - start_time) < duration:
            ret, frame = camera.read()
            if ret:
                # Add timestamp to frame
                current_time = datetime.datetime.now().strftime("%H:%M:%S")
                elapsed = int(time.time() - start_time)
                remaining = int(duration - elapsed)
                
                cv2.putText(frame, f"Recording Test Video", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, f"Time: {current_time}", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"Elapsed: {elapsed}s", (10, 90), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.putText(frame, f"Remaining: {remaining}s", (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                
                # Write frame
                out.write(frame)
                
                # Show preview
                cv2.imshow("Video Test", frame)
                
                # Check for quit key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("⏹️ Recording stopped early by user")
                    break
            else:
                print("❌ Failed to read frame")
                break
            
            time.sleep(1/30)  # Maintain ~30 FPS
            
    except Exception as e:
        print(f"❌ Recording error: {e}")
    
    finally:
        # Cleanup
        out.release()
        camera.release()
        cv2.destroyAllWindows()
        
        print("✅ Recording completed!")
        
        # Check if video was created
        if os.path.exists(video_path):
            file_size = os.path.getsize(video_path)
            print(f"📁 Video saved: {video_filename}")
            print(f"📊 File size: {file_size / (1024*1024):.1f} MB")
            return True
        else:
            print("❌ Video file not found")
            return False

def main():
    """Main function"""
    try:
        success = test_video_capture()
        if success:
            print("\n🎉 Video capture test successful!")
            print("🎯 Phase 1 (Video Capture) is working!")
        else:
            print("\n❌ Video capture test failed")
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")

if __name__ == "__main__":
    main()
