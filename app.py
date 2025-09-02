"""
Certificate Detection System API
Customized YOLO Model for Fake Certificate Detection in Nigerian Universities
"""

import os
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from PIL import Image
import io
import base64

from models.yolo_detector import YOLOCertificateDetector
from utils.image_processor import ImageProcessor
from utils.database import DatabaseManager
from config.settings import Config
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__)
app.config.from_object(Config)
CORS(app)

# Initialize components
detector = YOLOCertificateDetector()
image_processor = ImageProcessor()
db_manager = DatabaseManager()

# Ensure required directories exist
required_dirs = [
    app.config['UPLOAD_FOLDER'],
    app.config['RESULTS_FOLDER'],
    'logs',
    'models/weights',
    'models/config',
    'data/training/images',
    'data/training/labels',
    'data/validation/images',
    'data/validation/labels',
    'data/test/images',
    'data/test/labels'
]
for folder in required_dirs:
    os.makedirs(folder, exist_ok=True)

# Ensure a minimal data configuration exists
data_yaml_path = os.path.join('data', 'data.yaml')
if not os.path.exists(data_yaml_path):
    try:
        os.makedirs('data', exist_ok=True)
        with open(data_yaml_path, 'w') as f:
            f.write(
                "path: ./data\n" \
                "train: train/images\n" \
                "val: validation/images\n" \
                "test: test/images\n\n" \
                "nc: 13\n" \
                "names: ['university_logo', 'registrar_signature', 'official_stamp', 'qr_code', 'barcode', 'watermark', 'hologram', 'serial_number', 'institution_name', 'student_name', 'graduation_date', 'degree_title', 'seal_impression']\n"
            )
        logger.info("Created minimal data/data.yaml for training configuration")
    except Exception as e:
        logger.warning(f"Failed to create data/data.yaml: {e}")

# Configure file logging
log_file_path = app.config.get('LOG_FILE', 'logs/app.log')
try:
    os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
    file_handler = logging.FileHandler(log_file_path)
    file_handler.setLevel(getattr(logging, app.config.get('LOG_LEVEL', 'INFO')))
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
except Exception as e:
    logger.warning(f"Failed to setup file logging: {e}")

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': detector.is_model_loaded()
    })

