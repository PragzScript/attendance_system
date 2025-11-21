#!/usr/bin/env python3
"""
Fix Camera Issue Script
This will diagnose and fix the OpenCV camera problem
"""

import sys
import subprocess

def check_opencv():
    """Check OpenCV installation"""
    print("🔍 Checking OpenCV installation...")
    
    try:
        import cv2
        print(f"✅ OpenCV version: {cv2.__version__}")
        
        # Check if VideoCapture exists
        if hasattr(cv2, 'VideoCapture'):
            print("✅ VideoCapture is available")
        else:
            print("❌ VideoCapture is NOT available - OpenCV is corrupted!")
            return False
            
        # Test basic camera access
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                print("✅ Camera opens successfully")
                cap.release()
                return True
            else:
                print("❌ Camera opens but doesn't initialize")
                return False
        except Exception as e:
            print(f"❌ Camera test failed: {e}")
            return False
            
    except ImportError:
        print("❌ OpenCV not installed")
        return False
    except Exception as e:
        print(f"❌ OpenCV error: {e}")
        return False

def fix_opencv():
    """Fix OpenCV installation"""
    print("\n🔧 Fixing OpenCV installation...")
    
    print("1. Uninstalling current OpenCV...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "opencv-python", "opencv-contrib-python"], 
                      capture_output=True, text=True)
        print("✅ OpenCV uninstalled")
    except Exception as e:
        print(f"⚠️ Uninstall warning: {e}")
    
    print("\n2. Installing fresh OpenCV...")
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "install", "opencv-contrib-python"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ OpenCV installed successfully")
        else:
            print(f"❌ Installation failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Installation error: {e}")
        return False
    
    return True

def main():
    """Main function"""
    print("🎥 Camera Issue Fixer")
    print("=" * 40)
    
    # Check current status
    if check_opencv():
        print("\n✅ OpenCV is working correctly!")
        print("🎯 Try running the main application now:")
        print("   python attendance.py")
        return
    
    print("\n❌ OpenCV has issues - fixing now...")
    
    # Fix OpenCV
    if fix_opencv():
        print("\n🔄 Testing fixed installation...")
        if check_opencv():
            print("\n🎉 OpenCV fixed successfully!")
            print("🎯 Now try running the main application:")
            print("   python attendance.py")
        else:
            print("\n❌ Fix didn't work. Try manual steps:")
            print("1. Close all Python windows")
            print("2. Open Command Prompt as Administrator")
            print("3. Run: pip uninstall opencv-python opencv-contrib-python -y")
            print("4. Run: pip install opencv-contrib-python")
    else:
        print("\n❌ Automatic fix failed. Manual steps:")
        print("1. Close all Python windows")
        print("2. Open Command Prompt as Administrator")
        print("3. Run: pip uninstall opencv-python opencv-contrib-python -y")
        print("4. Run: pip install opencv-contrib-python")

if __name__ == "__main__":
    main()





