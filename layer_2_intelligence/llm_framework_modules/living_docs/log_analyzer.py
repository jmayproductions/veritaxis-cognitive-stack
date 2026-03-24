"""
Log Analyzer Module

Extracts documentation insights from system logs:
- Usage patterns and frequency
- Error patterns and failure modes
- Performance characteristics
- User behavior trends
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Pattern
from enum import Enum
from collections import Counter, defaultdict
import re
import json


class LogLevel(Enum):
    """Log severity levels"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class LogEntry:
    """A single log entry"""
    timestamp: datetime
    level: LogLevel
    message: str
    component: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    stack_trace: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "timestamp": self.timestamp.isoformat(),
            "level": self.level.value,
            "message": self.message,
            "component": self.component,
            "metadata": self.metadata,
            "stack_trace": self.stack_trace,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'LogEntry':
        """Create from dictionary"""
        return cls(
            timestamp=datetime.fromisoformat(data["timestamp"]),
            level=LogLevel(data["level"]),
            message=data["message"],
            component=data.get("component"),
            metadata=data.get("metadata", {}),
            stack_trace=data.get("stack_trace"),
        )


@dataclass
class LogPattern:
    """A recurring pattern in logs"""
    pattern: str
    count: int
    examples: List[str] = field(default_factory=list)
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    components: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "pattern": self.pattern,
            "count": self.count,
            "examples": self.examples[:5],  # Limit examples
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "components": self.components,
        }


@dataclass
class LogInsight:
    """Insights extracted from logs"""
    total_entries: int
    date_range: tuple[datetime, datetime]
    level_distribution: Dict[str, int] = field(default_factory=dict)
    top_patterns: List[LogPattern] = field(default_factory=list)
    error_patterns: List[LogPattern] = field(default_factory=list)
    usage_patterns: List[Dict[str, Any]] = field(default_factory=list)
    performance_issues: List[Dict[str, Any]] = field(default_factory=list)
    component_activity: Dict[str, int] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "total_entries": self.total_entries,
            "date_range": [self.date_range[0].isoformat(), self.date_range[1].isoformat()],
            "level_distribution": self.level_distribution,
            "top_patterns": [p.to_dict() for p in self.top_patterns],
            "error_patterns": [p.to_dict() for p in self.error_patterns],
            "usage_patterns": self.usage_patterns,
            "performance_issues": self.performance_issues,
            "component_activity": self.component_activity,
        }


