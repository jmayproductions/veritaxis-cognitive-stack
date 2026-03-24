"""
UPAS Logging Configuration

Provides centralized logging setup for the entire UPAS system.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime


def setup_logger(
    name: str = "upas",
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
    console_output: bool = True
) -> logging.Logger:
    """
    Setup logger with consistent formatting across UPAS.
    
    Args:
        name: Logger name
        level: Logging level
        log_file: Optional file path for logging
        console_output: Whether to output to console
    
    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s | %(levelname)8s | %(name)s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get logger instance with consistent configuration"""
    return logging.getLogger(name)


class LogManager:
    """Centralized log management for UPAS operations"""
    
    def __init__(self, base_log_dir: Path = Path("logs")):
        self.base_log_dir = base_log_dir
        self.base_log_dir.mkdir(parents=True, exist_ok=True)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def get_session_logger(self, component: str, level: int = logging.INFO) -> logging.Logger:
        """Get logger for a specific component with session-based file logging"""
        log_file = self.base_log_dir / f"{self.session_id}_{component}.log"
        return setup_logger(
            name=f"upas.{component}",
            level=level,
            log_file=log_file,
            console_output=True
        )
    
    def get_component_logger(self, component: str) -> logging.Logger:
        """Get logger for a specific component"""
        return get_logger(f"upas.{component}")


# Global log manager instance
log_manager = LogManager()