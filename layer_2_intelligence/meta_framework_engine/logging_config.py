"""
Logging configuration for Meta Framework.
Structured logging for production environments.
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from datetime import datetime


class LogConfig:
    """Configure logging for the Meta Framework."""
    
    LOG_LEVELS = {
        'DEBUG': logging.DEBUG,
        'INFO': logging.INFO,
        'WARNING': logging.WARNING,
        'ERROR': logging.ERROR,
        'CRITICAL': logging.CRITICAL,
    }
    
    @staticmethod
    def setup(
        level: str = 'INFO',
        log_file: Optional[Path] = None,
        log_dir: Optional[Path] = None,
    ) -> logging.Logger:
        """
        Set up logging for Meta Framework.
        
        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Path to log file (if None, logs to console only)
            log_dir: Directory for log files (creates if needed)
            
        Returns:
            Configured logger instance
        """
        logger = logging.getLogger('meta_framework')
        logger.setLevel(LogConfig.LOG_LEVELS.get(level, logging.INFO))
        
        # Clear existing handlers
        logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(LogConfig.LOG_LEVELS.get(level, logging.INFO))
        
        # Format with structured logging
        formatter = logging.Formatter(
            '[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler (if requested)
        if log_file or log_dir:
            log_dir = log_dir or Path.cwd() / 'logs'
            log_dir.mkdir(parents=True, exist_ok=True)
            
            if not log_file:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                log_file = log_dir / f'meta_framework_{timestamp}.log'
            else:
                log_file = Path(log_file)
                log_file.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10MB
                backupCount=5,
            )
            file_handler.setLevel(LogConfig.LOG_LEVELS.get(level, logging.DEBUG))
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(f'meta_framework.{name}')
