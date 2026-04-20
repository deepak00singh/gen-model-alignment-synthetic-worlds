import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'super-secret-dev-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(BASE_DIR, "data", "app.db")}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-super-secret')
    
    # Ratelimit storage
    RATELIMIT_STORAGE_URI = "memory://"

    # CORS
    CORS_ALLOWED_ORIGINS = ["*"] # In production, restrict this.

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    CORS_ALLOWED_ORIGINS = ["https://yourdomain.com"]

config_by_name = dict(
    dev=DevelopmentConfig,
    prod=ProductionConfig
)
