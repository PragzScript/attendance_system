#!/usr/bin/env python3
"""
Phase 2: Face Extraction System
Extracts faces from recorded videos for attendance processing
"""

import cv2
import os
import numpy as np
from typing import List, Dict, Tuple
import json
import datetime

class FaceExtractionSystem:
    def __init__(self):
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.video_storage = os.path.join(self.base_dir, "ClassroomVideos")
        self.faces_storage = os.path.join(self.base_dir, "ExtractedFaces")
        
        # Create storage directories
        os.makedirs(self.faces_storage, exist_ok=True)
        
        # Face detection settings
        self.face_cascade = cv2.CascadeClassifier(
            os.path.join(self.base_dir, "haarcascade_frontalface_default.xml")
        )
        
        # Frame sampling settings
        self.sample_rate = 30  # Process every 30th frame (1 frame per second at 30fps)
        self.min_face_size = (30, 30)  # Minimum face size to detect
        
        print(f"🔍 Face Extraction System Initialized")
        print(f"📁 Video storage: {self.video_storage}")
        print(f"📁 Faces storage: {self.faces_storage}")
        print(f"📸 Frame sample rate: Every {self.sample_rate}th frame")
    
    def extract_faces_from_video(self, video_path: str) -> Dict:
        """Extract faces from a video file"""
        print(f"\n🎬 Processing video: {os.path.basename(video_path)}")
        
        if not os.path.exists(video_path):
            print(f"❌ Video file not found: {video_path}")
            return {}
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"❌ Could not open video: {video_path}")
            return {}
        
        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = total_frames / fps
        
        print(f"📊 Video info: {total_frames} frames, {fps:.1f} FPS, {duration:.1f}s duration")
        
        # Extract faces
        extracted_faces = []
        frame_count = 0
        processed_frames = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Sample frames based on sample rate
                if frame_count % self.sample_rate == 0:
                    processed_frames += 1
                    
                    # Detect faces in this frame
                    faces = self.detect_faces_in_frame(frame)
                    
                    if faces:
                        for i, face_info in enumerate(faces):
                            face_data = {
                                'frame_number': frame_count,
                                'timestamp': frame_count / fps,
                                'face_image': face_info['face'],
                                'bbox': face_info['bbox'],
                                'confidence': face_info['confidence']
                            }
                            extracted_faces.append(face_data)
                            
                            # Save individual face image
                            face_filename = f"face_{len(extracted_faces):04d}_frame_{frame_count:06d}.jpg"
                            face_path = os.path.join(self.faces_storage, face_filename)
                            cv2.imwrite(face_path, face_info['face'])
                
                frame_count += 1
                
                # Progress indicator
                if frame_count % 100 == 0:
                    progress = (frame_count / total_frames) * 100
                    print(f"\r⏳ Processing... {progress:.1f}% ({frame_count}/{total_frames})", end="", flush=True)
        
        except Exception as e:
            print(f"\n❌ Error processing video: {e}")
        
        finally:
            cap.release()
        
        print(f"\n✅ Face extraction completed!")
        print(f"📊 Processed {processed_frames} frames")
        print(f"👥 Extracted {len(extracted_faces)} faces")
        
        # Create extraction report
        extraction_report = {
            'video_path': video_path,
            'video_info': {
                'total_frames': total_frames,
                'fps': fps,
                'duration': duration
            },
            'extraction_info': {
                'processed_frames': processed_frames,
                'sample_rate': self.sample_rate,
                'extracted_faces': len(extracted_faces)
            },
            'faces': extracted_faces,
            'extraction_time': datetime.datetime.now().isoformat()
        }
        
        return extraction_report
    
    def detect_faces_in_frame(self, frame: np.ndarray) -> List[Dict]:
        """Detect faces in a single frame"""
        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=self.min_face_size,
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        detected_faces = []
        
        for (x, y, w, h) in faces:
            # Extract face region
            face_img = gray[y:y+h, x:x+w]
            
            # Calculate confidence based on face size and position
            confidence = self.calculate_face_confidence(face_img, (x, y, w, h), frame.shape)
            
            detected_faces.append({
                'face': face_img,
                'bbox': (x, y, w, h),
                'confidence': confidence
            })
        
        return detected_faces
    
    def calculate_face_confidence(self, face_img: np.ndarray, bbox: Tuple, frame_shape: Tuple) -> float:
        """Calculate confidence score for detected face"""
        x, y, w, h = bbox
        frame_h, frame_w = frame_shape[:2]
        
        # Base confidence from face size
        face_area = w * h
        frame_area = frame_w * frame_h
        size_ratio = face_area / frame_area
        
        # Optimal face size is around 10-20% of frame
        if 0.05 <= size_ratio <= 0.25:
            size_score = 1.0
        elif size_ratio < 0.05:
            size_score = size_ratio / 0.05
        else:
            size_score = 0.25 / size_ratio
        
        # Position confidence (center faces are better)
        center_x = x + w/2
        center_y = y + h/2
        
        # Distance from center (0 = center, 1 = edge)
        center_distance = np.sqrt(
            ((center_x - frame_w/2) / (frame_w/2))**2 + 
            ((center_y - frame_h/2) / (frame_h/2))**2
        )
        
        position_score = max(0, 1 - center_distance)
        
        # Combine scores
        confidence = (size_score * 0.6 + position_score * 0.4)
        
        return min(1.0, max(0.0, confidence))
    
    def process_all_videos(self) -> List[Dict]:
        """Process all videos in the video storage folder"""
        print("🔍 Scanning for videos to process...")
        
        if not os.path.exists(self.video_storage):
            print("❌ Video storage folder not found")
            return []
        
        video_files = []
        for filename in os.listdir(self.video_storage):
            if filename.endswith('.mp4'):
                video_files.append(os.path.join(self.video_storage, filename))
        
        if not video_files:
            print("📁 No video files found to process")
            return []
        
        print(f"📁 Found {len(video_files)} videos to process")
        
        # Process each video
        extraction_reports = []
        for video_path in video_files:
            print(f"\n{'='*60}")
            report = self.extract_faces_from_video(video_path)
            if report:
                extraction_reports.append(report)
                
                # Save report
                report_filename = f"extraction_report_{os.path.basename(video_path).replace('.mp4', '')}.json"
                report_path = os.path.join(self.faces_storage, report_filename)
                
                try:
                    with open(report_path, 'w') as f:
                        json.dump(report, f, indent=2, default=str)
                    print(f"📝 Report saved: {report_filename}")
                except Exception as e:
                    print(f"❌ Could not save report: {e}")
        
        # Create summary
        total_faces = sum(report['extraction_info']['extracted_faces'] for report in extraction_reports)
        print(f"\n{'='*60}")
        print(f"🎉 Processing completed!")
        print(f"📊 Total videos processed: {len(extraction_reports)}")
        print(f"👥 Total faces extracted: {total_faces}")
        print(f"📁 Reports saved in: {self.faces_storage}")
        
        return extraction_reports
    
    def get_extraction_summary(self) -> Dict:
        """Get summary of all extractions"""
        summary = {
            'total_videos': 0,
            'total_faces': 0,
            'storage_size': 0,
            'recent_extractions': []
        }
        
        # Count videos
        if os.path.exists(self.video_storage):
            video_files = [f for f in os.listdir(self.video_storage) if f.endswith('.mp4')]
            summary['total_videos'] = len(video_files)
        
        # Count extracted faces
        if os.path.exists(self.faces_storage):
            face_files = [f for f in os.listdir(self.faces_storage) if f.startswith('face_') and f.endswith('.jpg')]
            summary['total_faces'] = len(face_files)
            
            # Calculate storage size
            total_size = 0
            for filename in face_files:
                file_path = os.path.join(self.faces_storage, filename)
                if os.path.exists(file_path):
                    total_size += os.path.getsize(file_path)
            summary['storage_size'] = total_size
        
        return summary

