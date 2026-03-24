"""
Meta Framework - System Readiness Audit

A brutally honest framework that scores systems on:
- Architecture clarity
- Failure handling
- Extendability
- Risk exposure

Outputs:
- Red/yellow/green reports
- Concrete next steps
- Honest "you're not ready to scale yet" assessments

This positions you as the adult in the room.

Usage:
    from meta_framework import SystemAuditor, AuditConfig
    
    auditor = SystemAuditor(AuditConfig())
    report = auditor.audit_system("/path/to/project")
    print(report.to_markdown())
"""

__version__ = "1.0.0"
__author__ = "System Architecture Team"

from meta_framework.auditor import SystemAuditor
from meta_framework.config import AuditConfig
from meta_framework.models import (
    AuditReport,
    AuditScore,
    ReadinessLevel,
    AuditCategory,
)
from meta_framework.exporter import ReportExporter, DashboardGenerator
from meta_framework.logging_config import LogConfig, get_logger
from meta_framework.exceptions import (
    MetaFrameworkException,
    ConfigurationError,
    ProjectNotFoundError,
    AuditError,
    ValidationError,
    ExportError,
    InvalidInputError,
    handle_audit_error,
)

__all__ = [
    "SystemAuditor",
    "AuditConfig",
    "AuditReport",
    "AuditScore",
    "ReadinessLevel",
    "AuditCategory",
    "ReportExporter",
    "DashboardGenerator",
    "LogConfig",
    "get_logger",
    "MetaFrameworkException",
    "ConfigurationError",
    "ProjectNotFoundError",
    "AuditError",
    "ValidationError",
    "ExportError",
    "InvalidInputError",
    "handle_audit_error",
]

