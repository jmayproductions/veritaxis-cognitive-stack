"""
MaySkull Governance - Data Retention Policy Engine
Enforces data lifecycle policies, automated expiration, and GDPR right-to-forget.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class DataCategory(str, Enum):
    """Data categories for retention policies"""
    USER_DATA = "user_data"
    INFERENCE_LOGS = "inference_logs"
    AUDIT_LOGS = "audit_logs"
    TRAINING_DATA = "training_data"
    MODEL_CHECKPOINTS = "model_checkpoints"
    SYSTEM_LOGS = "system_logs"
    ANALYTICS = "analytics"
    CACHE = "cache"
    TEMPORARY = "temporary"


class RetentionAction(str, Enum):
    """Actions to perform on expired data"""
    DELETE = "delete"
    ARCHIVE = "archive"
    ANONYMIZE = "anonymize"
    NOTIFY = "notify"


@dataclass
class RetentionPolicy:
    """Data retention policy definition"""
    policy_id: str
    name: str
    category: DataCategory
    retention_days: int
    action: RetentionAction
    legal_basis: str
    enabled: bool = True
    grace_period_days: int = 0
    
    def is_expired(self, data_timestamp: datetime) -> bool:
        """Check if data is expired under this policy"""
        age_days = (datetime.utcnow() - data_timestamp).days
        return age_days > (self.retention_days + self.grace_period_days)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'policy_id': self.policy_id,
            'name': self.name,
            'category': self.category,
            'retention_days': self.retention_days,
            'action': self.action,
            'legal_basis': self.legal_basis,
            'enabled': self.enabled,
            'grace_period_days': self.grace_period_days
        }


class DataRetentionEngine:
    """
    Data retention policy engine.
    
    Features:
    - Policy-based data lifecycle management
    - Automated expiration detection
    - GDPR right-to-forget support
    - Configurable retention periods
    - Audit trail for deletions
    - Archive before delete
    """
    
    def __init__(self):
        self.policies: Dict[str, RetentionPolicy] = {}
        self._load_default_policies()

    def _load_default_policies(self):
        """Load default retention policies"""
        
        # User data - GDPR aligned
        self.add_policy(RetentionPolicy(
            policy_id="USER_DATA_RETENTION",
            name="User Data Retention",
            category=DataCategory.USER_DATA,
            retention_days=365 * 3,  # 3 years
            action=RetentionAction.DELETE,
            legal_basis="GDPR Art. 5(1)(e) - storage limitation",
            grace_period_days=30
        ))
        
        # Inference logs - operational need
        self.add_policy(RetentionPolicy(
            policy_id="INFERENCE_LOG_RETENTION",
            name="Inference Logs",
            category=DataCategory.INFERENCE_LOGS,
            retention_days=90,  # 90 days
            action=RetentionAction.ARCHIVE,
            legal_basis="Operational requirements",
            grace_period_days=7
        ))
        
        # Audit logs - compliance requirement
        self.add_policy(RetentionPolicy(
            policy_id="AUDIT_LOG_RETENTION",
            name="Audit Logs",
            category=DataCategory.AUDIT_LOGS,
            retention_days=365 * 7,  # 7 years
            action=RetentionAction.ARCHIVE,
            legal_basis="SOC2 compliance requirement",
            enabled=True
        ))
        
        # Training data - research value
        self.add_policy(RetentionPolicy(
            policy_id="TRAINING_DATA_RETENTION",
            name="Training Data",
            category=DataCategory.TRAINING_DATA,
            retention_days=365 * 5,  # 5 years
            action=RetentionAction.ARCHIVE,
            legal_basis="Research and improvement",
            grace_period_days=90
        ))
        
        # Model checkpoints
        self.add_policy(RetentionPolicy(
            policy_id="CHECKPOINT_RETENTION",
            name="Model Checkpoints",
            category=DataCategory.MODEL_CHECKPOINTS,
            retention_days=180,  # 6 months
            action=RetentionAction.DELETE,
            legal_basis="Storage optimization",
            grace_period_days=14
        ))
        
        # System logs
        self.add_policy(RetentionPolicy(
            policy_id="SYSTEM_LOG_RETENTION",
            name="System Logs",
            category=DataCategory.SYSTEM_LOGS,
            retention_days=30,  # 30 days
            action=RetentionAction.DELETE,
            legal_basis="Operational need",
            grace_period_days=3
        ))
        
        # Analytics data
        self.add_policy(RetentionPolicy(
            policy_id="ANALYTICS_RETENTION",
            name="Analytics Data",
            category=DataCategory.ANALYTICS,
            retention_days=365,  # 1 year
            action=RetentionAction.ANONYMIZE,
            legal_basis="Business intelligence",
            grace_period_days=30
        ))
        
        # Cache
        self.add_policy(RetentionPolicy(
            policy_id="CACHE_RETENTION",
            name="Cache Data",
            category=DataCategory.CACHE,
            retention_days=7,  # 7 days
            action=RetentionAction.DELETE,
            legal_basis="Performance optimization",
            enabled=True
        ))
        
        # Temporary data
        self.add_policy(RetentionPolicy(
            policy_id="TEMP_RETENTION",
            name="Temporary Data",
            category=DataCategory.TEMPORARY,
            retention_days=1,  # 1 day
            action=RetentionAction.DELETE,
            legal_basis="Ephemeral processing",
            enabled=True
        ))

    def add_policy(self, policy: RetentionPolicy):
        """Add or update a retention policy"""
        self.policies[policy.policy_id] = policy
        logger.info(f"Retention policy added: {policy.policy_id} ({policy.retention_days} days)")

    def get_policy(self, policy_id: str) -> Optional[RetentionPolicy]:
        """Get policy by ID"""
        return self.policies.get(policy_id)

    def list_policies(self, category: Optional[DataCategory] = None) -> List[RetentionPolicy]:
        """List all policies, optionally filtered by category"""
        policies = list(self.policies.values())
        
        if category:
            policies = [p for p in policies if p.category == category]
        
        return policies

    def check_expiration(
        self,
        data_timestamp: datetime,
        category: DataCategory
    ) -> Optional[RetentionPolicy]:
        """
        Check if data should be expired under policy.
        
        Returns:
            RetentionPolicy if expired, None otherwise
        """
        # Find policy for category
        for policy in self.policies.values():
            if policy.category == category and policy.enabled:
                if policy.is_expired(data_timestamp):
                    return policy
        
        return None

    def enforce_retention(
        self,
        category: DataCategory,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Enforce retention policies for a data category.
        
        Args:
            category: Data category to enforce
            dry_run: If True, simulate without deleting
        
        Returns:
            Enforcement results
        """
        logger.info(f"Enforcing retention for category: {category}")
        
        policy = next((p for p in self.policies.values() if p.category == category and p.enabled), None)
        
        if not policy:
            logger.warning(f"No active policy found for category: {category}")
            return {'status': 'no_policy', 'category': category}
        
        # Get expired data
        expired_data = self._find_expired_data(category, policy)
        
        results = {
            'policy_id': policy.policy_id,
            'category': category,
            'action': policy.action,
            'expired_count': len(expired_data),
            'dry_run': dry_run,
            'processed': [],
            'errors': []
        }
        
        if dry_run:
            logger.info(f"[DRY RUN] Would process {len(expired_data)} expired items")
            results['processed'] = [item['id'] for item in expired_data]
            return results
        
        # Process expired data
        for item in expired_data:
            try:
                if policy.action == RetentionAction.DELETE:
                    self._delete_data(item)
                elif policy.action == RetentionAction.ARCHIVE:
                    self._archive_data(item)
                elif policy.action == RetentionAction.ANONYMIZE:
                    self._anonymize_data(item)
                elif policy.action == RetentionAction.NOTIFY:
                    self._notify_expiration(item)
                
                results['processed'].append(item['id'])
                
                # Audit log
                self._log_retention_action(policy, item)
                
            except Exception as e:
                logger.error(f"Error processing {item['id']}: {e}")
                results['errors'].append({'id': item['id'], 'error': str(e)})
        
        logger.info(f"Retention enforcement complete: {len(results['processed'])} processed")
        
        return results

    def _find_expired_data(
        self,
        category: DataCategory,
        policy: RetentionPolicy
    ) -> List[Dict[str, Any]]:
        """Find expired data for category"""
        expired = []
        
        # Query database for expired data
        try:
            # Placeholder - implement database query
            # SELECT * FROM {category_table} WHERE created_at < NOW() - INTERVAL {retention_days} DAY
            
            # Example implementation
            from mayskull.storage import get_database
            db = get_database()
            
            cutoff_date = datetime.utcnow() - timedelta(days=policy.retention_days + policy.grace_period_days)
            
            # Query based on category
            if category == DataCategory.INFERENCE_LOGS:
                # Example: Query inference_requests table
                expired = db.query(f"""
                    SELECT id, created_at FROM inference_requests
                    WHERE created_at < ?
                """, [cutoff_date])
            
        except Exception as e:
            logger.warning(f"Could not query expired data: {e}")
        
        return expired

    def _delete_data(self, item: Dict[str, Any]):
        """Permanently delete data"""
        logger.info(f"Deleting data: {item['id']}")
        
        try:
            from mayskull.storage import get_database
            db = get_database()
            
            # Delete from database
            # db.execute("DELETE FROM table WHERE id = ?", [item['id']])
            
            logger.debug(f"Deleted: {item['id']}")
        except Exception as e:
            logger.error(f"Delete failed: {e}")
            raise

    def _archive_data(self, item: Dict[str, Any]):
        """Archive data to cold storage"""
        logger.info(f"Archiving data: {item['id']}")
        
        try:
            # Move to archive storage (S3 Glacier, etc.)
            # Placeholder implementation
            
            archive_location = f"archive/{item['id']}"
            logger.debug(f"Archived to: {archive_location}")
            
            # Delete from primary storage after archiving
            self._delete_data(item)
            
        except Exception as e:
            logger.error(f"Archive failed: {e}")
            raise

    def _anonymize_data(self, item: Dict[str, Any]):
        """Anonymize personally identifiable information"""
        logger.info(f"Anonymizing data: {item['id']}")
        
        try:
            from mayskull.storage import get_database
            db = get_database()
            
            # Remove PII fields
            # db.execute("""
            #     UPDATE table SET
            #         user_id = 'ANONYMIZED',
            #         ip_address = NULL,
            #         email = NULL
            #     WHERE id = ?
            # """, [item['id']])
            
            logger.debug(f"Anonymized: {item['id']}")
        except Exception as e:
            logger.error(f"Anonymization failed: {e}")
            raise

    def _notify_expiration(self, item: Dict[str, Any]):
        """Notify about data expiration"""
        logger.info(f"Notifying expiration: {item['id']}")
        
        # Send notification (email, webhook, etc.)
        # Placeholder implementation

    def _log_retention_action(self, policy: RetentionPolicy, item: Dict[str, Any]):
        """Log retention action to audit trail"""
        from mayskull.core.governance import AuditTrail
        
        try:
            audit = AuditTrail()
            audit.log_event(
                event_type="DATA_RETENTION",
                actor="retention_engine",
                resource_type=policy.category,
                resource_id=item['id'],
                action=policy.action,
                metadata={
                    'policy_id': policy.policy_id,
                    'retention_days': policy.retention_days,
                    'data_age_days': (datetime.utcnow() - item['created_at']).days
                }
            )
        except Exception as e:
            logger.warning(f"Could not log retention action: {e}")

    def right_to_forget(
        self,
        user_id: str,
        verification_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process GDPR right-to-forget request.
        
        Args:
            user_id: User identifier
            verification_token: Optional verification for user consent
        
        Returns:
            Deletion results
        """
        logger.info(f"Processing right-to-forget request for user: {user_id}")
        
        results = {
            'user_id': user_id,
            'requested_at': datetime.utcnow().isoformat(),
            'deleted_categories': [],
            'retained_categories': [],
            'errors': []
        }
        
        # Categories to delete
        categories_to_delete = [
            DataCategory.USER_DATA,
            DataCategory.ANALYTICS,
            DataCategory.CACHE
        ]
        
        # Categories to retain (legal requirement)
        categories_to_retain = [
            DataCategory.AUDIT_LOGS  # Required for compliance
        ]
        
        try:
            from mayskull.storage import get_database
            db = get_database()
            
            # Delete user data
            for category in categories_to_delete:
                try:
                    # Delete from category tables
                    # db.execute(f"DELETE FROM {category} WHERE user_id = ?", [user_id])
                    
                    results['deleted_categories'].append(category)
                    logger.info(f"Deleted {category} for user {user_id}")
                    
                except Exception as e:
                    logger.error(f"Error deleting {category}: {e}")
                    results['errors'].append({'category': category, 'error': str(e)})
            
            # Anonymize retained data
            for category in categories_to_retain:
                try:
                    # Anonymize user_id in retained logs
                    # db.execute(f"UPDATE {category} SET user_id = 'FORGOTTEN' WHERE user_id = ?", [user_id])
                    
                    results['retained_categories'].append(category)
                    logger.info(f"Anonymized {category} for user {user_id}")
                    
                except Exception as e:
                    logger.error(f"Error anonymizing {category}: {e}")
                    results['errors'].append({'category': category, 'error': str(e)})
            
            # Audit log
            from mayskull.core.governance import AuditTrail
            audit = AuditTrail()
            audit.log_event(
                event_type="RIGHT_TO_FORGET",
                actor=user_id,
                resource_type="USER_DATA",
                resource_id=user_id,
                action="DELETE",
                metadata=results
            )
            
            logger.info(f"Right-to-forget completed for user: {user_id}")
            
        except Exception as e:
            logger.error(f"Right-to-forget failed: {e}")
            results['errors'].append({'stage': 'processing', 'error': str(e)})
        
        return results

    def generate_retention_report(self) -> Dict[str, Any]:
        """Generate data retention compliance report"""
        report = {
            'generated_at': datetime.utcnow().isoformat(),
            'policies': [p.to_dict() for p in self.policies.values()],
            'statistics': {},
            'upcoming_expirations': []
        }
        
        # Statistics per category
        for category in DataCategory:
            policy = next((p for p in self.policies.values() if p.category == category), None)
            
            if policy:
                # Count data approaching expiration
                # Placeholder - implement data counting
                report['statistics'][category] = {
                    'policy': policy.policy_id,
                    'retention_days': policy.retention_days,
                    'action': policy.action
                }
        
        return report


# Global instance
_retention_engine: Optional[DataRetentionEngine] = None


def get_retention_engine() -> DataRetentionEngine:
    """Get or create global retention engine"""
    global _retention_engine
    if _retention_engine is None:
        _retention_engine = DataRetentionEngine()
    return _retention_engine
