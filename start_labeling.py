#!/usr/bin/env python3
"""
Quick Start Script for Certificate Labeling
This script helps you start LabelImg with the correct configuration.
"""

import os
import subprocess
import sys
from pathlib import Path

def check_directories():
    """Check and create necessary directories"""
    directories = [
        "data/train/images",
        "data/train/labels", 
        "data/validation/images",
        "data/validation/labels",
        "data/test/images",
        "data/test/labels"
    ]
    
    print("📁 Setting up directory structure...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ {directory}")
    
    print("\n📋 Creating sample classes file...")
    classes_content = """university_logo
registrar_signature
official_stamp
qr_code
barcode
watermark
hologram
serial_number
institution_name
student_name
graduation_date
degree_title
seal_impression"""
    
    with open("data/classes.txt", "w") as f:
        f.write(classes_content)
    print("✅ data/classes.txt created")

def launch_labelimg():
    """Launch LabelImg with instructions"""
    print("\n🚀 Launching LabelImg...")
    print("\n📋 IMPORTANT: Follow these steps when LabelImg opens:")
    print("1. Go to 'View' → 'Auto Save Mode' (check this)")
    print("2. Go to 'PascalVOC' → 'YOLO' (this changes format)")
    print("3. Go to 'File' → 'Open Dir' → Select 'data/train/images'")
    print("4. Go to 'File' → 'Change Save Dir' → Select 'data/train/labels'")
    print("5. Go to 'File' → 'Open Classes' → Select 'data/classes.txt'")
    print("\n⌨️  Keyboard shortcuts:")
    print("   W - Create bounding box")
    print("   D - Next image")
    print("   A - Previous image")
    print("   Ctrl+S - Save")
    
    try:
        # Try to launch LabelImg
        subprocess.run(["labelimg"], check=True)
    except subprocess.CalledProcessError:
        print("\n❌ Failed to launch LabelImg automatically.")
        print("Please run manually:")
        print("   labelimg")
    except FileNotFoundError:
        print("\n❌ LabelImg not found. Please install it first:")
        print("   pip install labelimg")

def show_next_steps():
    """Show what to do after labeling"""
    print("\n" + "="*60)
    print("🎯 NEXT STEPS AFTER LABELING:")
    print("="*60)
    print("1. 📁 Add your certificate images to 'data/train/images/'")
    print("2. 🏷️  Label each image using LabelImg")
    print("3. ✅ Verify labels with: python verify_labels.py")
    print("4. 🚀 Start training with: python train_model.py --data data --epochs 100")
    print("5. 📊 Monitor training progress")
    print("\n📚 For detailed instructions, see: LABELING_GUIDE.md")

def main():
    """Main function"""
    print("🎓 Certificate Detection Labeling Setup")
    print("=" * 50)
    
    # Check if LabelImg is installed
    try:
        result = subprocess.run(["labelimg", "--help"], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ LabelImg is installed and working")
        else:
            print("❌ LabelImg found but not working properly")
            return
    except FileNotFoundError:
        print("❌ LabelImg not found. Please install it manually:")
        print("   pip install labelimg")
        return
    
    # Setup directories
    check_directories()
    
    # Show instructions
    print("\n📖 LABELING INSTRUCTIONS:")
    print("1. Add your certificate images to 'data/train/images/'")
    print("2. Launch LabelImg and configure it")
    print("3. Label each certificate element with bounding boxes")
    print("4. Save labels in YOLO format")
    
    # Ask user if they want to launch LabelImg now
    response = input("\n🚀 Launch LabelImg now? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        launch_labelimg()
    else:
        print("\n📋 To launch LabelImg later, run:")
        print("   labelimg")
    
    # Show next steps
    show_next_steps()

if __name__ == "__main__":
    main()
