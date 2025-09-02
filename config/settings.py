"""
Configuration settings for Certificate Detection System
"""

import os
from datetime import timedelta

class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))
    
    # File upload settings
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'uploads')
    RESULTS_FOLDER = os.environ.get('RESULTS_FOLDER', 'results')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
    
    # YOLO Model settings
    MODEL_PATH = os.environ.get('MODEL_PATH', 'models/weights/best.pt')
    MODEL_CONFIG = os.environ.get('MODEL_CONFIG', 'models/config/yolov5s.yaml')
    CONFIDENCE_THRESHOLD = float(os.environ.get('CONFIDENCE_THRESHOLD', 0.5))
    NMS_THRESHOLD = float(os.environ.get('NMS_THRESHOLD', 0.4))
    
    # Certificate feature classes
    CERTIFICATE_CLASSES = [
        'university_logo',
        'registrar_signature', 
        'official_stamp',
        'qr_code',
        'barcode',
        'watermark',
        'hologram',
        'serial_number',
        'institution_name',
        'student_name',
        'graduation_date',
        'degree_title',
        'seal_impression'
    ]
    
    # Detection thresholds
    AUTHENTICITY_THRESHOLD = 0.8
    FORGERY_DETECTION_THRESHOLD = 0.6
    
    # Database settings
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///certificate_detection.db')
    
    # Training settings
    TRAINING_DATA_PATH = os.environ.get('TRAINING_DATA_PATH', 'data/training')
    VALIDATION_DATA_PATH = os.environ.get('VALIDATION_DATA_PATH', 'data/validation')
    TEST_DATA_PATH = os.environ.get('TEST_DATA_PATH', 'data/test')
    
    # Model training parameters
    DEFAULT_EPOCHS = 100
    DEFAULT_BATCH_SIZE = 16
    DEFAULT_LEARNING_RATE = 0.01
    DEFAULT_IMG_SIZE = 640
    
    # Logging settings
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/app.log')
    
    # Security settings
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # API rate limiting
    RATELIMIT_DEFAULT = "100 per minute"
    RATELIMIT_STORAGE_URL = "memory://"
    
    # Cache settings
    CACHE_TYPE = "simple"
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Email settings (for notifications)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # Nigerian Universities specific settings
    NIGERIAN_UNIVERSITIES = [
        'University of Uyo',
        'Federal University, Otuoke', 
        'University of Calabar',
        'Federal University of Petroleum Resources',
        'University of Benin',
        'University of Port Harcourt'
    ]
    
    # Certificate verification features
    VERIFICATION_FEATURES = {
        'logo_detection': True,
        'signature_verification': True,
        'stamp_analysis': True,
        'qr_code_scanning': True,
        'watermark_detection': True,
        'font_analysis': True,
        'layout_verification': True,
        'color_analysis': True
    }

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    LOG_LEVEL = 'WARNING'
    
    # Production specific settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    DATABASE_URL = os.environ.get('DATABASE_URL')

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DEBUG = True
    DATABASE_URL = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
