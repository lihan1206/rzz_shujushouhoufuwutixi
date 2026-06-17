import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sw-copyright-mgmt-2024-key')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'data.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    GENERATED_FOLDER = os.path.join(BASE_DIR, 'generated')
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024
    PERMANENT_SESSION_LIFETIME = 28800

    ALLOWED_SOURCE_EXT = {'.zip'}
    ALLOWED_DOC_EXT = {'.pdf', '.docx', '.doc'}
    ALLOWED_IMAGE_EXT = {'.jpg', '.jpeg', '.png', '.bmp'}
