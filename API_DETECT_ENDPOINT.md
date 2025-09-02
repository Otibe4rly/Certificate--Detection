# Certificate Detection System - `/api/detect` Endpoint

## Overview

The `/api/detect` endpoint is the core API endpoint for the Certificate Detection System. It accepts certificate images and returns detailed analysis results including detected features, authenticity assessment, and confidence scores.

**Endpoint:** `POST http://localhost:5000/api/detect`

## Current Status

✅ **ENDPOINT IS FULLY IMPLEMENTED AND RUNNING**  
✅ **Server is healthy and listening on port 5000**  
✅ **YOLO model is loaded and ready**  
✅ **All supporting components are operational**

## How It Works

1. **Image Upload**: Accepts certificate images (JPG, PNG, PDF)
2. **Preprocessing**: Optimizes image for YOLO detection
3. **Feature Detection**: Uses trained YOLO model to detect 13 certificate features
4. **Analysis**: Evaluates authenticity based on detected features
5. **Storage**: Saves results to database for future reference
6. **Response**: Returns comprehensive detection results

## Supported File Formats

- **JPG/JPEG** - Standard image format
- **PNG** - Lossless image format  
- **PDF** - Document format (converted to image for processing)

## Certificate Features Detected

The system detects 13 key certificate features:

1. **university_logo** - Institution branding
2. **registrar_signature** - Official signature
3. **official_stamp** - Government/Institution stamp
4. **qr_code** - Quick response code
5. **barcode** - Machine-readable code
6. **watermark** - Security watermark
7. **hologram** - Anti-counterfeit hologram
8. **serial_number** - Unique identifier
9. **institution_name** - School/University name
10. **student_name** - Graduate's name
11. **graduation_date** - Date of graduation
12. **degree_title** - Type of degree awarded
13. **seal_impression** - Official seal

## API Request Format

### Method
```
POST
```

### URL
```
http://localhost:5000/api/detect
```

### Headers
```
Content-Type: multipart/form-data
```

### Body (Form Data)
```
image: [file] - Certificate image file
```

### Example Request
```bash
curl -X POST http://localhost:5000/api/detect \
  -F "image=@certificate.jpg"
```

## API Response Format

### Success Response (200)
```json
{
  "result_id": "unique_identifier",
  "filename": "processed_filename.jpg",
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

### Error Responses

#### 400 - Bad Request
```json
{
  "error": "No image file provided"
}
```

```json
{
  "error": "Invalid file type. Only JPG, PNG, PDF allowed"
}
```

#### 500 - Internal Server Error
```json
{
  "error": "Internal server error"
}
```

## Response Fields Explained

### Core Fields
- **result_id**: Unique identifier for the detection result
- **filename**: Processed filename with timestamp
- **timestamp**: ISO timestamp of detection
- **confidence_score**: Overall confidence (0.0 to 1.0)
- **verdict**: Final assessment (authentic/suspicious/forged)

### Detection Results
- **detection_results**: Object containing detected features
- Each feature includes:
  - **confidence**: Detection confidence (0.0 to 1.0)
  - **bbox**: Bounding box coordinates [x1, y1, x2, y2]

### Analysis
- **analysis**: Detailed analysis object
- **feature_count**: Number of features detected
- **suspicious_features**: List of potentially suspicious elements

## Testing the Endpoint

### 1. Web Interface
Open `test_web_interface.html` in your browser for a visual testing interface.

### 2. Python Script
Run the test script:
```bash
python test_detect_endpoint.py
```

### 3. cURL Commands
Use the examples in `curl_examples.md` for command-line testing.

### 4. Health Check
Verify server status:
```bash
curl http://localhost:5000/health
```

## File Size Limits

- **Maximum file size**: 16MB
- **Recommended**: Under 5MB for optimal performance
- **Supported formats**: JPG, PNG, PDF

## Performance Characteristics

- **Processing time**: 2-10 seconds per image (depends on size/complexity)
- **Memory usage**: Optimized for efficient processing
- **Concurrent requests**: Handles multiple simultaneous requests
- **Model inference**: GPU-accelerated if available

## Database Storage

All detection results are automatically stored in `certificate_detection.db` with:
- Original filename and processed filename
- Detection results and analysis
- Timestamp and metadata
- Unique result identifier

## Error Handling

The endpoint includes comprehensive error handling for:
- Missing files
- Invalid file types
- File processing errors
- Model inference failures
- Database storage issues

## Security Features

- **Secure filenames**: Prevents path traversal attacks
- **File type validation**: Only allows specified formats
- **Size limits**: Prevents resource exhaustion
- **Input sanitization**: Protects against malicious inputs

## Related Endpoints

- **`/health`** - Server health check
- **`/api/batch-detect`** - Process multiple images
- **`/api/results`** - Retrieve detection results
- **`/api/statistics`** - Get system statistics
- **`/api/retrain`** - Retrain the model

## Troubleshooting

### Common Issues

1. **Server not running**
   - Start with: `python app.py`
   - Check port 5000 availability

2. **Model not loaded**
   - Verify YOLO model files exist
   - Check server logs for errors

3. **File upload failures**
   - Verify file format and size
   - Check file permissions

4. **Processing errors**
   - Ensure image is readable
   - Check server resources

### Debug Information

- **Logs**: Check `logs/app.log` for detailed error information
- **Health endpoint**: Use `/health` to verify system status
- **Console output**: Monitor terminal for real-time information

## Development Notes

- **Framework**: Flask with CORS support
- **Model**: Custom YOLO implementation
- **Database**: SQLite with SQLAlchemy ORM
- **Image processing**: OpenCV and PIL
- **File handling**: Secure file uploads with Werkzeug

## Future Enhancements

- **Authentication**: JWT-based access control
- **Rate limiting**: API usage throttling
- **Caching**: Redis-based result caching
- **Webhooks**: Real-time result notifications
- **Batch processing**: Async job queues

## Support

For issues or questions:
1. Check the logs in `logs/app.log`
2. Verify server health with `/health` endpoint
3. Review error messages in API responses
4. Check system requirements and dependencies

---

**Last Updated**: September 1, 2025  
**Status**: ✅ Production Ready  
**Version**: 1.0.0
