"""
Log Analyzer Module
===================

Analyzes operational logs to extract patterns, failure modes, and generate runbooks.
Identifies anomalies and documents common error scenarios.

Author: JMAY Framework
Version: 1.0.0
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime, timedelta
import re
import json
import logging

logger = logging.getLogger(__name__)


class LogLevel(str, Enum):
    """Log severity levels."""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AnomalyType(str, Enum):
    """Types of detected anomalies."""
    ERROR_SPIKE = "error_spike"
    UNUSUAL_PATTERN = "unusual_pattern"
    MISSING_DATA = "missing_data"
    PERFORMANCE_DEGRADATION = "performance_degradation"
    REPEATED_FAILURE = "repeated_failure"


@dataclass
class LogEntry:
    """A single log entry."""
    timestamp: str
    level: LogLevel
    message: str
    component: str = ""
    error_code: str = ""
    context: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "level": self.level.value,
            "message": self.message,
            "component": self.component,
            "error_code": self.error_code,
            "context": self.context
        }


@dataclass
class LogPattern:
    """A detected pattern in logs."""
    pattern_name: str
    description: str
    regex: str
    frequency: int  # How many times seen
    examples: List[str] = field(default_factory=list)
    severity: str = "info"  # info, warning, critical
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern": self.pattern_name,
            "description": self.description,
            "regex": self.regex,
            "frequency": self.frequency,
            "examples": self.examples,
            "severity": self.severity
        }


@dataclass
class Anomaly:
    """A detected anomaly in logs."""
    anomaly_type: AnomalyType
    timestamp: str
    description: str
    affected_component: str = ""
    severity: str = "warning"
    related_logs: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.anomaly_type.value,
            "timestamp": self.timestamp,
            "description": self.description,
            "component": self.affected_component,
            "severity": self.severity,
            "related_logs": self.related_logs
        }


class AnomalyDetector:
    """Detects anomalies in log patterns."""
    
    def __init__(self):
        self.baseline: Dict[str, int] = {}  # Component -> normal error count
        self.spike_threshold = 3.0  # 3x normal = spike
        
    def detect(self, logs: List[LogEntry]) -> List[Anomaly]:
        """Detect anomalies in logs."""
        anomalies = []
        
        # Group logs by component and level
        by_component = {}
        for log in logs:
            key = f"{log.component}:{log.level.value}"
            if key not in by_component:
                by_component[key] = []
            by_component[key].append(log)
        
        # Detect error spikes
        for key, entries in by_component.items():
            if "ERROR" in key or "CRITICAL" in key:
                normal_rate = self.baseline.get(key, 1)
                current_rate = len(entries)
                
                if current_rate > normal_rate * self.spike_threshold:
                    component = key.split(":")[0]
                    anomalies.append(Anomaly(
                        anomaly_type=AnomalyType.ERROR_SPIKE,
                        timestamp=datetime.utcnow().isoformat(),
                        description=f"Error spike detected: {current_rate} errors (baseline: {normal_rate})",
                        affected_component=component,
                        severity="critical",
                        related_logs=[e.message[:100] for e in entries[:5]]
                    ))
        
        return anomalies


class LogAnalyzer:
    """
    Analyzes logs to extract patterns and anomalies.
    
    Example:
        analyzer = LogAnalyzer(log_dir="./logs/")
        analyzer.analyze_all()
        
        patterns = analyzer.get_patterns()
        anomalies = analyzer.get_anomalies()
    """
    
    def __init__(self, log_dir: str = ""):
        """Initialize log analyzer."""
        self.log_dir = Path(log_dir) if log_dir else Path(".")
        self.logs: List[LogEntry] = []
        self.patterns: Dict[str, LogPattern] = {}
        self.anomalies: List[Anomaly] = []
        self.anomaly_detector = AnomalyDetector()
        
        # Common log patterns
        self.known_patterns = {
            "database_error": (
                r"database|db|connection|timeout|pool",
                "Database connectivity or query issue"
            ),
            "auth_error": (
                r"auth|permission|forbidden|unauthorized|token",
                "Authentication or authorization failure"
            ),
            "rate_limit": (
                r"rate limit|throttle|quota|too many",
                "Rate limiting or quota exceeded"
            ),
            "network_error": (
                r"connection refused|network|socket|timeout",
                "Network connectivity issue"
            ),
            "validation_error": (
                r"validation|invalid|schema|constraint",
                "Input validation failure"
            ),
            "memory_error": (
                r"memory|heap|oom|out of memory",
                "Memory exhaustion issue"
            ),
        }
        
        logger.info(f"[OK] Log analyzer initialized (dir: {self.log_dir})")
    
    def analyze_file(self, file_path: str) -> List[LogEntry]:
        """
        Analyze a single log file.
        
        Args:
            file_path: Path to log file
            
        Returns:
            List of LogEntry instances
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Log file not found: {file_path}")
        
        entries = []
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    entry = self._parse_log_line(line)
                    if entry:
                        entries.append(entry)
                        self.logs.append(entry)
        except Exception as e:
            logger.error(f"[ERROR] Failed to parse {file_path}: {e}")
        
        logger.info(f"[OK] Parsed {len(entries)} log entries from {path.name}")
        return entries
    
    def analyze_all(self) -> Dict[str, Any]:
        """Analyze all log files in directory."""
        if not self.log_dir.exists():
            logger.warning(f"[WARN] Log directory not found: {self.log_dir}")
            return {"entries": 0, "patterns": 0, "anomalies": 0}
        
        log_files = list(self.log_dir.glob("*.log"))
        
        for log_file in log_files:
            try:
                self.analyze_file(str(log_file))
            except Exception as e:
                logger.error(f"[ERROR] Failed to analyze {log_file}: {e}")
        
        # Extract patterns
        self._extract_patterns()
        
        # Detect anomalies
        self.anomalies = self.anomaly_detector.detect(self.logs)
        
        return {
            "entries": len(self.logs),
            "patterns": len(self.patterns),
            "anomalies": len(self.anomalies)
        }
    
    def _parse_log_line(self, line: str) -> Optional[LogEntry]:
        """
        Parse a log line into a LogEntry.
        Supports common formats: [TIMESTAMP] LEVEL: message
        """
        # Try to extract timestamp
        timestamp_match = re.match(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', line)
        timestamp = timestamp_match.group(1) if timestamp_match else datetime.utcnow().isoformat()
        
        # Try to extract level
        level_match = re.search(r'\[(DEBUG|INFO|WARNING|ERROR|CRITICAL)\]', line)
        level_str = level_match.group(1) if level_match else "INFO"
        
        try:
            level = LogLevel(level_str)
        except ValueError:
            level = LogLevel.INFO
        
        # Try to extract component
        component_match = re.search(r'component=([^\s]+)|from ([^\s]+)', line)
        component = component_match.group(1) if component_match else ""
        
        # Try to extract error code
        error_code_match = re.search(r'error_code=([^\s]+)|code=([^\s]+)', line)
        error_code = error_code_match.group(1) if error_code_match else ""
        
        return LogEntry(
            timestamp=timestamp,
            level=level,
            message=line[:500],  # Limit message length
            component=component,
            error_code=error_code
        )
    
    def _extract_patterns(self):
        """Extract patterns from logs."""
        for pattern_name, (regex, description) in self.known_patterns.items():
            pattern = LogPattern(
                pattern_name=pattern_name,
                description=description,
                regex=regex,
                frequency=0
            )
            
            # Count pattern matches
            matching_logs = []
            for log in self.logs:
                if re.search(regex, log.message, re.IGNORECASE):
                    matching_logs.append(log.message[:100])
                    pattern.frequency += 1
            
            if pattern.frequency > 0:
                pattern.examples = matching_logs[:5]
                pattern.severity = "critical" if pattern.frequency > 10 else "warning"
                self.patterns[pattern_name] = pattern
        
        logger.info(f"[OK] Extracted {len(self.patterns)} patterns from logs")
    
    def get_patterns(self) -> List[LogPattern]:
        """Get all detected patterns."""
        return list(self.patterns.values())
    
    def get_anomalies(self) -> List[Anomaly]:
        """Get all detected anomalies."""
        return self.anomalies
    
    def get_error_summary(self) -> Dict[str, int]:
        """Get summary of errors by type."""
        summary = {}
        
        for log in self.logs:
            if log.level in [LogLevel.ERROR, LogLevel.CRITICAL]:
                key = f"{log.component}:{log.level.value}"
                summary[key] = summary.get(key, 0) + 1
        
        return dict(sorted(summary.items(), key=lambda x: x[1], reverse=True))
    
    def get_failure_modes(self) -> List[str]:
        """
        Identify common failure modes from logs.
        
        Returns:
            List of failure mode descriptions
        """
        failure_modes = []
        
        for pattern in self.get_patterns():
            if pattern.severity in ["warning", "critical"] and pattern.frequency > 2:
                failure_modes.append(
                    f"{pattern.pattern_name.replace('_', ' ').title()} "
                    f"(seen {pattern.frequency} times)"
                )
        
        return failure_modes