def demo_face_extraction():
    """Demonstrate the face extraction system"""
    print("🔍 Face Extraction System Demo")
    print("=" * 50)
    
    system = FaceExtractionSystem()
    
    # Check if we have videos to process
    if not os.path.exists(system.video_storage):
        print("❌ No video storage folder found")
        print("💡 Please run the video capture system first")
        return
    
    video_files = [f for f in os.listdir(system.video_storage) if f.endswith('.mp4')]
    
    if not video_files:
        print("❌ No video files found")
        print("💡 Please record some videos first")
        return
    
    print(f"📁 Found {len(video_files)} videos to process")
    
    # Process all videos
    reports = system.process_all_videos()
    
    if reports:
        # Show summary
        summary = system.get_extraction_summary()
        print(f"\n📊 Extraction Summary:")
        print(f"   Videos: {summary['total_videos']}")
        print(f"   Faces: {summary['total_faces']}")
        print(f"   Storage: {summary['storage_size'] / (1024*1024):.1f} MB")
        
        print(f"\n🎯 Phase 2 (Face Extraction) completed!")
        print(f"🎯 Ready for Phase 3 (Face Recognition & Attendance)")

def main():
    """Main function"""
    try:
        demo_face_extraction()
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")

if __name__ == "__main__":
    main()
