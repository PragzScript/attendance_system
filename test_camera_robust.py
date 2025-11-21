#!/usr/bin/env python3
"""
Robust Camera Test with Troubleshooting
This script tests camera access and provides solutions for common issues
"""

import cv2
import time
import sys

def test_camera_access():
    """Test camera access with detailed error reporting"""
    print("=== Robust Camera Test with Troubleshooting ===\n")
    
    print("🔍 Testing camera access...")
    
    # Test 1: Basic camera access
    print("\n1️⃣ Testing basic camera access...")
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Basic camera access successful")
            cap.release()
        else:
            print("❌ Basic camera access failed")
            return False
    except Exception as e:
        print(f"❌ Basic camera access error: {e}")
        return False
    
    # Test 2: Camera with different backends
    print("\n2️⃣ Testing camera with different backends...")
    backends = [
        (0, None),           # Default
        (0, cv2.CAP_DSHOW),  # Windows DirectShow
        (0, cv2.CAP_MSMF),   # Windows Media Foundation
    ]
    
    working_camera = None
    for camera_index, backend in backends:
        try:
            if backend is not None:
                cap = cv2.VideoCapture(camera_index, backend)
            else:
                cap = cv2.VideoCapture(camera_index)
            
            if cap.isOpened():
                print(f"✅ Camera works with backend: {backend}")
                working_camera = cap
                break
            else:
                cap.release()
        except Exception as e:
            print(f"❌ Backend {backend} failed: {e}")
            continue
    
    if working_camera is None:
        print("❌ No camera backends worked")
        return False
    
    # Test 3: Frame capture
    print("\n3️⃣ Testing frame capture...")
    try:
        ret, frame = working_camera.read()
        if ret:
            print(f"✅ Frame captured successfully: {frame.shape}")
        else:
            print("❌ Frame capture failed")
            working_camera.release()
            return False
    except Exception as e:
        print(f"❌ Frame capture error: {e}")
        working_camera.release()
        return False
    
    # Test 4: Live preview
    print("\n4️⃣ Testing live preview (5 seconds)...")
    print("👁️ You should see yourself on camera now!")
    print("⌨️ Press Q to quit early")
    
    start_time = time.time()
    while time.time() - start_time < 5:
        ret, frame = working_camera.read()
        if ret:
            # Create mirror view
            frame_mirrored = cv2.flip(frame, 1)
            
            # Add text overlay
            cv2.putText(frame_mirrored, "CAMERA TEST", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            cv2.putText(frame_mirrored, f"Time: {5 - int(time.time() - start_time)}s", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame_mirrored, "Press Q to quit", (10, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow("Camera Test", frame_mirrored)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            print("❌ Frame capture failed during preview")
            break
    
    # Cleanup
    working_camera.release()
    cv2.destroyAllWindows()
    
    print("\n✅ Camera test completed successfully!")
    return True

def troubleshoot_camera_issues():
    """Provide troubleshooting steps for common camera issues"""
    print("\n🔧 Camera Troubleshooting Guide")
    print("=" * 50)
    
    print("\n❌ Common Issues & Solutions:")
    
    print("\n1. Camera in use by another application:")
    print("   - Close other camera apps (Zoom, Teams, etc.)")
    print("   - Check Task Manager for camera-using processes")
    print("   - Restart your computer")
    
    print("\n2. Camera permissions:")
    print("   - Check Windows Privacy Settings > Camera")
    print("   - Ensure camera access is allowed for Python")
    print("   - Try running as Administrator")
    
    print("\n3. Camera drivers:")
    print("   - Update camera drivers in Device Manager")
    print("   - Check Windows Update for driver updates")
    print("   - Reinstall camera drivers")
    
    print("\n4. Hardware issues:")
    print("   - Check if camera works in other apps")
    print("   - Try different USB port (if external)")
    print("   - Test camera in Windows Camera app")
    
    print("\n5. Python/OpenCV issues:")
    print("   - Reinstall OpenCV: pip install opencv-contrib-python --force-reinstall")
    print("   - Check Python version compatibility")
    print("   - Try different Python environment")

def main():
    """Main test function"""
    print("🎥 Starting robust camera test...\n")
    
    try:
        success = test_camera_access()
        
        if success:
            print("\n🎉 Camera is working perfectly!")
            print("✅ You can now use the main application")
            print("✅ Camera window will open immediately")
            print("✅ Mirror view will work correctly")
        else:
            print("\n⚠️ Camera test failed")
            troubleshoot_camera_issues()
            
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        troubleshoot_camera_issues()

if __name__ == "__main__":
    main() 