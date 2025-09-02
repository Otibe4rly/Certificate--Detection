# Certificate Detection System

A customized YOLO-based system for detecting fake certificates in Nigerian universities. This system uses deep learning to identify and verify certificate features such as university logos, signatures, stamps, QR codes, and other security elements.

## Features

- **Customized YOLO Model**: Trained specifically for certificate feature detection
- **Multiple Feature Detection**: Detects 13 different certificate features
- **RESTful API**: Easy integration with existing systems
- **Batch Processing**: Handle multiple certificates simultaneously
- **Real-time Analysis**: Fast detection and analysis
- **Database Storage**: Persistent storage of detection results
- **Statistics Dashboard**: Track detection performance and trends
- **Model Retraining**: Continuous improvement capabilities

## Certificate Features Detected

1. University Logo
2. Registrar Signature
3. Official Stamp
4. QR Code
5. Barcode
6. Watermark
7. Hologram
8. Serial Number
9. Institution Name
10. Student Name
11. Graduation Date
12. Degree Title
13. Seal Impression

## System Requirements

### Hardware Requirements
- **CPU**: Intel Core i3 or equivalent (3.2 GHz recommended)
- **RAM**: Minimum 4GB, 8GB recommended
- **Storage**: 2GB free space
- **GPU**: Optional but recommended for faster training

### Software Requirements
- Python 3.8 or higher
- Windows 10/11, Linux, or macOS
- Git (for cloning the repository)

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd certificate_detection_system
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create Required Directories
```bash
mkdir -p models/weights
mkdir -p data/training/images data/training/labels
mkdir -p data/validation/images data/validation/labels
mkdir -p data/test/images data/test/labels
mkdir -p uploads
mkdir -p results
mkdir -p logs
```

## Dataset Preparation

### 1. Collect Certificate Images
Gather authentic and fake certificate images from Nigerian universities:
- University of Uyo
- Federal University, Otuoke
- University of Calabar
- Federal University of Petroleum Resources
- University of Benin
- University of Port Harcourt

### 2. Organize Dataset Structure
```
data/
├── training/
│   ├── images/
│   └── labels/
├── validation/
│   ├── images/
│   └── labels/
└── test/
    ├── images/
    └── labels/
```

### 3. Annotate Images
Use annotation tools like LabelImg or Roboflow to label certificate features:

```bash
# Install LabelImg
pip install labelImg

# Launch annotation tool
labelImg
```

Annotation format (YOLO):
```
<class_id> <x_center> <y_center> <width> <height>
```

Class IDs:
- 0: university_logo
- 1: registrar_signature
- 2: official_stamp
- 3: qr_code
- 4: barcode
- 5: watermark
- 6: hologram
- 7: serial_number
- 8: institution_name
- 9: student_name
- 10: graduation_date
- 11: degree_title
- 12: seal_impression

## Model Training (Simplified)

1) Prepare data folders and labels in YOLO format:
```
data/
├── training/{images,labels}
├── validation/{images,labels}
└── test/{images,labels}
```
`app.py` will auto-create `data/data.yaml` if missing.

2) Start a basic training run:
```bash
python train_model.py --data ./data --epochs 100 --batch-size 16
```

3) Validate an existing model:
```bash
python train_model.py --data ./data --validate-only
```

Tips:
- For faster runs, reduce `--epochs` or use a smaller model size.
- For GPU, install CUDA-enabled PyTorch (see Performance section).

## Running the Application

### 1. Start the API Server
```bash
python app.py
```

The server will start on `http://localhost:5000`

### 2. Health Check
```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T12:00:00",
    "model_loaded": true
}
```

## API Endpoints

### 1. Single Certificate Detection
**POST** `/api/detect`

Upload a single certificate image for detection.

```bash
curl -X POST -F "image=@certificate.jpg" http://localhost:5000/api/detect
```

Response:
```json
{
    "result_id": "uuid-string",
    "filename": "certificate.jpg",
    "timestamp": "2024-01-01T12:00:00",
    "detection_results": {
        "detections": [
            {
                "bbox": [100, 200, 300, 400],
                "confidence": 0.95,
                "class_name": "university_logo",
                "class_id": 0
            }
        ],
        "total_detections": 5
    },
    "analysis": {
        "verdict": "authentic",
        "confidence_score": 0.85,
        "risk_level": "low",
        "reason": "Certificate appears authentic based on detected features"
    }
}
```

### 2. Batch Detection
**POST** `/api/batch-detect`

Upload multiple certificate images for batch processing.

```bash
curl -X POST -F "images=@cert1.jpg" -F "images=@cert2.jpg" http://localhost:5000/api/batch-detect
```

### 3. Get Detection Results
**GET** `/api/results/<result_id>`

Retrieve specific detection result.

```bash
curl http://localhost:5000/api/results/uuid-string
```

### 4. Get All Results
**GET** `/api/results?page=1&per_page=10`

Retrieve paginated detection results.

```bash
curl "http://localhost:5000/api/results?page=1&per_page=10"
```

