# Training Status Endpoints - cURL Examples

This file contains cURL examples for testing the training status endpoints.

## Prerequisites

Make sure the Flask application is running:
```bash
python app.py
```

The server should be accessible at `http://localhost:5000`

## 1. Start a Training Session

```bash
curl -X POST "http://localhost:5000/api/retrain" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 100,
    "batch_size": 16,
    "learning_rate": 0.01
  }'
```

**Expected Response:**
```json
{
  "message": "Training started successfully",
  "training_id": "uuid-string",
  "status": "training",
  "epochs": 100,
  "batch_size": 16,
  "learning_rate": 0.01
}
```

## 2. Get Training Status

Replace `{training_id}` with the actual training ID from step 1:

```bash
curl -X GET "http://localhost:5000/api/training-status/{training_id}"
```

**Expected Response:**
```json
{
  "training_id": "uuid-string",
  "status": "training",
  "progress": 0.0,
  "current_epoch": 0,
  "total_epochs": 100,
  "start_time": "2024-01-15T10:30:00",
  "end_time": null,
  "created_at": "2024-01-15T10:30:00",
  "metrics": {}
}
```

## 3. Update Training Progress

```bash
curl -X PUT "http://localhost:5000/api/training-status/{training_id}/update" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "training",
    "progress": 25.0,
    "current_epoch": 25,
    "total_epochs": 100,
    "metrics": {
      "loss": 0.45,
      "accuracy": 0.78
    }
  }'
```

**Expected Response:**
```json
{
  "message": "Training status updated successfully",
  "training_id": "uuid-string"
}
```

## 4. Get Updated Training Status

```bash
curl -X GET "http://localhost:5000/api/training-status/{training_id}"
```

**Expected Response:**
```json
{
  "training_id": "uuid-string",
  "status": "training",
  "progress": 25.0,
  "current_epoch": 25,
  "total_epochs": 100,
  "start_time": "2024-01-15T10:30:00",
  "end_time": null,
  "created_at": "2024-01-15T10:30:00",
  "metrics": {
    "loss": 0.45,
    "accuracy": 0.78
  },
  "estimated_time_remaining": "0:45:30",
  "elapsed_time": "0:15:20"
}
```

## 5. Get All Training Sessions

```bash
# Get all sessions
curl -X GET "http://localhost:5000/api/training-sessions"

# Get with pagination
curl -X GET "http://localhost:5000/api/training-sessions?page=1&per_page=5"

# Filter by status
curl -X GET "http://localhost:5000/api/training-sessions?status=training"
```

## 6. Complete Training

```bash
curl -X PUT "http://localhost:5000/api/training-status/{training_id}/update" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "progress": 100.0,
    "current_epoch": 100,
    "total_epochs": 100,
    "metrics": {
      "final_loss": 0.12,
      "final_accuracy": 0.94
    }
  }'
```

## 7. Test Error Cases

### Non-existent Training ID
```bash
curl -X GET "http://localhost:5000/api/training-status/nonexistent-id"
```

**Expected Response (404):**
```json
{
  "error": "Training session not found"
}
```

### Update with Missing Status
```bash
curl -X PUT "http://localhost:5000/api/training-status/{training_id}/update" \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response (400):**
```json
{
  "error": "Status is required"
}
```

## Complete Training Workflow Example

Here's a complete example that simulates a training session:

```bash
# 1. Start training
RESPONSE=$(curl -s -X POST "http://localhost:5000/api/retrain" \
  -H "Content-Type: application/json" \
  -d '{
    "epochs": 50,
    "batch_size": 16,
    "learning_rate": 0.01
  }')

# Extract training ID
TRAINING_ID=$(echo $RESPONSE | grep -o '"training_id":"[^"]*"' | cut -d'"' -f4)
echo "Training ID: $TRAINING_ID"

# 2. Simulate training progress updates
for epoch in 10 20 30 40 50; do
  progress=$((epoch * 2))
  
  curl -X PUT "http://localhost:5000/api/training-status/$TRAINING_ID/update" \
    -H "Content-Type: application/json" \
    -d "{
      \"status\": \"training\",
      \"progress\": $progress,
      \"current_epoch\": $epoch,
      \"total_epochs\": 50,
      \"metrics\": {
        \"loss\": $(echo "0.5 - $epoch * 0.01" | bc -l),
        \"accuracy\": $(echo "0.5 + $epoch * 0.01" | bc -l)
      }
    }"
  
  echo "Updated progress to ${progress}%"
  sleep 1
done

# 3. Complete training
curl -X PUT "http://localhost:5000/api/training-status/$TRAINING_ID/update" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed",
    "progress": 100.0,
    "current_epoch": 50,
    "total_epochs": 50,
    "metrics": {
      "final_loss": 0.05,
      "final_accuracy": 0.95
    }
  }'

echo "Training completed!"

# 4. Check final status
curl -X GET "http://localhost:5000/api/training-status/$TRAINING_ID"
```

## Windows PowerShell Examples

If you're using Windows PowerShell, use these commands:

```powershell
# Start training
$response = Invoke-RestMethod -Uri "http://localhost:5000/api/retrain" -Method POST -ContentType "application/json" -Body '{"epochs": 100, "batch_size": 16, "learning_rate": 0.01}'
$trainingId = $response.training_id

# Get status
Invoke-RestMethod -Uri "http://localhost:5000/api/training-status/$trainingId" -Method GET

# Update progress
$updateData = @{
    status = "training"
    progress = 50.0
    current_epoch = 50
    total_epochs = 100
    metrics = @{
        loss = 0.25
        accuracy = 0.85
    }
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/training-status/$trainingId/update" -Method PUT -ContentType "application/json" -Body $updateData
```

## Troubleshooting

### Connection Refused
- Make sure the Flask app is running: `python app.py`
- Check if the port 5000 is available

### Invalid JSON
- Ensure proper JSON formatting
- Use single quotes around the entire JSON string in bash
- Escape quotes properly in PowerShell

### Training ID Not Found
- Use the training ID returned from the `/api/retrain` endpoint
- Check if the training session was created successfully

### Database Errors
- Ensure the database file is writable
- Check if the `training_sessions` table exists
- Verify database permissions
