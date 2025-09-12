# How to Bring Roboflow Dataset to Your Project

## Quick Steps

### 1. Download from Roboflow
- Go to your Roboflow project
- Click "Export" on your dataset version
- Choose "YOLOv8" format
- Download the ZIP file (e.g., `certificate-features-1.zip`)

### 2. Extract and Organize (Two Options)

#### Option A: Use the Automated Script
```bash
python organize_roboflow_data.py
```
Follow the prompts to specify your ZIP file path.

#### Option B: Manual Organization
1. **Extract the ZIP file** to a temporary folder
2. **Find the dataset folder** (usually named after your project)
3. **Copy files** to your project structure:

```
From Roboflow ZIP:
dataset-folder/
├── train/
│   ├── images/     → Copy to data/train/images/
│   └── labels/     → Copy to data/train/labels/
├── valid/ (or val/)
│   ├── images/     → Copy to data/val/images/
│   └── labels/     → Copy to data/val/labels/
├── test/
│   ├── images/     → Copy to data/test/images/
│   └── labels/     → Copy to data/test/labels/
└── data.yaml       → Copy to data/data.yaml
```

### 3. Verify Your Classes Match
Your `data/classes.txt` should match the classes in Roboflow:
```
university_logo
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
seal_impression
```

### 4. Update data.yaml (if needed)
Check if `data/data.yaml` has the correct paths:
```yaml
path: ./data
train: train/images
val: val/images
test: test/images

nc: 13  # number of classes
names: ['university_logo', 'registrar_signature', 'official_stamp', 'qr_code', 'barcode', 'watermark', 'hologram', 'serial_number', 'institution_name', 'student_name', 'graduation_date', 'degree_title', 'seal_impression']
```

### 5. Test Your Setup
```bash
# Verify the data structure
python -c "
import os
for split in ['train', 'val', 'test']:
    images = len([f for f in os.listdir(f'data/{split}/images') if f.endswith(('.jpg', '.png'))])
    labels = len([f for f in os.listdir(f'data/{split}/labels') if f.endswith('.txt')])
    print(f'{split}: {images} images, {labels} labels')
"

# Start training
python train_model.py --data ./data --epochs 50
```

## Troubleshooting

### Common Issues:
1. **Missing images/labels**: Ensure you copied both images and labels for each split
2. **Class mismatch**: Verify your classes.txt matches Roboflow classes exactly
3. **Path issues**: Make sure data.yaml points to correct relative paths
4. **File formats**: Ensure images are .jpg/.png and labels are .txt

### File Structure Check:
```
data/
├── classes.txt          # Your class definitions
├── data.yaml           # Dataset configuration
├── train/
│   ├── images/         # Training images
│   └── labels/         # Training labels (.txt)
├── val/
│   ├── images/         # Validation images
│   └── labels/         # Validation labels (.txt)
└── test/
    ├── images/         # Test images
    └── labels/         # Test labels (.txt)
```

## Next Steps
After organizing your data:
1. Run training: `python train_model.py --data ./data`
2. Test detection: `python app.py` then use the API
3. Monitor training progress in the logs

Your project is now ready to use the Roboflow dataset!
