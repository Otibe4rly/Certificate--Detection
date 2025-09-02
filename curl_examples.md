# cURL Examples for Certificate Detection API

This document provides examples of how to use the Certificate Detection System API using cURL commands.

## Prerequisites

- The Flask server must be running on `http://localhost:5000`
- You need a certificate image file (JPG, PNG, or PDF) for testing

## Basic Usage

### 1. Health Check

Check if the server is running and healthy:

```bash
curl -X GET http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-09-01T17:41:37.833885",
  "model_loaded": true
}
```

### 2. Single Certificate Detection

Detect features in a single certificate image:

```bash
curl -X POST http://localhost:5000/api/detect \
  -F "image=@path/to/your/certificate.jpg"
```

**Windows PowerShell:**
```powershell
curl -X POST http://localhost:5000/api/detect -F "image=@path\to\your\certificate.jpg"
```

**Windows Command Prompt:**
```cmd
curl -X POST http://localhost:5000/api/detect -F "image=@path\to\your\certificate.jpg"
```

### 3. Batch Detection

Detect features in multiple certificate images:

```bash
curl -X POST http://localhost:5000/api/batch-detect \
  -F "images=@certificate1.jpg" \
  -F "images=@certificate2.jpg" \
  -F "images=@certificate3.jpg"
```

### 4. Get Detection Results

Retrieve a specific detection result:

```bash
curl -X GET "http://localhost:5000/api/results?result_id=YOUR_RESULT_ID"
```

### 5. Get All Results

Retrieve all detection results with pagination:

```bash
curl -X GET "http://localhost:5000/api/results?page=1&per_page=10"
```

### 6. Get Statistics

Get detection statistics:

```bash
curl -X GET http://localhost:5000/api/statistics
```

## Example with Real File

Assuming you have a certificate image in the `uploads` folder:

```bash
# Navigate to the project directory
cd /path/to/certificate_detection_system

# Test with an image from uploads folder
curl -X POST http://localhost:5000/api/detect \
  -F "image=@uploads/your_certificate.jpg"
```

## Response Format

Successful detection response:
```json
{
  "result_id": "unique_id_here",
  "filename": "20250901_174137_your_certificate.jpg",
  "timestamp": "2025-09-01T17:41:37.833885",
  "detection_results": {
    "university_logo": {
      "confidence": 0.95,
      "bbox": [100, 50, 200, 150]
    },
    "registrar_signature": {
      "confidence": 0.87,
      "bbox": [300, 400, 400, 450]
    }
  },
  "analysis": {
    "confidence_score": 0.91,
    "verdict": "authentic",
    "feature_count": 8,
    "suspicious_features": []
  },
  "confidence_score": 0.91,
  "verdict": "authentic"
}
```

## Error Responses

### No Image File
```json
{
  "error": "No image file provided"
}
```

### Invalid File Type
```json
{
  "error": "Invalid file type. Only JPG, PNG, PDF allowed"
}
```

### Server Error
```json
{
  "error": "Internal server error"
}
```

## Testing Different File Types

### JPG/JPEG
```bash
curl -X POST http://localhost:5000/api/detect \
  -F "image=@certificate.jpg"
```

### PNG
```bash
curl -X POST http://localhost:5000/api/detect \
  -F "image=@certificate.png"
```

### PDF
```bash
curl -X POST http://localhost:5000/api/detect \
  -F "image=@certificate.pdf"
```

## Troubleshooting

### Connection Refused
If you get "Connection refused":
- Make sure the Flask server is running: `python app.py`
- Check if port 5000 is available: `netstat -an | findstr :5000`

### File Not Found
If you get "File not found":
- Verify the image file path is correct
- Use absolute paths if needed
- Make sure the file exists and is readable

### Invalid File Type
If you get "Invalid file type":
- Ensure the file has a valid extension (.jpg, .jpeg, .png, .pdf)
- Check that the file is actually an image/PDF file

### Model Not Loaded
If you get model-related errors:
- Check the server logs for model loading issues
- Ensure the YOLO model files are present in the `models/` directory

## Performance Tips

- Use appropriate image sizes (the system can handle up to 16MB)
- For batch processing, consider processing images in smaller batches
- Monitor server resources during heavy usage

## Security Notes

- The API accepts file uploads up to 16MB
- Only image and PDF files are allowed
- Files are saved with secure filenames to prevent path traversal attacks
- Consider implementing authentication for production use
