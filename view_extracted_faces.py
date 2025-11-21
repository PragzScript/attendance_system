#!/usr/bin/env python3
"""
Face Viewer - View all extracted faces from videos
Displays faces in a grid layout for easy review
"""

import cv2
import os
import numpy as np
from typing import List, Tuple

def load_face_images(faces_folder: str) -> List[Tuple[str, np.ndarray]]:
    """Load all face images from the extracted faces folder"""
    face_images = []
    
    if not os.path.exists(faces_folder):
        print(f"❌ Faces folder not found: {faces_folder}")
        return []
    
    # Get all face image files
    face_files = []
    for filename in os.listdir(faces_folder):
        if filename.startswith('face_') and filename.endswith('.jpg'):
            face_files.append(filename)
    
    # Sort by face number for better organization
    face_files.sort(key=lambda x: int(x.split('_')[1]))
    
    print(f"📁 Found {len(face_files)} face images")
    
    # Load each face image
    for filename in face_files:
        file_path = os.path.join(faces_folder, filename)
        try:
            face_img = cv2.imread(file_path)
            if face_img is not None:
                face_images.append((filename, face_img))
            else:
                print(f"⚠️ Could not load: {filename}")
        except Exception as e:
            print(f"❌ Error loading {filename}: {e}")
    
    return face_images

def create_face_grid(face_images: List[Tuple[str, np.ndarray]], 
                     max_width: int = 1920, max_height: int = 1080) -> np.ndarray:
    """Create a grid layout of all face images"""
    if not face_images:
        return None
    
    # Calculate grid dimensions
    n_faces = len(face_images)
    grid_cols = int(np.ceil(np.sqrt(n_faces)))
    grid_rows = int(np.ceil(n_faces / grid_cols))
    
    # Get dimensions of first face image
    face_height, face_width = face_images[0][1].shape[:2]
    
    # Calculate cell size (with some padding)
    cell_width = min(face_width + 20, max_width // grid_cols)
    cell_height = min(face_height + 40, max_height // grid_rows)  # Extra height for labels
    
    # Create grid canvas
    grid_width = grid_cols * cell_width
    grid_height = grid_rows * cell_height
    grid = np.ones((grid_height, grid_width, 3), dtype=np.uint8) * 240  # Light gray background
    
    # Place faces in grid
    for i, (filename, face_img) in enumerate(face_images):
        row = i // grid_cols
        col = i % grid_cols
        
        # Calculate position
        x = col * cell_width + 10
        y = row * cell_height + 10
        
        # Resize face image to fit cell
        face_resized = cv2.resize(face_img, (cell_width - 20, cell_height - 40))
        
        # Place face image
        grid[y:y+face_resized.shape[0], x:x+face_resized.shape[1]] = face_resized
        
        # Add filename label
        label = filename.replace('.jpg', '')
        cv2.putText(grid, label, (x, y + cell_height - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    
    return grid

def view_faces_interactive(faces_folder: str):
    """Interactive face viewer with navigation"""
    face_images = load_face_images(faces_folder)
    
    if not face_images:
        print("❌ No face images found to display")
        return
    
    print(f"🖼️ Displaying {len(face_images)} faces")
    print("💡 Controls:")
    print("   - Press 'n' for next face")
    print("   - Press 'p' for previous face")
    print("   - Press 'g' to show grid view")
    print("   - Press 'q' to quit")
    
    current_index = 0
    
    while True:
        filename, face_img = face_images[current_index]
        
        # Create display window
        window_name = f"Face {current_index + 1}/{len(face_images)}: {filename}"
        
        # Resize for display if too large
        display_img = face_img.copy()
        height, width = display_img.shape[:2]
        
        if width > 800 or height > 600:
            scale = min(800/width, 600/height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            display_img = cv2.resize(display_img, (new_width, new_height))
        
        # Add information overlay
        cv2.putText(display_img, f"Face {current_index + 1}/{len(face_images)}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(display_img, filename, (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(display_img, f"Size: {face_img.shape[1]}x{face_img.shape[0]}", (10, 80), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.imshow(window_name, display_img)
        
        # Handle key presses
        key = cv2.waitKey(0) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('n'):  # Next
            current_index = (current_index + 1) % len(face_images)
        elif key == ord('p'):  # Previous
            current_index = (current_index - 1) % len(face_images)
        elif key == ord('g'):  # Grid view
            show_grid_view(face_images)
        
        cv2.destroyAllWindows()
    
    cv2.destroyAllWindows()

def show_grid_view(face_images: List[Tuple[str, np.ndarray]]):
    """Show all faces in a grid layout"""
    print("🖼️ Creating grid view...")
    
    grid = create_face_grid(face_images)
    if grid is not None:
        # Resize grid to fit screen if too large
        height, width = grid.shape[:2]
        if width > 1920 or height > 1080:
            scale = min(1920/width, 1080/height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            grid = cv2.resize(grid, (new_width, new_height))
        
        cv2.imshow("All Extracted Faces - Grid View", grid)
        print("💡 Press any key to close grid view")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("❌ Could not create grid view")

def main():
    """Main function"""
    print("🖼️ Face Viewer - View Extracted Faces")
    print("=" * 50)
    
    # Path to extracted faces folder
    faces_folder = "ExtractedFaces"
    
    if not os.path.exists(faces_folder):
        print(f"❌ Extracted faces folder not found: {faces_folder}")
        print("💡 Please run the face extraction system first")
        return
    
    # Check if we have face images
    face_files = [f for f in os.listdir(faces_folder) if f.startswith('face_') and f.endswith('.jpg')]
    
    if not face_files:
        print("❌ No face images found")
        print("💡 Please run the face extraction system first")
        return
    
    print(f"📁 Found {len(face_files)} face images in {faces_folder}")
    print(f"🎯 Starting interactive face viewer...")
    
    try:
        view_faces_interactive(faces_folder)
    except KeyboardInterrupt:
        print("\n\n⏹️ Viewer interrupted by user")
    except Exception as e:
        print(f"\n❌ Viewer failed with error: {e}")
    finally:
        cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