@app.route('/api/detect', methods=['POST'])
def detect_certificate():
    """
    Main endpoint for certificate detection
    Accepts image file and returns detection results
    """
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Only JPG, PNG, PDF allowed'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process image
        image = image_processor.load_image(filepath)
        if image is None:
            return jsonify({'error': 'Failed to load image'}), 400
        
        # Preprocess image
        processed_image = image_processor.preprocess_image(image)
        
        # Perform detection
        detection_results = detector.detect_features(processed_image)
        
        # Analyze results
        analysis = detector.analyze_certificate(detection_results)
        
        # Save results
        result_id = db_manager.save_detection_result(
            filename=filename,
            results=detection_results,
            analysis=analysis
        )
        
        # Generate response
        response = {
            'result_id': result_id,
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'detection_results': detection_results,
            'analysis': analysis,
            'confidence_score': analysis.get('confidence_score', 0.0),
            'verdict': analysis.get('verdict', 'unknown')
        }
        
        return jsonify(response), 200
        
    except Exception as e:
        logger.error(f"Error in detection: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/batch-detect', methods=['POST'])
def batch_detect():
    """
    Batch detection endpoint for multiple certificates
    """
    try:
        if 'images' not in request.files:
            return jsonify({'error': 'No images provided'}), 400
        
        files = request.files.getlist('images')
        if not files:
            return jsonify({'error': 'No files selected'}), 400
        
        results = []
        
        for file in files:
            if file.filename == '':
                continue
                
            if not allowed_file(file.filename):
                continue
            
            # Process each file
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Detect features
            image = image_processor.load_image(filepath)
            if image is not None:
                processed_image = image_processor.preprocess_image(image)
                detection_results = detector.detect_features(processed_image)
                analysis = detector.analyze_certificate(detection_results)
                
                results.append({
                    'filename': filename,
                    'detection_results': detection_results,
                    'analysis': analysis
                })
        
        return jsonify({
            'batch_results': results,
            'total_processed': len(results),
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error in batch detection: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/results/<result_id>', methods=['GET'])
def get_result(result_id):
    """Retrieve specific detection result"""
    try:
        result = db_manager.get_detection_result(result_id)
        if result is None:
            return jsonify({'error': 'Result not found'}), 404
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error retrieving result: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/results', methods=['GET'])
def get_all_results():
    """Retrieve all detection results with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        results = db_manager.get_all_results(page, per_page)
        
        return jsonify({
            'results': results['data'],
            'total': results['total'],
            'page': page,
            'per_page': per_page,
            'pages': results['pages']
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving results: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get detection statistics"""
    try:
        stats = db_manager.get_statistics()
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"Error retrieving statistics: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/retrain', methods=['POST'])
def retrain_model():
    """
    Retrain the YOLO model with new data
    Requires authentication and training data
    """
    try:
        # Check authentication (implement as needed)
        # auth_token = request.headers.get('Authorization')
        # if not verify_auth(auth_token):
        #     return jsonify({'error': 'Unauthorized'}), 401
        
        # Get training parameters
        data = request.get_json()
        epochs = data.get('epochs', 100)
        batch_size = data.get('batch_size', 16)
        learning_rate = data.get('learning_rate', 0.01)
        
        # Start training
        training_result = detector.retrain_model(
            epochs=epochs,
            batch_size=batch_size,
            learning_rate=learning_rate
        )
        
        if 'error' in training_result:
            return jsonify(training_result), 400
        
        # Save training session to database
        training_id = training_result['training_id']
        success = db_manager.save_training_session(
            training_id=training_id,
            status='training',
            progress=0.0,
            current_epoch=0,
            total_epochs=epochs,
            metrics={}
        )
        
        if not success:
            logger.warning(f"Failed to save training session {training_id} to database")
        
        return jsonify({
            'message': 'Training started successfully',
            'training_id': training_id,
            'status': 'training',
            'epochs': epochs,
            'batch_size': batch_size,
            'learning_rate': learning_rate
        }), 200
        
    except Exception as e:
        logger.error(f"Error in model retraining: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/training-status/<training_id>', methods=['GET'])
def get_training_status(training_id):
    """Get training status for a specific training session"""
    try:
        # First try to get from database
        training_session = db_manager.get_training_session(training_id)
        
        if training_session:
            # Format the response
            response = {
                'training_id': training_session['id'],
                'status': training_session['status'],
                'progress': training_session['progress'],
                'current_epoch': training_session['current_epoch'],
                'total_epochs': training_session['total_epochs'],
                'start_time': training_session['start_time'],
                'end_time': training_session['end_time'],
                'created_at': training_session['created_at'],
                'metrics': training_session['metrics']
            }
            
            # Add estimated time remaining if training is in progress
            if training_session['status'] == 'training' and training_session['progress'] > 0:
                if training_session['start_time']:
                    start_time = datetime.fromisoformat(training_session['start_time'].replace('Z', '+00:00'))
                    elapsed = datetime.now().replace(tzinfo=start_time.tzinfo) - start_time
                    if training_session['progress'] > 0:
                        estimated_total = elapsed / (training_session['progress'] / 100)
                        remaining = estimated_total - elapsed
                        response['estimated_time_remaining'] = str(remaining).split('.')[0]  # Remove microseconds
                        response['elapsed_time'] = str(elapsed).split('.')[0]
            
            return jsonify(response), 200
        else:
            # Fallback to detector's in-memory status
            detector_status = detector.get_training_status(training_id)
            if 'error' not in detector_status:
                return jsonify(detector_status), 200
            else:
                return jsonify({'error': 'Training session not found'}), 404
        
    except Exception as e:
        logger.error(f"Error getting training status: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/training-sessions', methods=['GET'])
def get_all_training_sessions():
    """Get all training sessions with pagination"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status_filter = request.args.get('status', None)  # Optional status filter
        
        # Get training sessions from database
        sessions = db_manager.get_all_training_sessions(page, per_page, status_filter)
        
        return jsonify({
            'training_sessions': sessions['data'],
            'total': sessions['total'],
            'page': page,
            'per_page': per_page,
            'pages': sessions['pages']
        }), 200
        
    except Exception as e:
        logger.error(f"Error retrieving training sessions: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/training-status/<training_id>/update', methods=['PUT'])
def update_training_status(training_id):
    """Update training status and progress"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        # Update training session in database
        success = db_manager.save_training_session(
            training_id=training_id,
            status=data['status'],
            progress=data.get('progress', 0.0),
            current_epoch=data.get('current_epoch', 0),
            total_epochs=data.get('total_epochs', 0),
            metrics=data.get('metrics', {})
        )
        
        if success:
            return jsonify({
                'message': 'Training status updated successfully',
                'training_id': training_id
            }), 200
        else:
            return jsonify({'error': 'Failed to update training status'}), 500
        
    except Exception as e:
        logger.error(f"Error updating training status: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'pdf'}

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Load the model on startup
    detector.load_model()
    
    app.run(
        host=app.config['HOST'],
        port=app.config['PORT'],
        debug=app.config['DEBUG']
    )
