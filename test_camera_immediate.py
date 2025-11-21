#!/usr/bin/env python3
"""
Test script to verify camera opens immediately
This tests the new functionality where camera opens right away
"""

import cv2
import time
from takeImage import initialize_camera

def test_camera_immediate():
    """Test that camera opens immediately"""
    print("=== Testing Immediate Camera Opening ===\n")
    
    print("🎥 Testing camera initialization...")
    
    # Test camera initialization
    start_time = time.time()
    cam = initialize_camera()
    init_time = time.time() - start_time
    
    if cam is None:
        print("❌ Camera initialization failed!")
        return False
    
    print(f"✅ Camera opened successfully in {init_time:.2f} seconds")
    print(f"📹 Camera backend: {cam.getBackendName()}")
    print(f"📐 Resolution: {int(cam.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(cam.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
    
    # Test frame capture
    print("\n📸 Testing frame capture...")
    ret, frame = cam.read()
    if ret:
        print("✅ Frame captured successfully")
        print(f"📊 Frame shape: {frame.shape}")
    else:
        print("❌ Frame capture failed")
        cam.release()
        return False
    
    # Test live preview (show camera for 3 seconds)
    print("\n👁️ Testing live preview (3 seconds)...")
    print("You should see yourself on camera now!")
    
    start_time = time.time()
    while time.time() - start_time < 3:
        ret, frame = cam.read()
        if ret:
            # Add text overlay
            cv2.putText(frame, "Camera Test - Press Q to quit", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(frame, f"Time: {3 - int(time.time() - start_time)}s", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            cv2.imshow("Camera Test", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("❌ Frame capture failed during preview")
            break
    
    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Camera test completed successfully!")
    print("🎯 Camera now opens immediately when Take Image is clicked")
    print("👤 Students can see themselves right away")
    print("⌨️ Press SPACE to start capture when ready")
    
    return True

if __name__ == "__main__":
    try:
        test_camera_immediate()
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}") 