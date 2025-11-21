#!/usr/bin/env python3
"""
Test script for face duplicate checking functionality
This script demonstrates how the system prevents duplicate face registrations
"""

import os
import cv2
import numpy as np
from takeImage import calculate_face_similarity, check_face_duplicate

def test_face_similarity():
    """Test the face similarity calculation function"""
    print("Testing face similarity calculation...")
    
    # Create two identical test images (should have high similarity)
    test_face1 = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    test_face2 = test_face1.copy()  # Exact copy
    
    similarity = calculate_face_similarity(test_face1, test_face2)
    print(f"Identical faces similarity: {similarity:.3f} (should be close to 1.0)")
    
    # Create two very different test images (should have low similarity)
    test_face3 = np.zeros((100, 100), dtype=np.uint8)  # Black image
    test_face4 = np.full((100, 100), 255, dtype=np.uint8)  # White image
    similarity = calculate_face_similarity(test_face3, test_face4)
    print(f"Very different faces similarity: {similarity:.3f} (should be very low)")
    
    # Test passes if identical faces have high similarity and different faces have low similarity
    identical_similarity = calculate_face_similarity(test_face1, test_face2)
    different_similarity = calculate_face_similarity(test_face3, test_face4)
    
    return identical_similarity > 0.9 and different_similarity < 0.5

def test_face_duplicate_check():
    """Test the face duplicate checking function"""
    print("\nTesting face duplicate checking...")
    
    # Create a test face
    test_face = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
    
    # Test with non-existent training path (should return False)
    is_duplicate, similarity = check_face_duplicate(test_face, "non_existent_path")
    print(f"Non-existent path check: {is_duplicate} (should be False)")
    
    return not is_duplicate  # Test passes if no false positives

def main():
    """Main test function"""
    print("=== Face Duplicate Check Test Suite ===\n")
    
    # Run tests
    test1_passed = test_face_similarity()
    test2_passed = test_face_duplicate_check()
    
    print(f"\n=== Test Results ===")
    print(f"Face similarity test: {'PASSED' if test1_passed else 'FAILED'}")
    print(f"Duplicate check test: {'PASSED' if test2_passed else 'FAILED'}")
    
    if test1_passed and test2_passed:
        print("\n✅ All tests passed! Face duplicate checking is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the implementation.")
    
    print("\n=== How it works ===")
    print("1. When registering a new student, the system captures their face")
    print("2. Before saving, it compares the face with all existing faces in the database")
    print("3. If similarity > 85%, registration is blocked with message:")
    print("   'This face is already registered. Similarity: X.XX. Registration blocked.'")
    print("4. This prevents duplicate registrations even with different enrollment numbers")

if __name__ == "__main__":
    main() 