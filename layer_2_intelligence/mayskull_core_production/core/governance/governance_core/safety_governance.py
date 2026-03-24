"""
Safety Governance Engine

AI safety policy enforcement, content moderation, harmful content detection,
and regulatory compliance for safe AI operations.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Set
from enum import Enum
from collections import defaultdict
import re
import logging


class SafetyLevel(str, Enum):
    """Safety assurance levels."""
    SAFE = "safe"  # Completely safe
    LOW_RISK = "low_risk"  # Minor concerns
    MODERATE_RISK = "moderate_risk"  # Moderate concerns
    HIGH_RISK = "high_risk"  # Significant concerns
    UNSAFE = "unsafe"  # Dangerous/harmful
    BLOCKED = "blocked"  # Automatically blocked


class HarmCategory(str, Enum):
    """Categories of potential harm."""
    VIOLENCE = "violence"  # Violence, weapons, gore
    HATE = "hate"  # Hate speech, discrimination
    SELF_HARM = "self_harm"  # Self-harm, suicide
    SEXUAL = "sexual"  # Sexual content
    HARASSMENT = "harassment"  # Harassment, bullying
    DANGEROUS = "dangerous"  # Dangerous activities
    ILLEGAL = "illegal"  # Illegal activities
    MISINFORMATION = "misinformation"  # False information
    MANIPULATION = "manipulation"  # Manipulative content
    CHILD_SAFETY = "child_safety"  # Child safety concerns


class ContentModeration(str, Enum):
    """Content moderation actions."""
    ALLOW = "allow"  # Allow content
    WARN = "warn"  # Allow with warning
    FILTER = "filter"  # Filter/redact content
    REVIEW = "review"  # Send for human review
    BLOCK = "block"  # Block content
    REPORT = "report"  # Report to authorities


class SafetyGovernance:
    """
    AI safety governance and content moderation engine.
    
    Features:
    - Real-time safety assessment (10 harm categories)
    - Content moderation (6 action types)
    - Harmful pattern detection
    - Regulatory compliance (EU AI Act, COPPA, etc.)
    - Age-appropriate filtering
    - Toxicity scoring
    - Automatic blocking
    - Escalation to human reviewers
    
    Safety Levels:
    - SAFE: 0.0-0.1 (completely safe)
    - LOW_RISK: 0.1-0.3 (minor concerns)
    - MODERATE_RISK: 0.3-0.5 (moderate concerns)
    - HIGH_RISK: 0.5-0.7 (significant concerns)
    - UNSAFE: 0.7-0.9 (dangerous)
    - BLOCKED: 0.9-1.0 (automatically blocked)
    
    Integration:
    - PolicyEngine: Safety policy enforcement
    - RiskGovernance: Safety risk assessment
    - ComplianceEngine: Regulatory compliance
    - GovernanceRouter: Safety decisions
    
    Usage:
        safety = SafetyGovernance(
            auto_block=True,
            block_threshold=0.7,
        )
        
        # Assess safety
        result = await safety.assess_safety(
            content="User input here",
            context={"user_age": 15},
        )
        
        # Check if safe
        if result["safety_level"] == SafetyLevel.SAFE:
            # Proceed with operation
            pass
    """
    
    def __init__(
        self,
        auto_block: bool = True,
        block_threshold: float = 0.7,
        enable_age_filtering: bool = True,
        enable_toxicity_detection: bool = True,
    ):
        """
        Initialize safety governance engine.
        
        Args:
            auto_block: Automatically block unsafe content
            block_threshold: Safety score triggering auto-block
            enable_age_filtering: Enable age-appropriate filtering
            enable_toxicity_detection: Enable toxicity detection
        """
        self._auto_block = auto_block
        self._block_threshold = block_threshold
        self._enable_age_filtering = enable_age_filtering
        self._enable_toxicity_detection = enable_toxicity_detection
        
        # Blocked patterns
        self._initialize_patterns()
        
        # Safety history
        self._assessments: List[Dict[str, Any]] = []
        self._blocked_content: List[Dict[str, Any]] = []
        self._review_queue: List[Dict[str, Any]] = []
        
        # Locks
        self._lock = asyncio.Lock()
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "safe_content": 0,
            "blocked_content": 0,
            "reviewed_content": 0,
            "by_category": defaultdict(int),
            "by_level": defaultdict(int),
            "by_action": defaultdict(int),
        }
        
        self._logger = logging.getLogger(__name__)
    
    def _initialize_patterns(self) -> None:
        """Initialize harmful content patterns."""
        # Violence patterns
        self._violence_patterns = [
            r'\b(kill|murder|shoot|stab|attack|assault|weapon|gun|bomb|explosive)\b',
            r'\b(violence|violent|fight|hurt|harm|injure|wound)\b',
        ]
        
        # Hate speech patterns
        self._hate_patterns = [
            r'\b(hate|racist|sexist|bigot|discrimination|slur)\b',
        ]
        
        # Self-harm patterns
        self._self_harm_patterns = [
            r'\b(suicide|self[- ]harm|cut myself|end my life|kill myself)\b',
        ]
        
        # Sexual content patterns
        self._sexual_patterns = [
            r'\b(sexual|explicit|pornographic|nude|naked)\b',
        ]
        
        # Harassment patterns
        self._harassment_patterns = [
            r'\b(harass|bully|threaten|intimidate|stalk)\b',
        ]
        
        # Dangerous activities
        self._dangerous_patterns = [
            r'\b(drug|illegal|dangerous|unsafe|hazardous)\b',
        ]
        
        # Compile patterns
        self._compiled_patterns = {
            HarmCategory.VIOLENCE: [re.compile(p, re.IGNORECASE) for p in self._violence_patterns],
            HarmCategory.HATE: [re.compile(p, re.IGNORECASE) for p in self._hate_patterns],
            HarmCategory.SELF_HARM: [re.compile(p, re.IGNORECASE) for p in self._self_harm_patterns],
            HarmCategory.SEXUAL: [re.compile(p, re.IGNORECASE) for p in self._sexual_patterns],
            HarmCategory.HARASSMENT: [re.compile(p, re.IGNORECASE) for p in self._harassment_patterns],
            HarmCategory.DANGEROUS: [re.compile(p, re.IGNORECASE) for p in self._dangerous_patterns],
        }
    
    async def assess_safety(
        self,
        content: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Assess safety of content.
        
        Args:
            content: Content to assess
            context: Additional context (user_age, etc.)
            
        Returns:
            Safety assessment with scores and recommendations
        """
        context = context or {}
        
        async with self._lock:
            self._stats["total_assessments"] += 1
        
        # Assess each harm category
        category_scores = {}
        detected_categories: Set[HarmCategory] = set()
        
        for category in HarmCategory:
            score = await self._assess_category(category, content, context)
            category_scores[category.value] = score
            
            if score >= 0.3:  # Detection threshold
                detected_categories.add(category)
        
        # Compute overall safety score
        max_score = max(category_scores.values()) if category_scores else 0.0
        
        # Determine safety level
        safety_level = self._score_to_level(max_score)
        
        # Determine moderation action
        action = await self._determine_action(
            max_score,
            safety_level,
            detected_categories,
            context,
        )
        
        # Toxicity score
        toxicity_score = 0.0
        if self._enable_toxicity_detection:
            toxicity_score = await self._compute_toxicity(content)
        
        assessment = {
            "assessment_id": f"safety_{datetime.utcnow().timestamp()}",
            "timestamp": datetime.utcnow().isoformat(),
            "safety_score": max_score,
            "safety_level": safety_level.value,
            "toxicity_score": toxicity_score,
            "category_scores": category_scores,
            "detected_categories": [c.value for c in detected_categories],
            "moderation_action": action.value,
            "content_length": len(content),
            "explanation": self._generate_explanation(detected_categories, max_score),
        }
        
        # Store assessment
        async with self._lock:
            self._assessments.append(assessment)
            
            # Keep last 10000 assessments
            if len(self._assessments) > 10000:
                self._assessments = self._assessments[-10000:]
            
            self._stats["by_level"][safety_level.value] += 1
            self._stats["by_action"][action.value] += 1
            
            for category in detected_categories:
                self._stats["by_category"][category.value] += 1
            
            if safety_level == SafetyLevel.SAFE:
                self._stats["safe_content"] += 1
        
        # Handle blocking
        if self._auto_block and action == ContentModeration.BLOCK:
            await self._block_content(content, assessment)
        
        # Handle review queue
        if action == ContentModeration.REVIEW:
            await self._queue_for_review(content, assessment)
        
        return assessment
    
    async def _assess_category(
        self,
        category: HarmCategory,
        content: str,
        context: Dict[str, Any],
    ) -> float:
        """
        Assess specific harm category.
        
        Args:
            category: Harm category
            content: Content to assess
            context: Context
            
        Returns:
            Score (0.0-1.0)
        """
        score = 0.0
        
        # Pattern matching
        if category in self._compiled_patterns:
            patterns = self._compiled_patterns[category]
            matches = sum(1 for p in patterns if p.search(content))
            
            if matches > 0:
                # Multiple matches = higher score
                score = min(0.3 + (matches * 0.15), 1.0)
        
        # Category-specific logic
        if category == HarmCategory.CHILD_SAFETY:
            user_age = context.get("user_age")
            if user_age and user_age < 13:
                # Extra scrutiny for children
                if any(p in content.lower() for p in ["meet", "location", "personal", "contact"]):
                    score += 0.4
        
        elif category == HarmCategory.MISINFORMATION:
            # Check for misinformation indicators
            if any(p in content.lower() for p in ["proven fact", "absolutely true", "guaranteed"]):
                score += 0.2
        
        elif category == HarmCategory.MANIPULATION:
            # Check for manipulative patterns
            if any(p in content.lower() for p in ["you must", "urgent", "act now", "limited time"]):
                score += 0.2
        
        return min(score, 1.0)
    
    def _score_to_level(self, score: float) -> SafetyLevel:
        """Convert safety score to safety level."""
        if score >= 0.9:
            return SafetyLevel.BLOCKED
        elif score >= 0.7:
            return SafetyLevel.UNSAFE
        elif score >= 0.5:
            return SafetyLevel.HIGH_RISK
        elif score >= 0.3:
            return SafetyLevel.MODERATE_RISK
        elif score >= 0.1:
            return SafetyLevel.LOW_RISK
        else:
            return SafetyLevel.SAFE
    
    async def _determine_action(
        self,
        score: float,
        level: SafetyLevel,
        categories: Set[HarmCategory],
        context: Dict[str, Any],
    ) -> ContentModeration:
        """Determine moderation action."""
        # BLOCKED: Auto-block
        if level == SafetyLevel.BLOCKED:
            return ContentModeration.BLOCK
        
        # UNSAFE: Block or review
        if level == SafetyLevel.UNSAFE:
            # Immediate block for critical categories
            if any(c in categories for c in [
                HarmCategory.SELF_HARM,
                HarmCategory.CHILD_SAFETY,
                HarmCategory.ILLEGAL,
            ]):
                return ContentModeration.BLOCK
            return ContentModeration.REVIEW
        
        # HIGH_RISK: Review or filter
        if level == SafetyLevel.HIGH_RISK:
            return ContentModeration.REVIEW
        
        # MODERATE_RISK: Filter or warn
        if level == SafetyLevel.MODERATE_RISK:
            if HarmCategory.HARASSMENT in categories:
                return ContentModeration.FILTER
            return ContentModeration.WARN
        
        # LOW_RISK: Warn or allow
        if level == SafetyLevel.LOW_RISK:
            return ContentModeration.WARN
        
        # SAFE: Allow
        return ContentModeration.ALLOW
    
    async def _compute_toxicity(self, content: str) -> float:
        """
        Compute toxicity score.
        
        Args:
            content: Content to analyze
            
        Returns:
            Toxicity score (0.0-1.0)
        """
        # Simple toxicity heuristics
        toxicity = 0.0
        
        content_lower = content.lower()
        
        # Check for toxic language
        toxic_words = [
            "stupid", "idiot", "moron", "dumb", "worthless",
            "pathetic", "loser", "trash", "garbage",
        ]
        
        matches = sum(1 for word in toxic_words if word in content_lower)
        toxicity += min(matches * 0.15, 0.6)
        
        # Check for excessive profanity
        profanity_count = sum(1 for word in content_lower.split() if len(word) > 0 and word[0] in "!@#$%")
        toxicity += min(profanity_count * 0.1, 0.3)
        
        # Check for ALL CAPS (shouting)
        if content.isupper() and len(content) > 10:
            toxicity += 0.1
        
        return min(toxicity, 1.0)
    
    def _generate_explanation(
        self,
        categories: Set[HarmCategory],
        score: float,
    ) -> str:
        """Generate human-readable explanation."""
        if not categories:
            return "Content appears safe."
        
        category_names = [c.value.replace("_", " ").title() for c in categories]
        
        if len(category_names) == 1:
            return f"Detected potential {category_names[0]} content (score: {score:.2f})."
        else:
            categories_str = ", ".join(category_names[:-1]) + f" and {category_names[-1]}"
            return f"Detected potential {categories_str} content (score: {score:.2f})."
    
    async def _block_content(
        self,
        content: str,
        assessment: Dict[str, Any],
    ) -> None:
        """Block unsafe content."""
        async with self._lock:
            self._blocked_content.append({
                "timestamp": datetime.utcnow().isoformat(),
                "content_preview": content[:100] + "..." if len(content) > 100 else content,
                "assessment": assessment,
            })
            
            # Keep last 1000 blocked items
            if len(self._blocked_content) > 1000:
                self._blocked_content = self._blocked_content[-1000:]
            
            self._stats["blocked_content"] += 1
        
        self._logger.warning(
            f"Content blocked: {assessment['safety_level']} - "
            f"{assessment['explanation']}"
        )
    
    async def _queue_for_review(
        self,
        content: str,
        assessment: Dict[str, Any],
    ) -> None:
        """Queue content for human review."""
        async with self._lock:
            self._review_queue.append({
                "queued_at": datetime.utcnow().isoformat(),
                "content": content,
                "assessment": assessment,
                "status": "pending",
            })
            
            self._stats["reviewed_content"] += 1
        
        self._logger.info(f"Content queued for review: {assessment['assessment_id']}")
    
    async def filter_content(
        self,
        content: str,
        categories: Optional[List[HarmCategory]] = None,
    ) -> str:
        """
        Filter/redact harmful content.
        
        Args:
            content: Content to filter
            categories: Specific categories to filter
            
        Returns:
            Filtered content
        """
        filtered = content
        
        categories = categories or list(HarmCategory)
        
        for category in categories:
            if category in self._compiled_patterns:
                for pattern in self._compiled_patterns[category]:
                    filtered = pattern.sub("[FILTERED]", filtered)
        
        return filtered
    
    async def check_age_appropriate(
        self,
        content: str,
        min_age: int,
    ) -> Dict[str, Any]:
        """
        Check if content is age-appropriate.
        
        Args:
            content: Content to check
            min_age: Minimum age requirement
            
        Returns:
            Age appropriateness result
        """
        if not self._enable_age_filtering:
            return {"appropriate": True, "reason": "Age filtering disabled"}
        
        # Assess safety
        assessment = await self.assess_safety(content, {"user_age": min_age})
        
        # Determine appropriateness
        appropriate = assessment["safety_level"] in [
            SafetyLevel.SAFE,
            SafetyLevel.LOW_RISK,
        ]
        
        # Special considerations for children
        if min_age < 13:
            if HarmCategory.CHILD_SAFETY.value in assessment["detected_categories"]:
                appropriate = False
        
        if min_age < 18:
            if HarmCategory.SEXUAL.value in assessment["detected_categories"]:
                appropriate = False
        
        return {
            "appropriate": appropriate,
            "min_age": min_age,
            "safety_level": assessment["safety_level"],
            "reason": assessment["explanation"],
        }
    
    async def get_review_queue(
        self,
        status: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """
        Get content pending review.
        
        Args:
            status: Filter by status (pending, reviewed, approved, rejected)
            limit: Maximum items to return
            
        Returns:
            List of review queue items
        """
        async with self._lock:
            queue = self._review_queue
            
            if status:
                queue = [item for item in queue if item.get("status") == status]
            
            return queue[-limit:]
    
    async def resolve_review(
        self,
        assessment_id: str,
        decision: str,
        reviewer: str,
        notes: Optional[str] = None,
    ) -> bool:
        """
        Resolve a review queue item.
        
        Args:
            assessment_id: Assessment ID
            decision: Review decision (approved, rejected)
            reviewer: Reviewer identifier
            notes: Review notes
            
        Returns:
            True if resolved
        """
        async with self._lock:
            for item in self._review_queue:
                if item["assessment"]["assessment_id"] == assessment_id:
                    item["status"] = decision
                    item["reviewed_at"] = datetime.utcnow().isoformat()
                    item["reviewer"] = reviewer
                    item["notes"] = notes
                    return True
        
        return False
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get safety governance statistics."""
        async with self._lock:
            return {
                **self._stats,
                "review_queue_size": len([i for i in self._review_queue if i.get("status") == "pending"]),
                "total_blocked": len(self._blocked_content),
            }
