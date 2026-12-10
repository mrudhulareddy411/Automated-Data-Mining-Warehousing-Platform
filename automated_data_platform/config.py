import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'capstone-dwdm-secret-key-2026')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    PROCESSED_FOLDER = os.path.join(BASE_DIR, 'processed')
    SAMPLE_DATA_FOLDER = os.path.join(BASE_DIR, 'sample_data')
    MAX_CONTENT_LENGTH = 32 * 1024 * 1024  # 32 MB limit
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
    
    # SQLite Warehouse database
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'warehouse.db')
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
