import logging
import sys
from logging.handlers import RotatingFileHandler
import os

def setup_logging(log_level=logging.INFO, log_file="crawler.log"):
    """
    Configures the root logger with console and file handlers.
    """
    
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(log_level)
    
    # Formatters
    verbose_formatter = logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )
    console_formatter = logging.Formatter(
        '[%(levelname)s] %(message)s'
    )
    
    # Console Handler (Cleaner output for CLI)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(console_formatter)
    
    # File Handler (Detailed rotating logs)
    # Max size 5MB, keep 3 backup files
    file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG) # Always log debug to file
    file_handler.setFormatter(verbose_formatter)
    
    # Remove existing handlers to avoid duplicates if called twice
    if logger.hasHandlers():
        logger.handlers.clear()
        
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger
