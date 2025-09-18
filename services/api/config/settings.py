"""
Configuration settings for the Knowledge Graph API
"""

import os
from typing import Optional

class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Neptune settings
    NEPTUNE_ENDPOINT = os.getenv('NEPTUNE_ENDPOINT', 'localhost')
    NEPTUNE_PORT = os.getenv('NEPTUNE_PORT', '8182')
    NEPTUNE_SSL = os.getenv('NEPTUNE_SSL', 'True').lower() == 'true'
    
    # S3 settings
    S3_BUCKET_NAME = os.getenv('S3_BUCKET_NAME', 'knowledge-graph-data')
    AWS_REGION = os.getenv('AWS_REGION', 'us-east-1')
    
    # Bedrock settings
    BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-v2')
    BEDROCK_MAX_TOKENS = int(os.getenv('BEDROCK_MAX_TOKENS', '1000'))
    
    # API settings
    API_VERSION = 'v1'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Logging settings
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    NEPTUNE_ENDPOINT = 'localhost'
    NEPTUNE_PORT = '8182'
    NEPTUNE_SSL = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    NEPTUNE_SSL = True

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    NEPTUNE_ENDPOINT = 'localhost'
    NEPTUNE_PORT = '8182'
    NEPTUNE_SSL = False

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

def get_config(config_name: Optional[str] = None) -> Config:
    """Get configuration class based on environment"""
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])
