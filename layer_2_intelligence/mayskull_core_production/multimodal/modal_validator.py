"""
MaySkull Modal Validator

Input validation for multimodal data with format verification and safety checks.
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging

from .modality import ModalityType, ModalityProfile, get_profile
from .schemas import MultimodalInput, ModalityMetadata

logger = logging.getLogger(__name__)


class ValidationSeverity(Enum):
    """Severity levels for validation issues"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class ValidationIssue:
    """A validation issue found during validation"""
    severity: ValidationSeverity
    modality: ModalityType
    message: str
    field: Optional[str] = None
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of input validation"""
    is_valid: bool
    issues: List[ValidationIssue] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def has_errors(self) -> bool:
        """Check if there are any errors"""
        return any(
            issue.severity in {ValidationSeverity.ERROR, ValidationSeverity.CRITICAL}
            for issue in self.issues
        )
    
    def has_warnings(self) -> bool:
        """Check if there are any warnings"""
        return any(
            issue.severity == ValidationSeverity.WARNING
            for issue in self.issues
        )
    
    def get_error_messages(self) -> List[str]:
        """Get all error messages"""
        return [
            issue.message
            for issue in self.issues
            if issue.severity in {ValidationSeverity.ERROR, ValidationSeverity.CRITICAL}
        ]
    
    def get_warning_messages(self) -> List[str]:
        """Get all warning messages"""
        return [
            issue.message
            for issue in self.issues
            if issue.severity == ValidationSeverity.WARNING
        ]


class ModalValidator:
    """
    Validator for multimodal inputs.
    
    Performs:
    - Format verification
    - Size limits checking
    - Modality compatibility checking
    - Safety validation
    - Metadata validation
    """
    
    def __init__(
        self,
        strict: bool = False,
        max_size_bytes: int = 500 * 1024 * 1024  # 500MB default
    ):
        self.strict = strict
        self.max_size_bytes = max_size_bytes
        
        # Dangerous file extensions
        self._dangerous_extensions = {
            'exe', 'dll', 'so', 'dylib', 'bat', 'sh', 'ps1', 'vbs', 'js'
        }
    
    def validate(
        self,
        multimodal_input: MultimodalInput
    ) -> ValidationResult:
        """
        Validate a multimodal input.
        
        Args:
            multimodal_input: The input to validate
            
        Returns:
            ValidationResult: Validation results
        """
        result = ValidationResult(is_valid=True)
        
        try:
            # Check if input has any modalities
            if not multimodal_input.modalities:
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    modality=ModalityType.UNKNOWN,
                    message="No modalities present in input"
                ))
                result.is_valid = False
                return result
            
            # Validate each modality
            for modality_type, data in multimodal_input.modalities.items():
                metadata = multimodal_input.metadata.get(modality_type)
                
                # Validate modality
                modality_result = self.validate_modality(
                    modality_type,
                    data,
                    metadata
                )
                
                result.issues.extend(modality_result.issues)
                result.warnings.extend(modality_result.warnings)
            
            # Check total size
            total_size = multimodal_input.total_size_bytes()
            if total_size > self.max_size_bytes:
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    modality=ModalityType.UNKNOWN,
                    message=f"Total input size ({total_size} bytes) exceeds limit ({self.max_size_bytes} bytes)",
                    suggestion="Reduce input size or compress data"
                ))
                result.is_valid = False
            
            # Check for modality conflicts
            conflict_issues = self._check_modality_conflicts(multimodal_input)
            result.issues.extend(conflict_issues)
            
            # Update overall validity
            result.is_valid = not result.has_errors()
            
        except Exception as e:
            logger.error(f"Validation error: {e}")
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.CRITICAL,
                modality=ModalityType.UNKNOWN,
                message=f"Validation failed with exception: {e}"
            ))
            result.is_valid = False
        
        return result
    
    def validate_modality(
        self,
        modality_type: ModalityType,
        data: Any,
        metadata: Optional[ModalityMetadata] = None
    ) -> ValidationResult:
        """
        Validate a single modality.
        
        Args:
            modality_type: Type of modality
            data: Data to validate
            metadata: Optional metadata
            
        Returns:
            ValidationResult: Validation results
        """
        result = ValidationResult(is_valid=True)
        
        try:
            # Get profile for this modality
            profile = get_profile(modality_type)
            
            # Check data is not None
            if data is None:
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    modality=modality_type,
                    message="Data is None",
                    field="data"
                ))
                result.is_valid = False
                return result
            
            # Validate metadata if present
            if metadata:
                if not metadata.is_valid():
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.WARNING,
                        modality=modality_type,
                        message="Metadata is invalid or incomplete",
                        field="metadata"
                    ))
                
                # Check size limits
                if metadata.size_bytes > profile.max_size_bytes:
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.ERROR,
                        modality=modality_type,
                        message=f"Size ({metadata.size_bytes} bytes) exceeds limit ({profile.max_size_bytes} bytes)",
                        field="size_bytes",
                        suggestion="Compress or reduce size"
                    ))
                    result.is_valid = False
                
                # Check format
                if metadata.format and not profile.is_format_supported(metadata.format):
                    severity = ValidationSeverity.ERROR if self.strict else ValidationSeverity.WARNING
                    result.issues.append(ValidationIssue(
                        severity=severity,
                        modality=modality_type,
                        message=f"Format '{metadata.format}' not in supported formats: {profile.supported_formats}",
                        field="format"
                    ))
                    if self.strict:
                        result.is_valid = False
                
                # Safety check for dangerous file types
                if metadata.format and metadata.format in self._dangerous_extensions:
                    result.issues.append(ValidationIssue(
                        severity=ValidationSeverity.CRITICAL,
                        modality=modality_type,
                        message=f"Dangerous file type detected: {metadata.format}",
                        field="format",
                        suggestion="This file type is not allowed for security reasons"
                    ))
                    result.is_valid = False
            
            # Type-specific validation
            if modality_type == ModalityType.TEXT:
                result = self._validate_text(data, metadata, result)
            elif modality_type == ModalityType.IMAGE:
                result = self._validate_image(data, metadata, result)
            elif modality_type == ModalityType.AUDIO:
                result = self._validate_audio(data, metadata, result)
            elif modality_type == ModalityType.VIDEO:
                result = self._validate_video(data, metadata, result)
            
        except Exception as e:
            logger.error(f"Modality validation error: {e}")
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                modality=modality_type,
                message=f"Validation failed: {e}"
            ))
            result.is_valid = False
        
        return result
    
    def _validate_text(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata],
        result: ValidationResult
    ) -> ValidationResult:
        """Validate text data"""
        if not isinstance(data, (str, bytes)):
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                modality=ModalityType.TEXT,
                message=f"Text data must be str or bytes, got {type(data).__name__}",
                field="data"
            ))
            result.is_valid = False
        
        if isinstance(data, str) and len(data) == 0:
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.WARNING,
                modality=ModalityType.TEXT,
                message="Text data is empty",
                field="data"
            ))
        
        return result
    
    def _validate_image(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata],
        result: ValidationResult
    ) -> ValidationResult:
        """Validate image data"""
        try:
            from PIL import Image
            import io
            
            # Try to load as PIL Image
            if isinstance(data, Image.Image):
                pass  # Already valid
            elif isinstance(data, bytes):
                Image.open(io.BytesIO(data))
            elif isinstance(data, str):
                Image.open(data)
            else:
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    modality=ModalityType.IMAGE,
                    message=f"Invalid image data type: {type(data).__name__}",
                    field="data"
                ))
                result.is_valid = False
        
        except ImportError:
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.WARNING,
                modality=ModalityType.IMAGE,
                message="PIL not available, skipping image validation",
                field="data"
            ))
        except Exception as e:
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                modality=ModalityType.IMAGE,
                message=f"Failed to load image: {e}",
                field="data"
            ))
            result.is_valid = False
        
        return result
    
    def _validate_audio(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata],
        result: ValidationResult
    ) -> ValidationResult:
        """Validate audio data"""
        # Basic type check
        if not isinstance(data, (bytes, str)):
            import numpy as np
            if not isinstance(data, np.ndarray):
                result.issues.append(ValidationIssue(
                    severity=ValidationSeverity.ERROR,
                    modality=ModalityType.AUDIO,
                    message=f"Audio data must be bytes, str (path), or ndarray, got {type(data).__name__}",
                    field="data"
                ))
                result.is_valid = False
        
        return result
    
    def _validate_video(
        self,
        data: Any,
        metadata: Optional[ModalityMetadata],
        result: ValidationResult
    ) -> ValidationResult:
        """Validate video data"""
        # Basic type check
        if not isinstance(data, (bytes, str)):
            result.issues.append(ValidationIssue(
                severity=ValidationSeverity.ERROR,
                modality=ModalityType.VIDEO,
                message=f"Video data must be bytes or str (path), got {type(data).__name__}",
                field="data"
            ))
            result.is_valid = False
        
        return result
    
    def _check_modality_conflicts(
        self,
        multimodal_input: MultimodalInput
    ) -> List[ValidationIssue]:
        """Check for conflicts between modalities"""
        issues = []
        
        modalities = multimodal_input.get_modality_types()
        
        # Check for incompatible combinations (if any)
        # Currently no known conflicts
        
        # Check if primary modality is present
        if multimodal_input.primary_modality not in modalities:
            issues.append(ValidationIssue(
                severity=ValidationSeverity.WARNING,
                modality=multimodal_input.primary_modality,
                message=f"Primary modality {multimodal_input.primary_modality.value} not present in input",
                field="primary_modality",
                suggestion="Set primary_modality to one of the present modalities"
            ))
        
        return issues
