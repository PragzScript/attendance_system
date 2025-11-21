import tkinter as tk
from tkinter import messagebox, RIDGE
import os
import cv2
import csv
import pandas as pd
import numpy as np
import threading
import time
import sys
import subprocess
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
haarcasecade_path = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")
trainimagelabel_path = os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml")
trainimage_path = os.path.join(BASE_DIR, "TrainingImage")
studentdetail_path = os.path.join(BASE_DIR, "StudentDetails", "studentdetails.csv")
try:
    import pyttsx3  # Optional dependency
except Exception:
    pyttsx3 = None

def speak_text(message: str) -> bool:
    """Speak text aloud. Try pyttsx3, then Windows PowerShell fallback. Return True if spoken."""
    # Try pyttsx3 (cross-platform, offline)
    try:
        if pyttsx3 is not None:
            engine = pyttsx3.init()
            engine.say(message)
            engine.runAndWait()
            return True
    except Exception:
        pass

    # Fallback: Windows PowerShell System.Speech
    try:
        if os.name == 'nt':
            cmd = [
                'powershell', '-NoProfile', '-Command',
                "Add-Type -AssemblyName System.Speech; (New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak([Console]::In.ReadToEnd())"
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            proc.communicate(input=message.encode('utf-8'), timeout=10)
            return True
    except Exception:
        pass

    return False



def initialize_camera():
    """
    Robust camera initialization that works with different OpenCV versions
    and camera backends
    """
    camera = None
    
    # First, try to release any existing camera instances
    try:
        temp_cap = cv2.VideoCapture(0)
        if temp_cap.isOpened():
            temp_cap.release()
            time.sleep(0.5)  # Give time for camera to be released
    except:
        pass
    
    # Fast path: try the simplest default that worked in your test
    try:
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            print("Camera initialized with default (index 0)")
            return camera
        else:
            camera.release()
            time.sleep(0.2)
    except Exception as e:
        print(f"Default open failed: {e}")
        try:
            camera.release()
        except:
            pass
        time.sleep(0.2)

    # Try different camera indices and backends - check if attributes exist first
    camera_indices = [0, 1, 2, 3]
    backends = []
    
    # Check which OpenCV constants are available and build candidate list
    if hasattr(cv2, 'CAP_DSHOW'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_DSHOW))  # Windows DirectShow
    if hasattr(cv2, 'CAP_MSMF'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_MSMF))   # Windows Media Foundation
    if hasattr(cv2, 'CAP_ANY'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_ANY))    # Auto-detect
    if hasattr(cv2, 'CAP_V4L2'):
        for idx in camera_indices:
            backends.append((idx, cv2.CAP_V4L2))   # Linux Video4Linux2
    
    # Always try default backend for each index
    for idx in camera_indices:
        backends.append((idx, None))  # Default
    
    print(f"Available camera candidates: {backends}")
    
    for camera_index, backend in backends:
        try:
            if backend is not None:
                camera = cv2.VideoCapture(camera_index, backend)
            else:
                camera = cv2.VideoCapture(camera_index)
            
            if camera.isOpened():
                print(f"Camera initialized successfully on index {camera_index} with backend: {backend}")
                return camera
            else:
                camera.release()
                time.sleep(0.2)
        except Exception as e:
            print(f"Failed to initialize camera on index {camera_index} with backend {backend}: {e}")
            if camera is not None:
                camera.release()
            time.sleep(0.2)
            continue
    
    # If all backends fail, try the simplest approach
    try:
        camera = cv2.VideoCapture(0)
        if camera.isOpened():
            print("Camera initialized with default backend")
            return camera
    except Exception as e:
        print(f"Failed to initialize camera with default backend: {e}")
    
    return None


def calculate_face_similarity(face1, face2):
    """
    Calculate similarity between two face images using histogram comparison
    Returns a similarity score (0-1, where 1 is identical)
    """
    try:
        # Resize both faces to same size for comparison
        face1_resized = cv2.resize(face1, (100, 100))
        face2_resized = cv2.resize(face2, (100, 100))
        
        # Calculate histogram similarity
        hist1 = cv2.calcHist([face1_resized], [0], None, [256], [0, 256])
        hist2 = cv2.calcHist([face2_resized], [0], None, [256], [0, 256])
        
        # Normalize histograms
        cv2.normalize(hist1, hist1, 0, 1, cv2.NORM_MINMAX)
        cv2.normalize(hist2, hist2, 0, 1, cv2.NORM_MINMAX)
        
        # Calculate correlation
        similarity = cv2.compareHist(hist1, hist2, cv2.HISTCMP_CORREL)
        
        # Convert correlation to 0-1 scale
        similarity = (similarity + 1) / 2
        
        return similarity
    except Exception as e:
        print(f"Error calculating face similarity: {e}")
        return 0


