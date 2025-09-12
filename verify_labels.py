#!/usr/bin/env python3
"""
Label Verification Script for Certificate Detection System
This script helps verify that your YOLO labels are correctly formatted.
"""

import os
import glob
import cv2
import numpy as np
from pathlib import Path

def verify_label_format(label_file):
    """Verify that a label file has correct YOLO format"""
    try:
        with open(label_file, 'r') as f:
            lines = f.readlines()
        
        errors = []
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            parts = line.split()
            if len(parts) != 5:
                errors.append(f"Line {i+1}: Expected 5 values, got {len(parts)}")
                continue
                
            try:
                class_id = int(parts[0])
                center_x = float(parts[1])
                center_y = float(parts[2])
                width = float(parts[3])
                height = float(parts[4])
                
                # Check if values are in valid range (0-1 for YOLO)
                if not (0 <= center_x <= 1 and 0 <= center_y <= 1 and 
                       0 <= width <= 1 and 0 <= height <= 1):
                    errors.append(f"Line {i+1}: Values must be between 0 and 1")
                    
                # Check if class_id is valid (0-12 for our 13 classes)
                if not (0 <= class_id <= 12):
                    errors.append(f"Line {i+1}: Class ID {class_id} is out of range (0-12)")
                    
            except ValueError:
                errors.append(f"Line {i+1}: Non-numeric values found")
                
        return errors
        
    except Exception as e:
        return [f"Error reading file: {str(e)}"]

def check_class_distribution(labels_dir):
    """Check the distribution of classes in labels"""
    class_counts = {}
    total_labels = 0
    
    for label_file in glob.glob(os.path.join(labels_dir, "*.txt")):
        try:
            with open(label_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        class_id = int(line.split()[0])
                        class_counts[class_id] = class_counts.get(class_id, 0) + 1
                        total_labels += 1
        except Exception as e:
            print(f"Error reading {label_file}: {e}")
    
    return class_counts, total_labels

def verify_image_label_pairs(images_dir, labels_dir):
    """Verify that each image has a corresponding label file"""
    image_files = set()
    label_files = set()
    
    # Get image files
    for ext in ['*.jpg', '*.jpeg', '*.png', '*.bmp']:
        for img_file in glob.glob(os.path.join(images_dir, ext)):
            base_name = os.path.splitext(os.path.basename(img_file))[0]
            image_files.add(base_name)
    
    # Get label files
    for label_file in glob.glob(os.path.join(labels_dir, "*.txt")):
        base_name = os.path.splitext(os.path.basename(label_file))[0]
        label_files.add(base_name)
    
    # Find mismatches
    images_without_labels = image_files - label_files
    labels_without_images = label_files - image_files
    
    return images_without_labels, labels_without_images

def main():
    """Main verification function"""
    print("🔍 Certificate Detection Label Verification")
    print("=" * 50)
    
    # Check if directories exist
    train_images = "data/train/images"
    train_labels = "data/train/labels"
    validation_images = "data/validation/images"
    validation_labels = "data/validation/labels"
    
    print("\n📁 Checking directory structure...")
    for dir_path in [train_images, train_labels, validation_images, validation_labels]:
        if os.path.exists(dir_path):
            file_count = len(glob.glob(os.path.join(dir_path, "*")))
            print(f"✅ {dir_path}: {file_count} files")
        else:
            print(f"❌ {dir_path}: Directory not found")
    
    # Verify training labels
    if os.path.exists(train_labels):
        print(f"\n🏷️ Verifying training labels in {train_labels}...")
        label_files = glob.glob(os.path.join(train_labels, "*.txt"))
        
        if not label_files:
            print("⚠️  No label files found in training directory")
        else:
            print(f"Found {len(label_files)} label files")
            
            # Check first few labels
            for i, label_file in enumerate(label_files[:5]):
                print(f"\n📄 Checking {os.path.basename(label_file)}:")
                errors = verify_label_format(label_file)
                if errors:
                    for error in errors:
                        print(f"  ❌ {error}")
                else:
                    print(f"  ✅ Format is correct")
            
            # Check class distribution
            class_counts, total_labels = check_class_distribution(train_labels)
            print(f"\n📊 Class distribution:")
            class_names = [
                'university_logo', 'registrar_signature', 'official_stamp',
                'qr_code', 'barcode', 'watermark', 'hologram', 'serial_number',
                'institution_name', 'student_name', 'graduation_date',
                'degree_title', 'seal_impression'
            ]
            
            for class_id in range(13):
                count = class_counts.get(class_id, 0)
                percentage = (count / total_labels * 100) if total_labels > 0 else 0
                print(f"  {class_id:2d}: {class_names[class_id]:<20} {count:3d} ({percentage:5.1f}%)")
            
            print(f"\nTotal labels: {total_labels}")
    
    # Check image-label pairs
    if os.path.exists(train_images) and os.path.exists(train_labels):
        print(f"\n🖼️  Checking image-label pairs...")
        images_without_labels, labels_without_images = verify_image_label_pairs(train_images, train_labels)
        
        if images_without_labels:
            print(f"⚠️  Images without labels: {len(images_without_labels)}")
            for img in list(images_without_labels)[:5]:
                print(f"  - {img}")
        
        if labels_without_images:
            print(f"⚠️  Labels without images: {len(labels_without_images)}")
            for label in list(labels_without_images)[:5]:
                print(f"  - {label}")
        
        if not images_without_labels and not labels_without_images:
            print("✅ All images have corresponding labels")
    
    print("\n" + "=" * 50)
    print("🎯 Verification complete!")
    print("\nNext steps:")
    print("1. Fix any errors found above")
    print("2. Ensure all classes have sufficient examples")
    print("3. Start training with: python train_model.py --data data --epochs 100")

if __name__ == "__main__":
    main()


