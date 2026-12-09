import os

# ============================================================
# config.py — Application Configuration
# Roadside Waste Management System
# ============================================================
# Do NOT hardcode credentials here.
# Copy .env.example to .env and fill in your values.
# ============================================================

class Config:
    # Flask secret key (used for session management)
    SECRET_KEY = os.environ.get('SECRET_KEY', 'rwms-dev-secret-key-change-in-production')

    # MySQL Database Configuration
    MYSQL_HOST     = os.environ.get('MYSQL_HOST',     'localhost')
    MYSQL_USER     = os.environ.get('MYSQL_USER',     'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB       = os.environ.get('MYSQL_DB',       'roadside_wms')
    MYSQL_CURSORCLASS = 'DictCursor'

    # File Upload Settings
    UPLOAD_FOLDER    = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload size
    ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}

    # Demo mode: uses JSON flat-file storage when MySQL is not available
    # Set DEMO_MODE=false in .env when MySQL is connected
    DEMO_MODE = os.environ.get('DEMO_MODE', 'true').lower() == 'true'
