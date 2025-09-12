#!/usr/bin/env python3
"""
Script to organize Roboflow dataset into your project structure.
Run this after extracting your Roboflow ZIP file.
"""

import os
import sys
import shutil
import zipfile
import argparse
from pathlib import Path

def organize_roboflow_dataset(roboflow_zip_path, target_dir="data"):
    """
    Organize Roboflow dataset into the project structure.
    
    Args:
        roboflow_zip_path (str): Path to the downloaded Roboflow ZIP file
        target_dir (str): Target directory (default: "data")
    """
    
    # Create target directory structure
    splits = ['train', 'val', 'test']
    for split in splits:
        os.makedirs(f"{target_dir}/{split}/images", exist_ok=True)
        os.makedirs(f"{target_dir}/{split}/labels", exist_ok=True)
    
    # Extract ZIP file
    extract_dir = "temp_roboflow_extract"
    with zipfile.ZipFile(roboflow_zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)
    
    print(f"Extracted Roboflow dataset to {extract_dir}")
    
    # Find the dataset folder (usually named after the project)
    dataset_folders = [f for f in os.listdir(extract_dir) if os.path.isdir(os.path.join(extract_dir, f))]
    if not dataset_folders:
        print("Error: No dataset folder found in extracted ZIP")
        return
    
    dataset_folder = os.path.join(extract_dir, dataset_folders[0])
    print(f"Found dataset folder: {dataset_folder}")
    
    # Copy files to appropriate splits
    for split in splits:
        split_dir = os.path.join(dataset_folder, split)
        if os.path.exists(split_dir):
            # Copy images
            images_src = os.path.join(split_dir, "images")
            images_dst = f"{target_dir}/{split}/images"
            if os.path.exists(images_src):
                for img_file in os.listdir(images_src):
                    if img_file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        shutil.copy2(os.path.join(images_src, img_file), images_dst)
                        print(f"Copied {img_file} to {images_dst}")
            
            # Copy labels
            labels_src = os.path.join(split_dir, "labels")
            labels_dst = f"{target_dir}/{split}/labels"
            if os.path.exists(labels_src):
                for label_file in os.listdir(labels_src):
                    if label_file.endswith('.txt'):
                        shutil.copy2(os.path.join(labels_src, label_file), labels_dst)
                        print(f"Copied {label_file} to {labels_dst}")
    
    # Copy data.yaml if it exists
    data_yaml_src = os.path.join(dataset_folder, "data.yaml")
    if os.path.exists(data_yaml_src):
        shutil.copy2(data_yaml_src, f"{target_dir}/data.yaml")
        print(f"Copied data.yaml to {target_dir}/data.yaml")
    
    # Clean up
    shutil.rmtree(extract_dir)
    print("Cleaned up temporary files")
    
    # Verify the organization
    print("\n=== Dataset Organization Summary ===")
    for split in splits:
        images_count = len([f for f in os.listdir(f"{target_dir}/{split}/images") 
                           if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
        labels_count = len([f for f in os.listdir(f"{target_dir}/{split}/labels") 
                           if f.endswith('.txt')])
        print(f"{split.capitalize()}: {images_count} images, {labels_count} labels")
    
    print(f"\nDataset successfully organized in '{target_dir}' directory!")
    print("You can now run training with: python train_model.py --data ./data")

def main():
    """Main function to run the organization script."""
    print("=== Roboflow Dataset Organizer ===")
    print("This script will organize your Roboflow dataset into the project structure.")

    parser = argparse.ArgumentParser(description="Organize a Roboflow YOLO dataset ZIP into ./data splits")
    parser.add_argument("zip", nargs="?", help="Path to Roboflow ZIP file (drag-and-drop works in many terminals)")
    parser.add_argument("--out", dest="out", default="data", help="Target dataset root directory (default: data)")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip confirmation prompts")
    args = parser.parse_args()

    zip_path = args.zip

    # Interactive fallback if no positional provided
    if not zip_path:
        zip_path = input("Enter the path to your Roboflow ZIP file: ").strip().strip('"')

    # Normalize and validate
    zip_path = os.path.expanduser(zip_path)
    zip_path = os.path.abspath(zip_path)

    if not os.path.exists(zip_path):
        print(f"Error: File '{zip_path}' not found!")
        sys.exit(1)

    if not zip_path.lower().endswith('.zip'):
        print("Error: Please provide a ZIP file!")
        sys.exit(1)

    # Confirm before proceeding
    print(f"\nThis will organize the dataset from: {zip_path}")
    print(f"Target directory: {args.out}/")
    if not args.yes:
        confirm = input("Proceed? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Operation cancelled.")
            sys.exit(0)

    organize_roboflow_dataset(zip_path, target_dir=args.out)

if __name__ == "__main__":
    main()