def count_orb_matches(face1, face2) -> int:
    """
    Count good ORB feature matches between two grayscale face crops.
    """
    try:
        orb = cv2.ORB_create(nfeatures=500)
        kp1, des1 = orb.detectAndCompute(face1, None)
        kp2, des2 = orb.detectAndCompute(face2, None)
        if des1 is None or des2 is None:
            return 0
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)
        # Consider only reasonably close matches
        good = [m for m in matches if m.distance < 50]
        return len(good)
    except Exception as e:
        print(f"Error in ORB matching: {e}")
        return 0


def get_next_enrollment_number(existing_enrollments):
    """
    Find the next available enrollment number
    Returns the next sequential number (e.g., 001, 002, 003...)
    """
    try:
        # Convert to integers and sort
        numbers = []
        for enrollment in existing_enrollments:
            try:
                num = int(enrollment)
                numbers.append(num)
            except ValueError:
                continue
        
        if not numbers:
            return "001"
        
        # Find the next available number
        numbers.sort()
        next_num = 1
        for num in numbers:
            if next_num == num:
                next_num += 1
            else:
                break
        
        # Format as 3-digit string with leading zeros
        return f"{next_num:03d}"
        
    except Exception as e:
        print(f"Error finding next enrollment number: {e}")
        return "001"

def check_face_duplicate(current_face, trainimage_path, threshold=0.98, orb_min_matches=120):
    """
    Check if the current face already exists in the training database
    Returns True if duplicate found, False otherwise
    
    ADJUSTED THRESHOLDS:
    - Histogram similarity threshold increased to 0.98 (was 0.95) - only blocks nearly identical faces
    - ORB matches threshold increased to 120 (was 80) - requires more feature matches
    - LBPH confidence threshold lowered to 25.0 (was 40.0) - only very confident matches
    """
    try:
        if not os.path.exists(trainimage_path):
            return False, 0
        
        # Check if there are any training images at all
        has_training_images = False
        for folder_name in os.listdir(trainimage_path):
            folder_path = os.path.join(trainimage_path, folder_name)
            if os.path.isdir(folder_path) and os.listdir(folder_path):
                has_training_images = True
                break
        
        if not has_training_images:
            print("No training images found, allowing registration")
            return False, 0
            
        detector = cv2.CascadeClassifier(haarcasecade_path)
        
        for folder_name in os.listdir(trainimage_path):
            folder_path = os.path.join(trainimage_path, folder_name)
            if not os.path.isdir(folder_path):
                continue
                
            for filename in os.listdir(folder_path):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    image_path = os.path.join(folder_path, filename)
                    try:
                        # Load existing face image
                        existing_image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                        if existing_image is None:
                            continue
                            
                        # Detect faces in existing image
                        existing_faces = detector.detectMultiScale(existing_image, 1.2, 5)
                        
                        for (x, y, w, h) in existing_faces:
                            existing_face = existing_image[y:y+h, x:x+w]
                            
                            # Calculate similarities
                            similarity = calculate_face_similarity(current_face, existing_face)
                            orb_matches = count_orb_matches(current_face, existing_face)
                            
                            print(f"Checking similarity: {similarity:.3f}, ORB matches: {orb_matches}")
                            
                            # Treat as duplicate only if BOTH metrics are VERY strong
                            if similarity >= threshold and orb_matches >= orb_min_matches:
                                print(f"Duplicate detected with both high similarity ({similarity:.3f}) and ORB matches ({orb_matches})")
                                return True, float(similarity)
                                
                    except Exception as e:
                        print(f"Error processing {image_path}: {e}")
                        continue
                        
        # If NOT conclusively duplicate by histogram+ORB, try LBPH recognizer
        try:
            faces, labels = [], []
            for folder_name in os.listdir(trainimage_path):
                folder_path = os.path.join(trainimage_path, folder_name)
                if not os.path.isdir(folder_path):
                    continue
                for filename in os.listdir(folder_path):
                    if filename.lower().endswith((".jpg", ".jpeg", ".png")):
                        image_path = os.path.join(folder_path, filename)
                        try:
                            img_gray = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                            if img_gray is None:
                                continue
                            rects = detector.detectMultiScale(img_gray, 1.2, 5)
                            for (x, y, w, h) in rects:
                                faces.append(img_gray[y:y+h, x:x+w])
                                # Use a synthetic integer label sequence independent of enrollment
                                labels.append(len(labels) + 1)
                        except Exception:
                            continue
            if len(faces) >= 5:  # Need enough samples to make prediction meaningful
                recognizer = cv2.face.LBPHFaceRecognizer_create()
                recognizer.train(faces, np.array(labels))
                # Predict on current cropped face
                try:
                    label_pred, confidence = recognizer.predict(current_face)
                    print(f"LBPH confidence: {confidence:.2f}")
                    # Lower confidence is better; treat as duplicate if EXTREMELY confident match
                    if confidence <= 25.0:  # Much more strict - only extremely confident matches
                        print(f"LBPH duplicate detected with very low confidence: {confidence:.2f}")
                        return True, float(1.0 - min(confidence, 100.0)/100.0)
                except Exception as e:
                    print(f"LBPH prediction error: {e}")
                    pass
        except Exception as e:
            print(f"LBPH duplicate check error: {e}")

        print("No duplicate detected, allowing registration")
        return False, 0
        
    except Exception as e:
        print(f"Error in face duplicate check: {e}")
        return False, 0


