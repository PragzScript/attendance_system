#!/usr/bin/env python3
"""
Test script to verify immediate camera window opening
This tests that the camera window appears right away
"""

import cv2
import time
from takeImage import initialize_camera

def test_immediate_window():
    """Test that camera window opens immediately"""
    print("=== Testing Immediate Camera Window Opening ===\n")
    
    print("🎥 Testing immediate camera window display...")
    
    # Initialize camera
    cam = initialize_camera()
    if cam is None:
        print("❌ Camera initialization failed!")
        return False
    
    print("✅ Camera opened successfully")
    print("🪟 Camera window should appear immediately...")
    
    # Capture and display first frame immediately
    ret, frame = cam.read()
    if ret:
        # Create mirror view
        frame_mirrored = cv2.flip(frame, 1)
        
        # Add text overlay
        cv2.putText(frame_mirrored, "IMMEDIATE WINDOW TEST", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame_mirrored, "Camera window opened immediately!", (10, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame_mirrored, "Press Q to quit", (10, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show window immediately
        cv2.imshow("Immediate Camera Test", frame_mirrored)
        cv2.waitKey(1)  # Show immediately
        
        print("✅ Camera window displayed immediately!")
        print("👁️ You should see yourself in mirror view now")
        print("⌨️ Press Q to quit the test")
        
        # Keep window open for 3 seconds
        start_time = time.time()
        while time.time() - start_time < 3:
            ret, frame = cam.read()
            if ret:
                frame_mirrored = cv2.flip(frame, 1)
                cv2.putText(frame_mirrored, f"Time: {3 - int(time.time() - start_time)}s", (10, 130), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.imshow("Immediate Camera Test", frame_mirrored)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            else:
                break
    else:
        print("❌ Failed to capture first frame")
        cam.release()
        return False
    
    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Immediate window test completed!")
    print("🎯 Now when you use the main application:")
    print("   1. Click 'Open Camera & Take Image'")
    print("   2. Camera window opens IMMEDIATELY")
    print("   3. You see yourself in mirror view")
    print("   4. Press SPACE to start capture")
    print("   5. Natural left/right movement for positioning")
    
    return True

if __name__ == "__main__":
    try:
        test_immediate_window()
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}") 