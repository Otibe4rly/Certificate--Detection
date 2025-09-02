# Training Status Endpoints Documentation

This document describes the training status endpoints for the Certificate Detection System API.

## Overview

The training status endpoints allow you to:
- Monitor the progress of model training sessions
- Retrieve detailed information about training jobs
- Update training progress and metrics
- List all training sessions with filtering and pagination

## Base URL

```
http://localhost:5000/api
```

## Endpoints

### 1. GET /api/training-status/{training_id}

Retrieves the current status and progress of a specific training session.

#### URL Parameters

- `training_id` (string, required): The unique identifier of the training session

#### Response Format

**Success Response (200 OK):**
```json
{
  "training_id": "uuid-string",
  "status": "training",
  "progress": 25.0,
  "current_epoch": 12,
  "total_epochs": 50,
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

**Error Response (404 Not Found):**
```json
{
  "error": "Training session not found"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "Internal server error"
}
```

#### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `training_id` | string | Unique identifier for the training session |
| `status` | string | Current status: `training`, `completed`, `failed`, `paused` |
| `progress` | float | Training progress as percentage (0.0 - 100.0) |
| `current_epoch` | integer | Current training epoch |
| `total_epochs` | integer | Total number of epochs for training |
| `start_time` | string | ISO timestamp when training started |
| `end_time` | string | ISO timestamp when training completed (null if ongoing) |
| `created_at` | string | ISO timestamp when session was created |
| `metrics` | object | Training metrics (loss, accuracy, etc.) |
| `estimated_time_remaining` | string | Estimated time to completion (only for active training) |
| `elapsed_time` | string | Time elapsed since training started |

#### Example Usage

```bash
curl -X GET "http://localhost:5000/api/training-status/123e4567-e89b-12d3-a456-426614174000"
```

```python
import requests

response = requests.get("http://localhost:5000/api/training-status/123e4567-e89b-12d3-a456-426614174000")
training_status = response.json()
print(f"Training Progress: {training_status['progress']}%")
```

### 2. GET /api/training-sessions

Retrieves all training sessions with pagination and optional status filtering.

#### Query Parameters

- `page` (integer, optional): Page number for pagination (default: 1)
- `per_page` (integer, optional): Number of items per page (default: 10)
- `status` (string, optional): Filter by status (e.g., "training", "completed", "failed")

#### Response Format

**Success Response (200 OK):**
```json
{
  "training_sessions": [
    {
      "id": "uuid-string-1",
      "status": "training",
      "progress": 25.0,
      "current_epoch": 12,
      "total_epochs": 50,
      "start_time": "2024-01-15T10:30:00",
      "end_time": null,
      "created_at": "2024-01-15T10:30:00",
      "metrics": {}
    },
    {
      "id": "uuid-string-2",
      "status": "completed",
      "progress": 100.0,
      "current_epoch": 50,
      "total_epochs": 50,
      "start_time": "2024-01-14T09:00:00",
      "end_time": "2024-01-14T15:30:00",
      "created_at": "2024-01-14T09:00:00",
      "metrics": {
        "final_loss": 0.12,
        "final_accuracy": 0.94
      }
    }
  ],
  "total": 2,
  "page": 1,
  "per_page": 10,
  "pages": 1
}
```

#### Example Usage

```bash
# Get all training sessions
curl -X GET "http://localhost:5000/api/training-sessions"

# Get training sessions with pagination
curl -X GET "http://localhost:5000/api/training-sessions?page=1&per_page=5"

# Filter by status
curl -X GET "http://localhost:5000/api/training-sessions?status=training"
```

### 3. PUT /api/training-status/{training_id}/update

Updates the status and progress of a training session.

#### URL Parameters

- `training_id` (string, required): The unique identifier of the training session

#### Request Body

```json
{
  "status": "training",
  "progress": 50.0,
  "current_epoch": 25,
  "total_epochs": 50,
  "metrics": {
    "loss": 0.32,
    "accuracy": 0.85,
    "learning_rate": 0.01
  }
}
```

#### Required Fields

- `status` (string): The new status of the training session

#### Optional Fields

- `progress` (float): Training progress as percentage (0.0 - 100.0)
- `current_epoch` (integer): Current training epoch
- `total_epochs` (integer): Total number of epochs
- `metrics` (object): Training metrics and performance data

#### Response Format

**Success Response (200 OK):**
```json
{
  "message": "Training status updated successfully",
  "training_id": "uuid-string"
}
```

**Error Response (400 Bad Request):**
```json
{
  "error": "Status is required"
}
```

**Error Response (500 Internal Server Error):**
```json
{
  "error": "Failed to update training status"
}
```

#### Example Usage

```bash
curl -X PUT "http://localhost:5000/api/training-status/123e4567-e89b-12d3-a456-426614174000/update" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "training",
    "progress": 75.0,
    "current_epoch": 37,
    "total_epochs": 50,
    "metrics": {
      "loss": 0.28,
      "accuracy": 0.89
    }
  }'
