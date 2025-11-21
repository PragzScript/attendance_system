#!/usr/bin/env python3
"""
Simple Camera Test
Run this to check if your camera is available
"""

import cv2
import time

def simple_camera_test():
    """Simple test to check camera availability"""
    print("🎥 Simple Camera Test")
    print("=" * 30)
    
    print("Testing camera access...")
    
    # Try to open camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Could not open camera!")
        print("\n🔧 Troubleshooting:")
        print("1. Close other camera apps (Zoom, Teams, etc.)")
        print("2. Check if camera works in Windows Camera app")
        print("3. Restart your computer")
        print("4. Check camera permissions in Windows Settings")
        return False
    
    print("✅ Camera opened successfully!")
    
    # Try to capture a frame
    ret, frame = cap.read()
    if not ret:
        print("❌ Could not capture frame!")
        cap.release()
        return False
    
    print("✅ Frame captured successfully!")
    print(f"📐 Frame size: {frame.shape}")
    
    # Show camera for 3 seconds
    print("\n👁️ Showing camera for 3 seconds...")
    print("Press Q to quit early")
    
    start_time = time.time()
    while time.time() - start_time < 3:
        ret, frame = cap.read()
        if ret:
            # Create mirror view
            frame_mirrored = cv2.flip(frame, 1)
            
            # Add text
            cv2.putText(frame_mirrored, "Camera Test", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.putText(frame_mirrored, f"Time: {3 - int(time.time() - start_time)}s", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow("Simple Camera Test", frame_mirrored)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("❌ Frame capture failed")
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Camera test completed!")
    print("🎯 Your camera is working - you can now use the main application!")
    
    return True

if __name__ == "__main__":
    try:
        simple_camera_test()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Try running as Administrator or restart your computer") 