#!/usr/bin/env python3
"""
Test script for mirror view functionality
This demonstrates how the camera now shows a mirror image
"""

import cv2
import numpy as np
from takeImage import initialize_camera

def test_mirror_view():
    """Test the mirror view functionality"""
    print("=== Testing Mirror View Functionality ===\n")
    
    print("🪞 NEW FEATURE: Mirror View Camera")
    print("=" * 50)
    print("1. Camera opens with mirror effect")
    print("   - Left becomes right, right becomes left")
    print("   - Natural movement like looking in a mirror")
    print("   - Better user experience for positioning")
    print()
    
    print("2. How Mirror View Works")
    print("   - Original camera image is captured")
    print("   - cv2.flip(image, 1) creates horizontal flip")
    print("   - All text and overlays are drawn on flipped image")
    print("   - Students see themselves naturally")
    print()
    
    print("3. Benefits of Mirror View")
    print("   ✅ Natural left/right movement")
    print("   ✅ Intuitive positioning")
    print("   ✅ Professional camera app feel")
    print("   ✅ Better user experience")
    print()
    
    print("🎥 Testing camera with mirror view...")
    
    # Initialize camera
    cam = initialize_camera()
    if cam is None:
        print("❌ Camera initialization failed!")
        return False
    
    print("✅ Camera opened successfully")
    print("👁️ You should see yourself in mirror view now!")
    print("⌨️ Press Q to quit the test")
    
    # Test mirror view for 5 seconds
    start_time = cv2.getTickCount()
    duration = 5.0  # 5 seconds
    
    while True:
        ret, frame = cam.read()
        if not ret:
            print("❌ Failed to capture frame")
            break
        
        # Create mirror view
        frame_mirrored = cv2.flip(frame, 1)
        
        # Add text overlay to show it's working
        cv2.putText(frame_mirrored, "MIRROR VIEW TEST", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.putText(frame_mirrored, "Move left/right to test mirror effect", (10, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Calculate remaining time
        elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
        remaining = max(0, duration - elapsed)
        cv2.putText(frame_mirrored, f"Time: {remaining:.1f}s", (10, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Show the mirrored frame
        cv2.imshow("Mirror View Test", frame_mirrored)
        
        # Check for quit or timeout
        if cv2.waitKey(1) & 0xFF == ord('q') or remaining <= 0:
            break
    
    # Cleanup
    cam.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Mirror view test completed!")
    print("🎯 Now when you use the main application:")
    print("   1. Camera opens immediately")
    print("   2. You see yourself in mirror view")
    print("   3. Press SPACE to start capture")
    print("   4. Natural left/right movement for positioning")
    
    return True

if __name__ == "__main__":
    try:
        test_mirror_view()
    except KeyboardInterrupt:
        print("\n\n⏹️ Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}") 