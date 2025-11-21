import os
import cv2
import numpy as np
from PIL import Image
import threading

def TrainImage(haarcasecade_path, trainimage_path, trainimagelabel_path, message, text_to_speech):
    def worker():
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        faces, Ids = getImagesAndLabels(trainimage_path, haarcasecade_path)
        if len(faces) > 0 and len(Ids) > 0:
            recognizer.train(faces, np.array(Ids))
            recognizer.save(trainimagelabel_path)
            res = f"Image trained successfully. {len(faces)} faces, {len(set(Ids))} unique IDs."
            message.configure(text=res)
            text_to_speech(res)
        else:
            res = "No valid faces found for training. Please check your images."
            message.configure(text=res)
            text_to_speech(res)
    threading.Thread(target=worker, daemon=True).start()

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
                        print(f"Warning: No face found in {filename}, skipping.")
                        continue
                    parts = filename.split("_")
                    if len(parts) < 3:
                        print(f"Filename format incorrect: {filename}, skipping.")
                        continue
                    try:
                        Id = int(parts[1])
                    except ValueError:
                        print(f"Enrollment number not numeric in: {filename}, skipping.")
                        continue
                    for (x, y, w, h) in faces_rects:
                        faces.append(imageNp[y:y+h, x:x+w])
                        Ids.append(Id)
                except Exception as e:
                    print(f"Error processing {image_path}: {e}")
    print(f"Total faces found for training: {len(faces)}")
    return faces, Ids
