# 🏷️ Complete Labeling Guide for Certificate Images

## 🎯 **Overview**
This guide will teach you how to label certificate images using LabelImg to create YOLO format labels for training your certificate detection model.

## 🚀 **Step 1: Launch LabelImg**

### **Method A: Command Line**
```bash
# Navigate to your project directory
cd C:\Users\Cedars\Desktop\certificate_detection_system

# Launch LabelImg
labelimg
```

### **Method B: Python Script**
```python
import labelimg
labelimg.main()
```

## ⚙️ **Step 2: Configure LabelImg**

1. **Open LabelImg** - A GUI window will appear
2. **Set Format to YOLO**:
   - Go to `View` → `Auto Save Mode` (check this)
   - Go to `PascalVOC` → `YOLO` (this changes the format)

3. **Load Classes**:
   - Go to `View` → `Auto Save Mode` (check this)
   - Go to `File` → `Open Dir` → Select `data/train/images`
   - Go to `File` → `Change Save Dir` → Select `data/train/labels`
   - Go to `File` → `Open Classes` → Select `data/classes.txt`

## 🖼️ **Step 3: Label Your First Image**

### **3.1 Load Image**
- Click `Open Dir` and select `data/train/images`
- Your first image will appear in the main window

### **3.2 Create Bounding Boxes**
For each certificate element:

1. **Press `W`** or click the `Create RectBox` button
2. **Click and drag** to create a rectangle around the element
3. **Select the class** from the popup menu
4. **Press `Ctrl+S`** to save the label

### **3.3 Navigation Shortcuts**
- **`W`** - Create bounding box
- **`D`** - Next image
- **`A`** - Previous image
- **`Ctrl+S`** - Save
- **`Del`** - Delete selected box
- **`Ctrl+D`** - Duplicate selected box

## 🎯 **Step 4: Labeling Guidelines**

### **4.1 Bounding Box Best Practices**
- **Tight Fit**: Make boxes as tight as possible around elements
- **Complete Coverage**: Ensure the entire element is within the box
- **Consistent Size**: Similar elements should have similar box sizes
- **No Overlap**: Avoid overlapping boxes when possible

### **4.2 Certificate Element Examples**

#### **University Logo**
- **Box**: Around the entire logo (including any text)
- **Class**: `university_logo`
- **Size**: Usually medium (0.1-0.3 of image)

#### **Registrar Signature**
- **Box**: Around the signature and title
- **Class**: `registrar_signature`
- **Size**: Usually small (0.05-0.15 of image)

#### **Official Stamp**
- **Box**: Around the entire stamp impression
- **Class**: `official_stamp`
- **Size**: Usually small (0.05-0.2 of image)

#### **QR Code**
- **Box**: Around the entire QR code
- **Class**: `qr_code`
- **Size**: Usually small (0.05-0.1 of image)

#### **Student Name**
- **Box**: Around the name text
- **Class**: `student_name`
- **Size**: Usually small (0.05-0.15 of image)

## 📁 **Step 5: Organize Your Workflow**

### **5.1 Directory Structure**
```
data/
├── train/
│   ├── images/          # Your certificate images
│   └── labels/          # YOLO format labels (.txt files)
├── validation/
│   ├── images/          # Validation images
│   └── labels/          # Validation labels
└── test/
    ├── images/          # Test images
    └── labels/          # Test labels
```

### **5.2 File Naming Convention**
- **Images**: `certificate_001.jpg`, `certificate_002.png`
- **Labels**: `certificate_001.txt`, `certificate_002.txt`
- **Keep names identical** (only extension differs)

## 🔍 **Step 6: Quality Control**

### **6.1 Check Each Label**
- Verify all elements are labeled
- Ensure correct class assignments
- Check box tightness and accuracy

### **6.2 Common Mistakes to Avoid**
- ❌ **Too large boxes** (including background)
- ❌ **Missing elements** (forgetting to label important parts)
- ❌ **Wrong class assignments** (mixing up similar elements)
- ❌ **Inconsistent labeling** (different approaches for same elements)

## 📊 **Step 7: Validation**

### **7.1 Sample Check**
After labeling 10-20 images:
1. **Review labels** in a text editor
2. **Verify format** is correct YOLO
3. **Check class distribution** (ensure all classes have examples)

### **7.2 YOLO Format Verification**
Each `.txt` file should contain:
```
class_id center_x center_y width height
```

Example:
```
0 0.5 0.3 0.2 0.15    # university_logo
1 0.8 0.9 0.15 0.1    # registrar_signature
2 0.2 0.7 0.1 0.1     # official_stamp
```

## ⚡ **Step 8: Speed Tips**

### **8.1 Keyboard Shortcuts**
- **`W`** → Create box (faster than clicking)
- **`D`** → Next image
- **`Ctrl+S`** → Save (do this frequently)

### **8.2 Batch Processing**
1. **Label similar elements first** (all logos, then all signatures)
2. **Use consistent box sizes** for similar elements
3. **Copy and adjust** boxes for similar elements

## 🎯 **Step 9: Testing Your Labels**

### **9.1 Quick Test**
```bash
# Check if your labels are valid
python -c "
import os
import glob

# Check a few label files
label_files = glob.glob('data/train/labels/*.txt')
for label_file in label_files[:3]:
    print(f'Checking {label_file}:')
    with open(label_file, 'r') as f:
        content = f.read()
        print(content)
    print('---')
"
```

### **9.2 Visual Verification**
- Open a few labeled images in an image viewer
- Check if bounding boxes make sense
- Verify class assignments are correct

## 🚨 **Troubleshooting**

### **Common Issues**

#### **LabelImg Won't Start**
```bash
# Try alternative installation
pip uninstall labelimg
pip install labelimg --force-reinstall
```

#### **Can't Save Labels**
- Check if save directory exists
- Ensure write permissions
- Verify YOLO format is selected

#### **Wrong Class Names**
- Check `data/classes.txt` file
- Ensure proper line endings
- Verify no extra spaces

## 📈 **Expected Timeline**

| Task | Time Estimate | Notes |
|------|---------------|-------|
| **Setup** | 30 minutes | Install and configure |
| **First 10 images** | 2-3 hours | Learning curve |
| **Next 40 images** | 4-6 hours | Getting faster |
| **Quality check** | 1 hour | Review and fix |
| **Total** | 8-10 hours | For 50 images |

## 🎉 **Next Steps**

After completing labeling:
1. **Verify all labels** are correct
2. **Check data.yaml** configuration
3. **Start training** with `python train_model.py --data data --epochs 100`
4. **Monitor progress** and results

## 📚 **Additional Resources**

- **LabelImg GitHub**: https://github.com/tzutalin/labelImg
- **YOLO Documentation**: https://docs.ultralytics.com/
- **Certificate Detection Examples**: Check your project's test files

---

**Remember**: Quality labeling is crucial for good model performance. Take your time and be consistent!


