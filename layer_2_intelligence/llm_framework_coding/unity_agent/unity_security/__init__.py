"""
Unity Security Module
Module #196 - Comprehensive Security Infrastructure
Version: 1.0.0

This module provides complete security framework for Unity projects:
- Security Manager (SecurityManager, InputValidator, SaveEncryption)
- Anti-Cheat (AntiTamper, MemoryScanner, SpeedHackDetector)
- Encryption (CheatDetector, DataSanitizer, SecureRandom)
- Validation (HashUtility, CryptoManager, NetworkSecurity)

Features:
- Input validation and sanitization
- Save file encryption
- Memory protection
- Anti-cheat detection
- Secure networking
- Editor-only guards
- Production-ready security infrastructure

Author: AI Assistant
Date: January 3, 2026
"""

from unity_security.engine import SecurityEngine
from unity_security.generators.security_manager import SecurityManagerGenerator
from unity_security.generators.anti_cheat import AntiCheatGenerator
from unity_security.generators.encryption import EncryptionGenerator
from unity_security.generators.validation import ValidationGenerator

__version__ = "1.0.0"
__module_number__ = 196

__all__ = [
    'SecurityEngine',
    'SecurityManagerGenerator',
    'AntiCheatGenerator',
    'EncryptionGenerator',
    'ValidationGenerator'
]
