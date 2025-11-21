import requests
import cv2
import numpy as np
import os

url = "http://192.168.0.6:8080/shot.jpg"  # Change to your IP Webcam URL

save_dir = "IPWebcamCaptures"
os.makedirs(save_dir, exist_ok=True)
img_count = 0

print("Press 'q' to quit, 's' to save a snapshot.")

while True:
    try:
        cam = requests.get(url, timeout=2)
        imgNp = np.array(bytearray(cam.content), dtype=np.uint8)
        img = cv2.imdecode(imgNp, cv2.IMREAD_COLOR)
        if img is not None:
            cv2.imshow("IP Camera", img)
        else:
            raise ValueError("Image decode failed.")
    except Exception as e:
        print("Failed to get image:", e)
        blank = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(blank, "No Camera Feed", (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
        cv2.imshow("IP Camera", blank)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    elif key == ord("s"):
        # Save the current frame if available
        if 'img' in locals() and img is not None:
            img_count += 1
            img_path = os.path.join(save_dir, f"ipcam_{img_count}.jpg")
            cv2.imwrite(img_path, img)
            print(f"Saved {img_path}")

cv2.destroyAllWindows()