class LogAnalyzer:
    """
    Analyzes system logs to extract documentation insights
    
    Capabilities:
    - Pattern detection (errors, warnings, usage)
    - Frequency analysis
    - Error trending
    - Performance issue detection
    - Component usage tracking
    
    Supports multiple log formats:
    - Structured JSON logs
    - Standard application logs
    - Custom formats via regex
    """
    
    def __init__(self, lookback_days: int = 30, max_entries: int = 10000):
        """
        Initialize log analyzer
        
        Args:
            lookback_days: How many days of logs to analyze
            max_entries: Maximum number of log entries to process
        """
        self.lookback_days = lookback_days
        self.max_entries = max_entries
        self.entries: List[LogEntry] = []
        
    def parse_log_file(self, filepath: str, format_pattern: Optional[str] = None) -> List[LogEntry]:
        """
        Parse log file into structured entries
        
        Args:
            filepath: Path to log file
            format_pattern: Optional regex pattern for custom log format
            
        Returns:
            List of parsed log entries
            
        Example:
            >>> analyzer = LogAnalyzer()
            >>> entries = analyzer.parse_log_file("app.log")
            >>> print(f"Parsed {len(entries)} entries")
        """
        entries = []
        cutoff_date = datetime.now() - timedelta(days=self.lookback_days)
        
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    
                    # Try JSON format first
                    if line.startswith('{'):
                        entry = self._parse_json_log(line)
                    else:
                        # Standard log format
                        entry = self._parse_standard_log(line, format_pattern)
                    
                    if entry and entry.timestamp >= cutoff_date:
                        entries.append(entry)
                        
                    if len(entries) >= self.max_entries:
                        break
        
        except FileNotFoundError:
            pass
        
        self.entries.extend(entries)
        return entries
    
    def parse_json_logs(self, log_data: List[Dict[str, Any]]) -> List[LogEntry]:
        """
        Parse structured JSON log data
        
        Args:
            log_data: List of log entry dictionaries
            
        Returns:
            List of parsed log entries
        """
        entries = []
        cutoff_date = datetime.now() - timedelta(days=self.lookback_days)
        
        for item in log_data[:self.max_entries]:
            try:
                timestamp = datetime.fromisoformat(item.get("timestamp", item.get("time", "")))
                if timestamp < cutoff_date:
                    continue
                
                level_str = item.get("level", item.get("severity", "INFO")).upper()
                try:
                    level = LogLevel[level_str]
                except KeyError:
                    level = LogLevel.INFO
                
                entry = LogEntry(
                    timestamp=timestamp,
                    level=level,
                    message=item.get("message", item.get("msg", "")),
                    component=item.get("component", item.get("logger", None)),
                    metadata={k: v for k, v in item.items() 
                             if k not in ["timestamp", "time", "level", "severity", "message", "msg"]},
                )
                entries.append(entry)
            except (ValueError, KeyError):
                continue
        
        self.entries.extend(entries)
        return entries
    
    def analyze(self) -> LogInsight:
        """
        Analyze collected log entries
        
        Returns:
            LogInsight with extracted patterns and insights
            
        Example:
            >>> analyzer = LogAnalyzer()
            >>> analyzer.parse_log_file("app.log")
            >>> insights = analyzer.analyze()
            >>> print(f"Found {len(insights.error_patterns)} error patterns")
        """
        if not self.entries:
            return LogInsight(
                total_entries=0,
                date_range=(datetime.now(), datetime.now()),
            )
        
        # Sort by timestamp
        self.entries.sort(key=lambda e: e.timestamp)
        
        insight = LogInsight(
            total_entries=len(self.entries),
            date_range=(self.entries[0].timestamp, self.entries[-1].timestamp),
        )
        
        # Level distribution
        level_counter = Counter(e.level.value for e in self.entries)
        insight.level_distribution = dict(level_counter)
        
        # Component activity
        component_counter = Counter(e.component for e in self.entries if e.component)
        insight.component_activity = dict(component_counter.most_common(10))
        
        # Extract patterns
        insight.top_patterns = self._extract_patterns(self.entries)
        
        # Extract error patterns
        error_entries = [e for e in self.entries if e.level in [LogLevel.ERROR, LogLevel.CRITICAL]]
        insight.error_patterns = self._extract_patterns(error_entries, max_patterns=20)
        
        # Detect usage patterns
        insight.usage_patterns = self._detect_usage_patterns()
        
        # Detect performance issues
        insight.performance_issues = self._detect_performance_issues()
        
        return insight
    
    def extract_functionality_description(self, insight: LogInsight) -> str:
        """
        Generate functionality description from log patterns
        
        Args:
            insight: Log analysis insights
            
        Returns:
            Description of observed system behavior
        """
        parts = []
        
        if insight.total_entries > 0:
            parts.append(f"System processed {insight.total_entries:,} events over " +
                        f"{(insight.date_range[1] - insight.date_range[0]).days} days.")
        
        if insight.component_activity:
            active_components = list(insight.component_activity.keys())[:3]
            parts.append(f"Most active components: {', '.join(active_components)}")
        
        if insight.usage_patterns:
            parts.append(f"Observed {len(insight.usage_patterns)} usage patterns including: " +
                        ", ".join(p["name"] for p in insight.usage_patterns[:3]))
        
        return " ".join(parts) if parts else "No significant activity observed."
    
    def extract_error_descriptions(self, insight: LogInsight) -> List[Dict[str, str]]:
        """
        Generate error/failure descriptions from logs
        
        Args:
            insight: Log analysis insights
            
        Returns:
            List of error mode descriptions
        """
        errors = []
        
        for pattern in insight.error_patterns[:10]:
            errors.append({
                "name": self._humanize_pattern(pattern.pattern),
                "description": f"Occurred {pattern.count} times. " +
                              f"Example: {pattern.examples[0] if pattern.examples else 'N/A'}",
            })
        
        if not errors and insight.level_distribution.get("ERROR", 0) > 0:
            error_count = insight.level_distribution["ERROR"]
            errors.append({
                "name": "Generic Errors",
                "description": f"{error_count} error events logged without clear pattern.",
            })
        
        return errors
    
    def extract_performance_insights(self, insight: LogInsight) -> List[str]:
        """
        Extract performance-related insights
        
        Args:
            insight: Log analysis insights
            
        Returns:
            List of performance observations
        """
        insights = []
        
        for issue in insight.performance_issues:
            insights.append(
                f"{issue['type']}: {issue['description']} " +
                f"(occurred {issue['count']} times)"
            )
        
        # Check for high-frequency patterns that might indicate performance issues
        for pattern in insight.top_patterns[:5]:
            if pattern.count > 100:
                insights.append(
                    f"High-frequency operation: '{self._humanize_pattern(pattern.pattern)}' " +
                    f"executed {pattern.count} times"
                )
        
        return insights
    
    def _parse_json_log(self, line: str) -> Optional[LogEntry]:
        """Parse JSON-formatted log line"""
        try:
            data = json.loads(line)
            return LogEntry.from_dict(data)
        except (json.JSONDecodeError, KeyError, ValueError):
            return None
    
    def _parse_standard_log(self, line: str, format_pattern: Optional[str] = None) -> Optional[LogEntry]:
        """Parse standard log line"""
        # Default pattern: "2024-01-10 12:34:56 INFO [Component] Message"
        default_pattern = r'(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(\w+)\s+(?:\[([^\]]+)\])?\s*(.+)'
        pattern = format_pattern or default_pattern
        
        match = re.match(pattern, line)
        if not match:
            return None
        
        try:
            timestamp_str = match.group(1)
            level_str = match.group(2).upper()
            component = match.group(3) if len(match.groups()) >= 3 else None
            message = match.group(4) if len(match.groups()) >= 4 else ""
            
            timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
            
            try:
                level = LogLevel[level_str]
            except KeyError:
                level = LogLevel.INFO
            
            return LogEntry(
                timestamp=timestamp,
                level=level,
                message=message,
                component=component,
            )
        except (ValueError, IndexError):
            return None
    
    def _extract_patterns(self, entries: List[LogEntry], max_patterns: int = 10) -> List[LogPattern]:
        """Extract recurring patterns from log entries"""
        # Normalize messages and count occurrences
        normalized_messages = defaultdict(lambda: {
            "count": 0,
            "examples": [],
            "timestamps": [],
            "components": set(),
        })
        
        for entry in entries:
            # Normalize message (replace numbers, IDs with placeholders)
            normalized = re.sub(r'\b\d+\b', '{N}', entry.message)
            normalized = re.sub(r'\b[0-9a-f]{8,}\b', '{ID}', normalized, flags=re.IGNORECASE)
            normalized = re.sub(r'\b\d+\.\d+\b', '{NUM}', normalized)
            
            data = normalized_messages[normalized]
            data["count"] += 1
            if len(data["examples"]) < 5:
                data["examples"].append(entry.message)
            data["timestamps"].append(entry.timestamp)
            if entry.component:
                data["components"].add(entry.component)
        
        # Convert to LogPattern objects
        patterns = []
        for pattern_text, data in sorted(normalized_messages.items(), 
                                        key=lambda x: x[1]["count"], 
                                        reverse=True)[:max_patterns]:
            pattern = LogPattern(
                pattern=pattern_text,
                count=data["count"],
                examples=data["examples"],
                first_seen=min(data["timestamps"]) if data["timestamps"] else None,
                last_seen=max(data["timestamps"]) if data["timestamps"] else None,
                components=list(data["components"]),
            )
            patterns.append(pattern)
        
        return patterns
    
    def _detect_usage_patterns(self) -> List[Dict[str, Any]]:
        """Detect usage patterns from logs"""
        patterns = []
        
        # Group by hour to detect peak usage times
        hourly_activity = defaultdict(int)
        for entry in self.entries:
            hour = entry.timestamp.hour
            hourly_activity[hour] += 1
        
        if hourly_activity:
            peak_hour = max(hourly_activity.items(), key=lambda x: x[1])
            patterns.append({
                "name": "Peak Activity Time",
                "description": f"Highest activity at hour {peak_hour[0]}:00 with {peak_hour[1]} events",
            })
        
        # Detect component interaction patterns
        if len(self.entries) > 10:
            component_sequences = []
            for i in range(len(self.entries) - 1):
                if self.entries[i].component and self.entries[i+1].component:
                    seq = (self.entries[i].component, self.entries[i+1].component)
                    component_sequences.append(seq)
            
            if component_sequences:
                common_seq = Counter(component_sequences).most_common(1)[0]
                patterns.append({
                    "name": "Component Interaction",
                    "description": f"Frequent flow: {common_seq[0][0]} → {common_seq[0][1]} ({common_seq[1]} times)",
                })
        
        return patterns
    
    def _detect_performance_issues(self) -> List[Dict[str, Any]]:
        """Detect potential performance issues from logs"""
        issues = []
        
        # Look for timeout/slow operation keywords
        slow_keywords = ['timeout', 'slow', 'latency', 'delay', 'retry']
        slow_entries = [
            e for e in self.entries
            if any(kw in e.message.lower() for kw in slow_keywords)
        ]
        
        if slow_entries:
            issues.append({
                "type": "Slow Operations",
                "description": f"Detected {len(slow_entries)} slow/timeout events",
                "count": len(slow_entries),
            })
        
        # Look for high error rates
        error_count = sum(1 for e in self.entries if e.level in [LogLevel.ERROR, LogLevel.CRITICAL])
        error_rate = error_count / len(self.entries) if self.entries else 0
        
        if error_rate > 0.05:  # More than 5% errors
            issues.append({
                "type": "High Error Rate",
                "description": f"{error_rate*100:.1f}% of events are errors",
                "count": error_count,
            })
        
        return issues
    
    def _humanize_pattern(self, pattern: str) -> str:
        """Convert normalized pattern back to human-readable form"""
        # Simplify placeholder names
        humanized = pattern.replace("{N}", "<number>")
        humanized = humanized.replace("{ID}", "<id>")
        humanized = humanized.replace("{NUM}", "<value>")
        
        # Truncate if too long
        if len(humanized) > 80:
            humanized = humanized[:77] + "..."
        
        return humanized
