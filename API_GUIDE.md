## Certificate Detection System - API and Run Guide

### Prerequisites

- Python 3.8+
- Create venv and install dependencies:

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
```

### Environment

Create a `.env` in project root (optional but recommended):

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
HOST=0.0.0.0
PORT=5000
MODEL_PATH=models/weights/best.pt
CONFIDENCE_THRESHOLD=0.5
NMS_THRESHOLD=0.4
DATABASE_URL=sqlite:///certificate_detection.db
```

### Run the server

```bash
python app.py
# Server: http://localhost:5000
```

### Health check

```bash
curl http://localhost:5000/health
```

### Endpoints

1) POST `/api/detect`
- Form-data: `image=@certificate.jpg|.png|.pdf`

```bash
curl -X POST -F "image=@certificate.jpg" http://localhost:5000/api/detect
```

2) POST `/api/batch-detect`
- Form-data: multiple `images=@file`

```bash
curl -X POST -F "images=@cert1.jpg" -F "images=@cert2.jpg" http://localhost:5000/api/batch-detect
```

3) GET `/api/results/<result_id>`

```bash
curl http://localhost:5000/api/results/<uuid>
```

4) GET `/api/results?page=1&per_page=10`

```bash
curl "http://localhost:5000/api/results?page=1&per_page=10"
```

5) GET `/api/statistics`

```bash
curl http://localhost:5000/api/statistics
```

6) POST `/api/retrain`
- JSON body: `{ "epochs": 100, "batch_size": 16, "learning_rate": 0.01 }`

```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"epochs": 100, "batch_size": 16, "learning_rate": 0.01}' \
  http://localhost:5000/api/retrain
```

### Notes

- If `models/weights/best.pt` is missing, the app loads a default YOLOv8 nano model for testing.
- PDFs are supported via PyMuPDF; large PDFs render the first page.
- Results are stored in a local SQLite DB by default (`certificate_detection.db`).


