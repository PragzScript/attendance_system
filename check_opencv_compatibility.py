#!/usr/bin/env python3
"""
OpenCV Compatibility Checker
This script checks what OpenCV features are available on your system
"""

import cv2
import sys

def check_opencv_compatibility():
    """Check OpenCV compatibility and available features"""
    print("=== OpenCV Compatibility Check ===\n")
    
    # Check OpenCV version
    print(f"📦 OpenCV Version: {cv2.__version__}")
    print(f"🐍 Python Version: {sys.version}")
    
    # Check basic VideoCapture functionality
    print("\n🎥 VideoCapture Check:")
    try:
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Basic VideoCapture(0) works")
            cap.release()
        else:
            print("❌ Basic VideoCapture(0) failed")
    except Exception as e:
        print(f"❌ VideoCapture error: {e}")
    
    # Check available camera backends
    print("\n🔧 Camera Backend Constants:")
    backend_constants = [
        'CAP_DSHOW',    # Windows DirectShow
        'CAP_MSMF',     # Windows Media Foundation
        'CAP_ANY',      # Auto-detect
        'CAP_V4L2',     # Linux Video4Linux2
        'CAP_GSTREAMER', # GStreamer
        'CAP_FFMPEG',   # FFmpeg
    ]
    
    available_backends = []
    for constant in backend_constants:
        if hasattr(cv2, constant):
            value = getattr(cv2, constant)
            print(f"✅ {constant}: {value}")
            available_backends.append(constant)
        else:
            print(f"❌ {constant}: Not available")
    
    # Check face detection
    print("\n👤 Face Detection Check:")
    try:
        face_cascade = cv2.CascadeClassifier()
        print("✅ CascadeClassifier available")
    except Exception as e:
        print(f"❌ CascadeClassifier error: {e}")
    
    # Check face recognition
    print("\n🔍 Face Recognition Check:")
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        print("✅ LBPHFaceRecognizer available")
    except Exception as e:
        print(f"❌ LBPHFaceRecognizer error: {e}")
    
    # Recommendations
    print("\n💡 Recommendations:")
    if 'CAP_DSHOW' not in available_backends:
        print("⚠️  CAP_DSHOW not available - you may have basic OpenCV")
        print("   Consider installing: pip install opencv-contrib-python")
    
    if not hasattr(cv2, 'face'):
        print("⚠️  Face recognition module not available")
        print("   Consider installing: pip install opencv-contrib-python")
    
    print("\n🎯 Summary:")
    if len(available_backends) > 1:
        print("✅ Your OpenCV installation supports multiple camera backends")
    else:
        print("⚠️  Limited camera backend support")
    
    if hasattr(cv2, 'face'):
        print("✅ Face recognition features available")
    else:
        print("❌ Face recognition features missing")
    
    return len(available_backends) > 1 and hasattr(cv2, 'face')

if __name__ == "__main__":
    try:
        is_compatible = check_opencv_compatibility()
        if is_compatible:
            print("\n🎉 Your OpenCV installation is fully compatible!")
        else:
            print("\n⚠️  Your OpenCV installation has limited functionality")
            print("   Consider upgrading to opencv-contrib-python")
    except Exception as e:
        print(f"\n❌ Error during compatibility check: {e}") 