# --- REGISTRATION THREAD ---
def TakeImage(l1, l2, haarcasecade_path, trainimage_path, studentdetail_path, message, text_to_speech):
    def worker():
        Enrollment = l1.strip()
        Name = l2.strip()
        if not Enrollment or not Name:
            t = 'Please Enter Enrollment Number & Name.'
            message.config(text=t)
            text_to_speech(t)
            return

        # Auto-suggest next enrollment number if current one is taken
        if os.path.exists(studentdetail_path):
            df = pd.read_csv(studentdetail_path, dtype=str)
            if Enrollment in df["Enrollment"].astype(str).values:
                # Find the next available enrollment number
                existing_enrollments = df["Enrollment"].astype(str).values
                next_enrollment = get_next_enrollment_number(existing_enrollments)
                existing_name = df[df["Enrollment"].astype(str) == Enrollment]["Name"].values[0]
                res = f"Enrollment {Enrollment} already exists for '{existing_name}'. Suggested enrollment: {next_enrollment}"
                message.config(text=res)
                text_to_speech(f"Enrollment number already exists. Suggested number: {next_enrollment}")
                return
        else:
            os.makedirs(os.path.dirname(studentdetail_path), exist_ok=True)
            with open(studentdetail_path, "w", newline='') as csvFile:
                writer = csv.writer(csvFile, delimiter=",")
                writer.writerow(["Enrollment", "Name"])

        # Update message to show camera is opening
        message.config(text="Opening camera... Please wait")
        text_to_speech("Opening camera for face registration")

        try:
            cam = initialize_camera()
            if cam is None:
                res = "Camera initialization failed. This might be an OpenCV issue. Please run 'python fix_camera_issue.py' to fix it."
                message.config(text=res)
                text_to_speech(res)
                return

            cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)  # Increased resolution for better preview
            cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            # Update message to show camera is ready
            message.config(text="Camera ready! Position yourself in frame and press SPACE to start capture")
            text_to_speech("Camera is ready. Position yourself and press space to start")

            detector = cv2.CascadeClassifier(haarcasecade_path)
            sampleNum = 0
            directory = f"{Enrollment}_{Name}"
            path = os.path.join(trainimage_path, directory)
            os.makedirs(path, exist_ok=True)
            
            # Flag to track if we've shown the duplicate face warning
            duplicate_warning_shown = False
            preview_mode = True  # Start in preview mode
            
            # Show first frame immediately to open camera window
            ret, first_frame = cam.read()
            if ret:
                # Create mirror view of first frame
                first_frame_mirrored = cv2.flip(first_frame, 1)
                cv2.putText(first_frame_mirrored, "PREVIEW MODE", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                cv2.putText(first_frame_mirrored, "Position yourself in frame", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(first_frame_mirrored, "Press SPACE to start capture", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(first_frame_mirrored, "Press Q to quit", (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.imshow("Face Registration (Mirror View)", first_frame_mirrored)
                cv2.waitKey(1)  # Show the window immediately
                time.sleep(0.1)  # Small delay to ensure window is displayed
            
            while True:
                ret, img = cam.read()
                if not ret:
                    res = "Failed to capture image from camera."
                    message.config(text=res)
                    text_to_speech(res)
                    break
                    
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = detector.detectMultiScale(gray, 1.2, 5)
                
                # Draw face detection rectangles
                for (x, y, w, h) in faces:
                    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(img, "Face Detected", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Flip the image horizontally to create mirror effect
                img_mirrored = cv2.flip(img, 1)
                
                if preview_mode:
                    # Preview mode - show instructions
                    cv2.putText(img_mirrored, "PREVIEW MODE", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                    cv2.putText(img_mirrored, "Position yourself in frame", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(img_mirrored, "Press SPACE to start capture", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(img_mirrored, "Press Q to quit", (10, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    # Check for space key to start capture
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord(' '):  # Space key
                        preview_mode = False
                        message.config(text="Starting face capture... Press 'Q' to stop early")
                        text_to_speech("Starting face capture. Stay still and look at the camera")
                        continue
                    elif key == ord('q'):
                        break
                        
                else:
                    # Capture mode - save images
                    for (x, y, w, h) in faces:
                        current_face = gray[y:y+h, x:x+w]
                        
                        # Check for face duplicates before saving
                        if not duplicate_warning_shown:
                            is_duplicate, similarity = check_face_duplicate(current_face, trainimage_path)
                            if is_duplicate:
                                res = f"This face appears already registered (similarity {similarity:.2f}). Registration blocked."
                                print(f"Duplicate detected: similarity={similarity:.2f}")
                                message.config(text=res)
                                text_to_speech(res)
                                duplicate_warning_shown = True
                                cam.release()
                                cv2.destroyAllWindows()
                                return
                            else:
                                print(f"No duplicate found: similarity={similarity:.2f}")
                        
                        # Save the face image
                        sampleNum += 1
                        img_filename = f"{Name}_{Enrollment}_{sampleNum}.jpg"
                        img_path = os.path.join(path, img_filename)
                        cv2.imwrite(img_path, current_face)
                        
                        # Update display
                        cv2.putText(img_mirrored, f"Images Saved: {sampleNum}/50", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                        cv2.putText(img_mirrored, "CAPTURE MODE", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                        cv2.putText(img_mirrored, f"Press Q to stop early", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                        
                        # Check if we've captured enough images
                        if sampleNum >= 50:
                            break
                    
                    # Check for quit key
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                    
                    # Check if we've captured enough images
                    if sampleNum >= 50:
                        break
                
                # Show the mirrored image
                cv2.imshow("Face Registration (Mirror View)", img_mirrored)
                    
            cam.release()
            cv2.destroyAllWindows()

            if sampleNum > 0:
                row = [Enrollment, Name]
                with open(studentdetail_path, "a+", newline='') as csvFile:
                    writer = csv.writer(csvFile, delimiter=",")
                    writer.writerow(row)
                res = f"Images Saved for ER No: {Enrollment} Name: {Name}"
                message.config(text=res)
                text_to_speech(res)
            else:
                res = "No face images were captured."
                message.config(text=res)
                text_to_speech(res)
                
        except Exception as e:
            F = f"An error occurred: {e}"
            message.config(text=F)
            text_to_speech(F)
            
    threading.Thread(target=worker, daemon=True).start()


# --- TRAINING THREAD ---
def TrainImage(haarcasecade_path, trainimage_path, trainimagelabel_path, message, text_to_speech):
    def getImagesAndLabels(trainimage_path, haarcasecade_path):
        detector = cv2.CascadeClassifier(haarcasecade_path)
        faces, Ids = [], []
        for folder_name in os.listdir(trainimage_path):
            folder_path = os.path.join(trainimage_path, folder_name)
            if not os.path.isdir(folder_path):
                continue
            for filename in os.listdir(folder_path):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    image_path = os.path.join(folder_path, filename)
                    try:
                        pilImage = Image.open(image_path).convert("L")
                        imageNp = np.array(pilImage, "uint8")
                        faces_rects = detector.detectMultiScale(imageNp)
                        if len(faces_rects) == 0:
                            continue
                        parts = filename.split("_")
                        if len(parts) < 3:
                            continue
                        try:
                            Id = int(parts[1])
                        except ValueError:
                            continue
                        for (x, y, w, h) in faces_rects:
                            faces.append(imageNp[y:y+h, x:x+w])
                            Ids.append(Id)
                    except Exception as e:
                        print(f"Error processing {image_path}: {e}")
        return faces, Ids

    def worker():
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        faces, Ids = getImagesAndLabels(trainimage_path, haarcasecade_path)
        if len(faces) > 0 and len(Ids) > 0:
            recognizer.train(faces, np.array(Ids))
            os.makedirs(os.path.dirname(trainimagelabel_path), exist_ok=True)
            recognizer.save(trainimagelabel_path)
            res = f"Image trained successfully. {len(faces)} faces, {len(set(Ids))} unique IDs."
            message.config(text=res)
            text_to_speech(res)
        else:
            res = "No valid faces found for training. Please check your images."
            message.config(text=res)
            text_to_speech(res)
    threading.Thread(target=worker, daemon=True).start()


# --- REGISTRATION GUI ---
def register_window():
    root = tk.Tk()
    root.title("Student Registration & Training")
    root.geometry("500x380")
    root.resizable(0, 0)

    tk.Label(root, text="Enrollment", width=10, height=1, font=("times", 20, "bold")).place(x=30, y=30)
    tk.Label(root, text="Name", width=10, height=1, font=("times", 20, "bold")).place(x=30, y=100)

    enrollment_var = tk.StringVar()
    name_var = tk.StringVar()

    enrollment_entry = tk.Entry(root, textvariable=enrollment_var, width=20, font=("times", 20, "bold"))
    enrollment_entry.place(x=200, y=30)
    name_entry = tk.Entry(root, textvariable=name_var, width=20, font=("times", 20, "bold"))
    name_entry.place(x=200, y=100)

    status_label = tk.Label(root, text="", fg="blue", font=("times", 15, "bold"), wraplength=400, justify=tk.LEFT)
    status_label.place(x=30, y=240)

    def text_to_speech(msg):
        if not speak_text(msg):
            print("TTS:", msg)

    def on_register():
        TakeImage(
            enrollment_var.get(),
            name_var.get(),
            haarcasecade_path,
            trainimage_path,
            studentdetail_path,
            status_label,
            text_to_speech
        )

    def on_train():
        TrainImage(
            haarcasecade_path,
            trainimage_path,
            trainimagelabel_path,
            status_label,
            text_to_speech
        )

    def suggest_next_enrollment():
        """Suggest the next available enrollment number"""
        try:
            if os.path.exists(studentdetail_path):
                df = pd.read_csv(studentdetail_path, dtype=str)
                existing_enrollments = df["Enrollment"].astype(str).values
                next_enrollment = get_next_enrollment_number(existing_enrollments)
                enrollment_var.set(next_enrollment)
                status_label.config(text=f"Suggested enrollment number: {next_enrollment}", fg="green")
                text_to_speech(f"Suggested enrollment number: {next_enrollment}")
            else:
                enrollment_var.set("001")
                status_label.config(text="Suggested enrollment number: 001", fg="green")
                text_to_speech("Suggested enrollment number: 001")
        except Exception as e:
            status_label.config(text=f"Error suggesting enrollment: {e}", fg="red")
            print(f"Error suggesting enrollment: {e}")

    tk.Button(root, text="Register", width=16, font=("times", 16, "bold"), command=on_register, bg="deep sky blue", fg="white").place(x=60, y=170)
    tk.Button(root, text="Train Image", width=16, font=("times", 16, "bold"), command=on_train, bg="orange", fg="white").place(x=270, y=170)
    tk.Button(root, text="Suggest Next", width=16, font=("times", 14, "bold"), command=suggest_next_enrollment, bg="light green", fg="black").place(x=60, y=210)

    root.mainloop()


if __name__ == "__main__":
    # Create directories if they do not exist
    os.makedirs(trainimage_path, exist_ok=True)
    os.makedirs(os.path.dirname(trainimagelabel_path), exist_ok=True)
    os.makedirs(os.path.dirname(studentdetail_path), exist_ok=True)
    register_window()