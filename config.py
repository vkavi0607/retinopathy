"""
Configuration Settings for RetinalAI
"""

import os
from datetime import timedelta

# Flask Configuration
class Config:
    """Base configuration"""
    
    # Flask Settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = False
    TESTING = False
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}
    
    # Image Processing Settings
    IMAGE_TARGET_SIZE = (224, 224)
    
    # Model Configuration
    MODEL_PATH = 'models/dr_model.h5'  # Path to pre-trained model
    MODEL_CONFIDENCE_THRESHOLD = 0.3  # Minimum confidence for prediction
    
    # AI Model Classes
    DR_CLASSES = ['No DR', 'Mild', 'Moderate', 'Severe']
    NUM_CLASSES = 4
    
    # Performance Settings
    MAX_WORKERS = 4  # For parallel processing
    REQUEST_TIMEOUT = 30  # Seconds
    
    # CORS Configuration
    CORS_ORIGINS = ['localhost', '127.0.0.1']
    CORS_METHODS = ['GET', 'POST', 'OPTIONS']
    
    # Session Configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True  # Requires HTTPS


class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False


# Select configuration based on environment
def get_config():
    """Get configuration based on FLASK_ENV"""
    env = os.environ.get('FLASK_ENV', 'development')
    
    if env == 'production':
        return ProductionConfig
    elif env == 'testing':
        return TestingConfig
    else:
        return DevelopmentConfig
