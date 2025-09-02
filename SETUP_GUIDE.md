# Certificate Detection System - Setup Guide

This guide provides step-by-step instructions for setting up and running the Certificate Detection System for Nigerian universities.

## Quick Start

### Option 1: Automated Setup (Recommended)
```bash
# Run the quick start script
python quick_start.py
```

### Option 2: Manual Setup
Follow the detailed steps below.

## Prerequisites

### System Requirements
- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB, 8GB recommended
- **Storage**: 2GB free space
- **GPU**: Optional but recommended for faster training

### Software Requirements
- Python 3.8+
- Git (for cloning)
- pip (Python package manager)

## Installation Steps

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

### 4. Create Directory Structure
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

### 2. Organize Your Dataset
```
data/
├── training/
│   ├── images/          # 70% of your images
│   └── labels/          # Corresponding YOLO annotations
├── validation/
│   ├── images/          # 15% of your images
│   └── labels/          # Corresponding YOLO annotations
└── test/
    ├── images/          # 15% of your images
    └── labels/          # Corresponding YOLO annotations
```

### 3. Annotate Images
Use LabelImg or Roboflow to annotate certificate features:

```bash
# Install LabelImg
pip install labelImg

# Launch annotation tool
labelImg
```

**Annotation Guidelines:**
- Use YOLO format
- Label all visible certificate features
- Be consistent with bounding boxes
- Include both authentic and fake certificates

**Class IDs:**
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

## Model Training

### 1. Prepare Data Configuration
The training script will automatically create `data/data.yaml`, but you can also create it manually:

```yaml
# data/data.yaml
path: ./data
train: train/images
val: validation/images
test: test/images

nc: 13
names: ['university_logo', 'registrar_signature', 'official_stamp', 'qr_code', 
        'barcode', 'watermark', 'hologram', 'serial_number', 'institution_name',
        'student_name', 'graduation_date', 'degree_title', 'seal_impression']
```

### 2. Train the Model
```bash
# Basic training
python train_model.py --data ./data --epochs 100 --batch-size 16

# Advanced training with GPU
python train_model.py \
    --data ./data \
    --epochs 200 \
    --batch-size 32 \
    --img-size 640 \
    --model-size m
```

### 3. Monitor Training
- Check `runs/train/` for training progress
- Monitor loss curves and validation metrics
- The best model will be saved as `models/weights/best.pt`

### 4. Validate Model
```bash
python train_model.py --data ./data --validate-only
```

## Running the Application

### 1. Start the API Server
```bash
python app.py
```

The server will start on `http://localhost:5000`

### 2. Test the System
```bash
# Run system tests
python test_system.py

# Test API endpoints
python client_example.py
```

### 3. Health Check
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

## API Usage

### Single Certificate Detection
```bash
curl -X POST -F "image=@certificate.jpg" http://localhost:5000/api/detect
```

### Batch Detection
```bash
curl -X POST -F "images=@cert1.jpg" -F "images=@cert2.jpg" http://localhost:5000/api/batch-detect
```

### Get Statistics
```bash
curl http://localhost:5000/api/statistics
```

### Python Client Example
```python
import requests

# Detect certificate
with open('certificate.jpg', 'rb') as f:
    response = requests.post('http://localhost:5000/api/detect', files={'image': f})
    result = response.json()
    print(f"Verdict: {result['analysis']['verdict']}")
```

## Configuration

### Environment Variables
Create a `.env` file:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
HOST=0.0.0.0
PORT=5000
MODEL_PATH=models/weights/best.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
```

### Model Configuration
Edit `config/settings.py` to customize:
- Detection thresholds
- Certificate classes
- Nigerian universities list
- Verification features

## Performance Optimization

### GPU Acceleration
```bash
# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Model Optimization
- Use smaller model size (n, s) for faster inference
- Reduce image size for faster processing
- Adjust confidence thresholds based on requirements

## Troubleshooting

### Common Issues

1. **Model not loading**
   - Check if `models/weights/best.pt` exists
   - Verify CUDA compatibility
   - Check model file integrity

2. **Low detection accuracy**
   - Increase training epochs
   - Add more diverse training data
   - Check annotation quality
   - Adjust confidence thresholds

3. **Memory issues**
   - Reduce batch size
   - Use smaller model size
   - Reduce image resolution

4. **API errors**
   - Check server logs in `logs/` directory
   - Verify file upload format
   - Check database connectivity

### Logs
Check logs in the `logs/` directory for detailed error information.

## Production Deployment

### 1. Set Production Environment
```env
DEBUG=False
SECRET_KEY=your-production-secret-key
DATABASE_URL=your-production-database-url
```

### 2. Use Production WSGI Server
```bash
pip install gunicorn
gunicorn --bind 0.0.0.0:5000 app:app
```

### 3. Configure Reverse Proxy (Nginx)
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 4. Set Up SSL
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d your-domain.com
```

## Monitoring and Maintenance

### 1. Regular Backups
- Backup the database regularly
- Backup trained models
- Backup configuration files

### 2. Performance Monitoring
- Monitor API response times
- Track detection accuracy
- Monitor system resources

### 3. Model Updates
- Retrain model with new data periodically
- Update certificate classes as needed
- Monitor for new forgery techniques

## Support

### Getting Help
1. Check the logs in `logs/` directory
2. Review the README.md file
3. Run the test script: `python test_system.py`
4. Check the API documentation

### Contact
- Create an issue on GitHub
- Contact the development team
- Check the documentation

## Next Steps

After successful setup:

1. **Collect Real Data**: Gather authentic and fake certificates from Nigerian universities
2. **Train Custom Model**: Use your dataset to train a specialized model
3. **Deploy to Production**: Set up the system in your institutional environment
4. **Integrate with Existing Systems**: Connect with your current verification workflows
5. **Monitor and Improve**: Continuously improve the system based on real-world usage

## Success Metrics

Monitor these metrics to ensure system effectiveness:

- **Detection Accuracy**: >90% for authentic certificates
- **False Positive Rate**: <5%
- **False Negative Rate**: <10%
- **Processing Speed**: <2 seconds per certificate
- **System Uptime**: >99%

## Conclusion

The Certificate Detection System is now ready for use. The system provides:

- Automated certificate verification
- Real-time detection of forgeries
- Scalable API for integration
- Comprehensive logging and monitoring
- Continuous improvement capabilities

Follow the monitoring and maintenance guidelines to ensure optimal performance and reliability.
