import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database - Use absolute path to avoid issues
    # Get the directory where this config.py file is located
    basedir = os.path.abspath(os.path.dirname(__file__))
    
    # Create database folder if it doesn't exist
    db_folder = os.path.join(basedir, 'database')
    os.makedirs(db_folder, exist_ok=True)
    
    # Full path to database file
    db_path = os.path.join(db_folder, 'school.db')
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Print for debugging (remove later)
    print(f"Database will be created at: {SQLALCHEMY_DATABASE_URI}")
    
    # Email Configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME')
    
    # Admin Credentials
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME') or 'admin'
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD') or 'admin123'