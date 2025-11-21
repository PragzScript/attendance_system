@echo off
title Attendance Management System
color 0A

echo.
echo ========================================
echo    🎯 ATTENDANCE MANAGEMENT SYSTEM
echo ========================================
echo.
echo 🚀 Starting your Face Recognition System...
echo.
echo 💡 TIP: The main application now has scrolling!
echo    Use mouse wheel to access all features.
echo.
echo 📋 Available Options:
echo.
echo   1. Main Application (Recommended)
echo   2. Timetable Manager
echo   3. Seventh Semester Schedule Viewer
echo   4. Student Registration
echo   5. Train Face Recognition Model
echo   6. Take Attendance
echo   7. View Attendance Reports
echo   8. Test Camera
echo   9. Test Timetable
echo   0. Exit
echo.
set /p choice="Enter your choice (1-9, 0 to exit): "

if "%choice%"=="1" (
    echo.
    echo 🎯 Launching Main Application...
    python attendance.py
    goto end
)

if "%choice%"=="2" (
    echo.
    echo 📅 Launching Timetable Manager...
    python timetable_manager.py
    goto end
)

if "%choice%"=="3" (
    echo.
    echo 🎓 Launching Seventh Semester Schedule Viewer...
    python seventh_semester_timetable_viewer_fixed.py
    goto end
)

if "%choice%"=="4" (
    echo.
    echo 📸 Launching Student Registration...
    python takeImage.py
    goto end
)

if "%choice%"=="5" (
    echo.
    echo 🤖 Launching Model Training...
    python trainImage.py
    goto end
)

if "%choice%"=="6" (
    echo.
    echo 📊 Launching Attendance System...
    python automaticAttendance.py
    goto end
)

if "%choice%"=="7" (
    echo.
    echo 📈 Launching Attendance Reports...
    python show_attendance.py
    goto end
)

if "%choice%"=="8" (
    echo.
    echo 🎥 Testing Camera...
    python test_camera_robust.py
    goto end
)

if "%choice%"=="9" (
    echo.
    echo 📅 Testing Timetable...
    python demo_timetable.py
    goto end
)

if "%choice%"=="0" (
    echo.
    echo 👋 Goodbye!
    goto end
)

echo.
echo ❌ Invalid choice. Please try again.
pause
goto start

:end
echo.
echo ✅ Operation completed!
echo.
echo 📚 Documentation:
echo    - USAGE_GUIDE.md (Complete usage instructions)
echo    - SETUP_COMPLETE.md (Setup summary)
echo    - PROJECT_FLOW_DOCUMENTATION.md (System overview)
echo.
pause
