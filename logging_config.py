"""Optimized logging configuration"""

import logging
import sys
from pathlib import Path

def setup_logging(level=logging.INFO):
    """Setup optimized logging configuration"""
    
    # Create logs directory
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Configure root logger
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / "app.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Reduce verbosity for third-party libraries
    third_party_loggers = [
        'weasyprint',
        'fontTools',
        'openai',
        'urllib3',
        'requests',
        'httpx'
    ]
    
    for logger_name in third_party_loggers:
        logging.getLogger(logger_name).setLevel(logging.WARNING)
    
    # Create app-specific logger
    app_logger = logging.getLogger('exam_app')
    app_logger.setLevel(level)
    
    return app_logger

# Use in main.py
# from logging_config import setup_logging
# logger = setup_logging()
