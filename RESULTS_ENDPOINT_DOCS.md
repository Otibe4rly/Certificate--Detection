# GET /api/results/<result_id> Endpoint Documentation

## Overview

The `GET /api/results/<result_id>` endpoint allows you to retrieve detailed information about a specific certificate detection result by its unique identifier.

## Endpoint Details

- **URL**: `/api/results/<result_id>`
- **Method**: `GET`
- **Authentication**: None required (public endpoint)
- **Content-Type**: `application/json`

## Parameters

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `result_id` | string | Unique identifier (UUID) of the detection result | Yes |

## Response Format

### Success Response (200 OK)

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "20250101_120000_certificate.jpg",
  "detection_results": {
    "university_logo": {
      "confidence": 0.95,
      "bbox": [100, 50, 200, 150]
    },
    "registrar_signature": {
      "confidence": 0.87,
      "bbox": [300, 400, 400, 450]
    },
    "official_stamp": {
      "confidence": 0.92,
      "bbox": [250, 250, 350, 350]
    }
  },
  "analysis": {
    "confidence_score": 0.91,
    "verdict": "authentic",
    "feature_count": 8,
    "suspicious_features": [],
    "missing_features": ["qr_code"],
    "overall_quality": "high"
  },
  "confidence_score": 0.91,
  "verdict": "authentic",
  "created_at": "2025-01-01T12:00:00"
}
```

### Error Responses

#### 404 Not Found
```json
{
  "error": "Result not found"
}
```

#### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

## Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique identifier (UUID) of the result |
| `filename` | string | Original filename of the uploaded certificate |
| `detection_results` | object | Raw YOLO detection output with confidence scores and bounding boxes |
| `analysis` | object | Processed analysis results and authenticity assessment |
| `confidence_score` | float | Overall confidence score (0.0 to 1.0) |
| `verdict` | string | Final authenticity verdict |
| `created_at` | string | ISO timestamp when the result was created |

### Detection Results Structure

The `detection_results` field contains the raw output from the YOLO model:

```json
{
  "feature_name": {
    "confidence": 0.95,
    "bbox": [x1, y1, x2, y2]
  }
}
```

Where:
- `feature_name`: Name of the detected certificate feature
- `confidence`: Detection confidence (0.0 to 1.0)
- `bbox`: Bounding box coordinates [x1, y1, x2, y2]

### Analysis Structure

The `analysis` field contains processed results:

```json
{
  "confidence_score": 0.91,
  "verdict": "authentic",
  "feature_count": 8,
  "suspicious_features": [],
  "missing_features": ["qr_code"],
  "overall_quality": "high"
}
```

## Usage Examples

### cURL

```bash
# Get a specific result by ID
curl -X GET "http://localhost:5000/api/results/550e8400-e29b-41d4-a716-446655440000"

# With verbose output
curl -v -X GET "http://localhost:5000/api/results/550e8400-e29b-41d4-a716-446655440000"
```

### Python

```python
import requests

# Get result by ID
result_id = "550e8400-e29b-41d4-a716-446655440000"
response = requests.get(f"http://localhost:5000/api/results/{result_id}")

if response.status_code == 200:
    result = response.json()
    print(f"Verdict: {result['verdict']}")
    print(f"Confidence: {result['confidence_score']}")
else:
    print(f"Error: {response.status_code}")
```

### JavaScript

```javascript
// Get result by ID
const resultId = "550e8400-e29b-41d4-a716-446655440000";
fetch(`http://localhost:5000/api/results/${resultId}`)
  .then(response => response.json())
  .then(result => {
    console.log(`Verdict: ${result.verdict}`);
    console.log(`Confidence: ${result.confidence_score}`);
  })
  .catch(error => console.error('Error:', error));
```

## Verdict Values

The endpoint returns one of the following verdict values:

| Verdict | Description | Confidence Range |
|---------|-------------|------------------|
| `authentic` | Certificate appears genuine | 0.8 - 1.0 |
| `likely_authentic` | Certificate likely genuine | 0.6 - 0.79 |
| `suspicious` | Certificate has concerning features | 0.4 - 0.59 |
| `likely_fake` | Certificate likely fraudulent | 0.2 - 0.39 |
| `fake` | Certificate appears fraudulent | 0.0 - 0.19 |
| `unknown` | Unable to determine | N/A |

## Error Handling

### Common Error Scenarios

1. **Invalid Result ID Format**
   - The endpoint accepts any string as a result ID
   - Invalid UUIDs will return 404 if not found in database

2. **Non-existent Result ID**
   - Returns 404 with "Result not found" message
   - This is the expected behavior for missing results

3. **Database Connection Issues**
   - Returns 500 with "Internal server error" message
   - Check server logs for detailed error information

### Best Practices

1. **Always check response status codes**
2. **Handle 404 errors gracefully** - the result may have been deleted
3. **Implement retry logic for 500 errors**
4. **Validate result_id format before making requests**

## Rate Limiting

Currently, no rate limiting is implemented on this endpoint. However, it's recommended to:

- Limit requests to reasonable frequencies
- Implement caching for frequently accessed results
- Consider implementing authentication for production use

## Security Considerations

- The endpoint is publicly accessible
- No input validation on result_id format
- Results are stored in SQLite database
- Consider implementing authentication for sensitive data

## Related Endpoints

- `POST /api/detect` - Create a new detection result
- `GET /api/results` - Get all results with pagination
- `GET /api/statistics` - Get detection statistics
- `GET /health` - Check server health

## Testing

### Manual Testing

1. Start the server: `python app.py`
2. Create a detection result using `/api/detect`
3. Copy the returned `result_id`
4. Test the endpoint: `GET /api/results/{result_id}`

### Automated Testing

Run the test suite:

```bash
# Run all tests
python test_results_endpoint.py

# Run demonstration
python demo_results_endpoint.py
```

## Troubleshooting

### Common Issues

1. **Connection Refused**
   - Ensure the Flask server is running
   - Check if port 5000 is available

2. **Result Not Found**
   - Verify the result_id is correct
   - Check if the result was deleted
   - Ensure the database is accessible

3. **Internal Server Error**
   - Check server logs for detailed error messages
   - Verify database file permissions
   - Check if required dependencies are installed

### Debug Mode

Enable debug mode in the Flask app for detailed error information:

```python
app.run(debug=True)
```

## Performance

- **Response Time**: Typically < 100ms for database queries
- **Database**: SQLite with indexed queries
- **Caching**: No built-in caching (implement as needed)
- **Scalability**: Suitable for moderate loads

## Future Enhancements

Potential improvements for this endpoint:

1. **Caching Layer**: Implement Redis or in-memory caching
2. **Authentication**: Add JWT or API key authentication
3. **Rate Limiting**: Implement request rate limiting
4. **Response Compression**: Add gzip compression
5. **Real-time Updates**: WebSocket support for live updates
6. **Bulk Retrieval**: Support for multiple result IDs

## Support

For issues or questions about this endpoint:

1. Check the server logs for error details
2. Verify the database is accessible and properly configured
3. Test with the provided test scripts
4. Review the main application code in `app.py`