```

```python
import requests

update_data = {
    "status": "training",
    "progress": 75.0,
    "current_epoch": 37,
    "total_epochs": 50,
    "metrics": {
        "loss": 0.28,
        "accuracy": 0.89
    }
}

response = requests.put(
    "http://localhost:5000/api/training-status/123e4567-e89b-12d3-a456-426614174000/update",
    json=update_data
)
```

## Training Status Values

### Status Types

| Status | Description |
|--------|-------------|
| `training` | Training is currently in progress |
| `completed` | Training has finished successfully |
| `failed` | Training has failed with an error |
| `paused` | Training has been paused |
| `queued` | Training is waiting to start |

### Progress Calculation

Progress is calculated as:
```
progress = (current_epoch / total_epochs) * 100
```

### Metrics Structure

The metrics object can contain any training-related data:

```json
{
  "loss": 0.25,
  "accuracy": 0.92,
  "learning_rate": 0.01,
  "batch_size": 16,
  "validation_loss": 0.28,
  "validation_accuracy": 0.89
}
```

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request data
- `404 Not Found`: Training session not found
- `500 Internal Server Error`: Server error

## Integration with Training Process

To properly track training progress, your training script should:

1. **Start Training**: Call `/api/retrain` to create a training session
2. **Update Progress**: Periodically call `/api/training-status/{id}/update` to update progress
3. **Complete Training**: Update status to "completed" when training finishes
4. **Handle Errors**: Update status to "failed" if training encounters errors

### Example Training Integration

```python
import requests
import time

def start_training():
    # Start training
    response = requests.post("http://localhost:5000/api/retrain", json={
        "epochs": 100,
        "batch_size": 16,
        "learning_rate": 0.01
    })
    
    if response.status_code == 200:
        training_id = response.json()['training_id']
        
        # Simulate training progress
        for epoch in range(100):
            # Update progress every 10 epochs
            if epoch % 10 == 0:
                progress = (epoch / 100) * 100
                requests.put(f"http://localhost:5000/api/training-status/{training_id}/update", json={
                    "status": "training",
                    "progress": progress,
                    "current_epoch": epoch,
                    "total_epochs": 100,
                    "metrics": {
                        "loss": 0.5 - (epoch * 0.005),
                        "accuracy": 0.5 + (epoch * 0.005)
                    }
                })
            
            time.sleep(0.1)  # Simulate training time
        
        # Mark training as completed
        requests.put(f"http://localhost:5000/api/training-status/{training_id}/update", json={
            "status": "completed",
            "progress": 100.0,
            "current_epoch": 100,
            "total_epochs": 100,
            "metrics": {
                "final_loss": 0.05,
                "final_accuracy": 0.95
            }
        })
        
        return training_id
    
    return None
```

## Testing

Use the provided test script to verify the endpoints:

```bash
python test_training_status.py
```

Make sure the Flask application is running before testing.

## Database Schema

Training sessions are stored in the `training_sessions` table:

```sql
CREATE TABLE training_sessions (
    id TEXT PRIMARY KEY,
    status TEXT NOT NULL,
    progress REAL DEFAULT 0.0,
    current_epoch INTEGER DEFAULT 0,
    total_epochs INTEGER DEFAULT 0,
    metrics TEXT,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Security Considerations

- Consider implementing authentication for training endpoints
- Validate training parameters to prevent resource abuse
- Implement rate limiting for status updates
- Log all training operations for audit purposes

## Performance Notes

- Training status is cached in memory for active sessions
- Database queries are optimized with proper indexing
- Pagination is implemented for large numbers of training sessions
- Status updates are batched when possible