### 5. Get Statistics
**GET** `/api/statistics`

Get detection statistics.

```bash
curl http://localhost:5000/api/statistics
```

Response:
```json
{
    "total_detections": 150,
    "authentic_count": 120,
    "fake_count": 15,
    "suspicious_count": 15,
    "average_confidence": 0.82,
    "authentic_percentage": 80.0,
    "fake_percentage": 10.0,
    "suspicious_percentage": 10.0
}
```

### 6. Retrain Model
**POST** `/api/retrain`

Retrain the model with new data.

```bash
curl -X POST -H "Content-Type: application/json" \
     -d '{"epochs": 100, "batch_size": 16, "learning_rate": 0.01}' \
     http://localhost:5000/api/retrain
```

### 7. Training Status
**GET** `/api/training-status/<training_id>`

Check training progress.

```bash
curl http://localhost:5000/api/training-status/uuid-string
```

## Python Client Example

```python
import requests

# Single detection
def detect_certificate(image_path):
    url = "http://localhost:5000/api/detect"
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        response = requests.post(url, files=files)
    
    return response.json()

# Batch detection
def batch_detect_certificates(image_paths):
    url = "http://localhost:5000/api/batch-detect"
    
    files = []
    for path in image_paths:
        files.append(('images', open(path, 'rb')))
    
    response = requests.post(url, files=files)
    
    # Close files
    for _, f in files:
        f.close()
    
    return response.json()

# Usage
result = detect_certificate("certificate.jpg")
print(f"Verdict: {result['analysis']['verdict']}")
print(f"Confidence: {result['analysis']['confidence_score']}")
```

## Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
# Flask settings
SECRET_KEY=your-secret-key-here
DEBUG=True
HOST=0.0.0.0
PORT=5000

# Model settings
MODEL_PATH=models/weights/best.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4

# Database settings
DATABASE_URL=sqlite:///certificate_detection.db

# Training settings
TRAINING_DATA_PATH=data/training
VALIDATION_DATA_PATH=data/validation
TEST_DATA_PATH=data/test
```

### Endpoints Quick Reference

- `GET /health`: service status
- `POST /api/detect`: form-data `image=@file.jpg|.png|.pdf`
- `POST /api/batch-detect`: multiple `images=@file` parts
- `GET /api/results/<result_id>`: fetch a stored result
- `GET /api/results?page=1&per_page=10`: paginated list
- `GET /api/statistics`: aggregated stats
- `POST /api/retrain`: json body `{ "epochs": 100, "batch_size": 16, "learning_rate": 0.01 }`

### Model Configuration
Edit `config/settings.py` to customize:
- Detection thresholds
- Certificate classes
- Nigerian universities list
- Verification features

## Performance Optimization

### 1. GPU Acceleration
Install CUDA-enabled PyTorch for GPU acceleration:

```bash
# CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 2. Model Optimization
- Use smaller model size (n, s) for faster inference
- Reduce image size for faster processing
- Adjust confidence thresholds based on requirements

### 3. Database Optimization
- Regular cleanup of old results
- Index optimization for large datasets
- Connection pooling for high traffic

## Troubleshooting

### Common Issues

1. **Model not loading**
   - Check if model file exists at `models/weights/best.pt`
   - Verify model file integrity
   - Check CUDA compatibility

2. **Low detection accuracy**
   - Increase training epochs
   - Add more diverse training data
   - Adjust confidence thresholds
   - Check annotation quality

3. **Memory issues**
   - Reduce batch size
   - Use smaller model size
   - Reduce image resolution
   - Close unnecessary applications

4. **API errors**
   - Check server logs
   - Verify file upload format
   - Check database connectivity
   - Validate request parameters

### Logs
Check logs in the `logs/` directory for detailed error information.

## Development

### Project Structure
```
certificate_detection_system/
├── app.py                 # Main Flask application
├── train_model.py         # Training script
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── config/
│   └── settings.py       # Configuration settings
├── models/
│   ├── yolo_detector.py  # YOLO detector class
│   └── weights/          # Trained model weights
├── utils/
│   ├── image_processor.py # Image processing utilities
│   └── database.py       # Database operations
├── data/                 # Dataset directory
├── uploads/              # Uploaded files
├── results/              # Detection results
└── logs/                 # Application logs
```

### Adding New Features
1. Extend the YOLO detector class
2. Update configuration settings
3. Add new API endpoints
4. Update database schema
5. Test thoroughly

### Testing
```bash
# Run tests
python -m pytest tests/

# Test specific component
python -m pytest tests/test_detector.py
```

## Deployment

### Production Deployment
1. Set `DEBUG=False` in environment
2. Use production WSGI server (Gunicorn)
3. Configure reverse proxy (Nginx)
4. Set up SSL certificates
5. Configure monitoring and logging

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## Acknowledgments

- Ultralytics for YOLO implementation
- Nigerian universities for dataset contribution
- Research community for theoretical foundations
# Certificate--Detection
