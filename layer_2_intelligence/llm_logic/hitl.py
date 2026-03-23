"""
Human-in-the-Loop (HITL) Module - User feedback and continuous improvement

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Suggestion + validation + collection pattern
- Implicit feedback (accept/reject/modify actions)
- Explicit feedback (thumbs up/down, ratings)
- Natural feedback loops for model improvement
- UX patterns: coding assistants, Midjourney, chatbots
- User control and transparency

Key insights:
- Best pattern: LLM suggests → User validates → System collects feedback
- Three signal strengths: Strong positive (accept), Positive (modify), Negative (reject)
- Implicit feedback > explicit (less friction, more natural)
- Coding assistants: accept (strong +), tweak (+), ignore (-)
- Midjourney: upscale/download (strong +), vary (+), regenerate (-)
- Chatbots: thumbs up (+), thumbs down (-), regenerate (strong -)
- Good suggestions → positive labels, bad → negative then positive
"""

import json
import hashlib
from typing import Dict, List, Any, Optional, Callable, Tuple
from datetime import datetime
from collections import defaultdict
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}


class FeedbackType(Enum):
    """Types of user feedback"""
    STRONG_POSITIVE = "strong_positive"  # Accept as-is (e.g., code accepted, image downloaded)
    POSITIVE = "positive"  # Accept with modifications (e.g., code tweaked)
    NEUTRAL = "neutral"  # No action taken
    NEGATIVE = "negative"  # Reject/ignore (e.g., code ignored, thumbs down)
    STRONG_NEGATIVE = "strong_negative"  # Reject and regenerate


class FeedbackMode(Enum):
    """Feedback collection modes"""
    IMPLICIT = "implicit"  # Inferred from user actions
    EXPLICIT = "explicit"  # Directly requested from user


class HITLModule(BaseModule):
    """
    Human-in-the-Loop module for feedback collection and model improvement
    
    Implements suggestion → validation → collection pattern
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Feedback storage
        self._feedback_history = []
        self._suggestion_outcomes = defaultdict(lambda: defaultdict(int))  # task -> feedback_type -> count
        
        # Configuration
        self.enable_implicit_feedback = self.config.get('enable_implicit_feedback', True)
        self.enable_explicit_feedback = self.config.get('enable_explicit_feedback', True)
        self.min_confidence_for_auto_apply = self.config.get('min_confidence_for_auto_apply', 0.95)
        
        # Callbacks for model improvement
        self.improvement_callbacks = []
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for HITL results"""
        return {
            "type": "object",
            "properties": {
                "suggestion_id": {"type": "string"},
                "suggestion": {"type": "object"},
                "requires_validation": {"type": "boolean"},
                "feedback_collected": {"type": "boolean"},
                "feedback_type": {"type": "string"},
                "improvement_triggered": {"type": "boolean"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute HITL operation (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            HITL result
        """
        command = input_data.get('command', 'create_suggestion')
        
        if command == 'create_suggestion':
            return self.create_suggestion(
                input_data.get('content', {}),
                input_data.get('task', 'general'),
                input_data.get('confidence', 0.8)
            )
        elif command == 'record_feedback':
            return self.record_implicit_feedback(
                input_data.get('suggestion_id', ''),
                input_data.get('action', ''),
                input_data.get('modified_content', None)
            )
        elif command == 'get_stats':
            return self.get_feedback_stats()
        else:
            return {'error': f'Unknown command: {command}'}
    
    def create_suggestion(self, 
                         content: Dict[str, Any],
                         task: str = "general",
                         confidence: float = 0.8) -> Dict[str, Any]:
        """
        Create LLM suggestion for user validation
        
        Pattern: LLM suggests upfront → User validates/edits → Natural feedback loop
        
        Benefits:
        - Reduces cognitive load (user doesn't need to learn taxonomy)
        - User has final control (transparency)
        - Creates natural feedback loop
        
        Args:
            content: Suggestion content (category, code, summary, etc.)
            task: Task type (categorization, code_completion, summarization, etc.)
            confidence: Model confidence (0.0-1.0)
        
        Returns:
            Suggestion with ID and validation requirement
        """
        # Generate suggestion ID
        timestamp = datetime.now().isoformat()
        suggestion_id = hashlib.md5(f"{timestamp}{json.dumps(content)}".encode()).hexdigest()[:16]
        
        # Determine if auto-apply or requires validation
        requires_validation = confidence < self.min_confidence_for_auto_apply
        
        suggestion = {
            'suggestion_id': suggestion_id,
            'task': task,
            'content': content,
            'confidence': confidence,
            'requires_validation': requires_validation,
            'created_at': timestamp,
            'status': 'pending'
        }
        
        return suggestion
    
    def record_implicit_feedback(self,
                                 suggestion_id: str,
                                 action: str,
                                 modified_content: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Record implicit feedback from user actions
        
        Implicit feedback patterns:
        
        Coding assistants:
        - accept: Strong positive (user accepted suggestion as-is)
        - accept_and_modify: Positive (user tweaked suggestion)
        - ignore: Negative (user didn't use suggestion)
        
        Midjourney:
        - upscale_download: Strong positive
        - vary: Positive
        - regenerate: Negative
        
        Chatbots:
        - thumbs_up: Positive
        - thumbs_down: Negative
        - regenerate: Strong negative
        
        Args:
            suggestion_id: ID of suggestion
            action: User action (accept, modify, ignore, regenerate, etc.)
            modified_content: If modified, the corrected version
        
        Returns:
            Feedback record
        """
        # Map actions to feedback types
        action_to_feedback = {
            'accept': FeedbackType.STRONG_POSITIVE,
            'upscale': FeedbackType.STRONG_POSITIVE,
            'download': FeedbackType.STRONG_POSITIVE,
            'accept_and_modify': FeedbackType.POSITIVE,
            'modify': FeedbackType.POSITIVE,
            'tweak': FeedbackType.POSITIVE,
            'vary': FeedbackType.POSITIVE,
            'thumbs_up': FeedbackType.POSITIVE,
            'ignore': FeedbackType.NEGATIVE,
            'reject': FeedbackType.NEGATIVE,
            'thumbs_down': FeedbackType.NEGATIVE,
            'regenerate': FeedbackType.STRONG_NEGATIVE
        }
        
        feedback_type = action_to_feedback.get(action.lower(), FeedbackType.NEUTRAL)
        
        feedback_record = {
            'suggestion_id': suggestion_id,
            'feedback_type': feedback_type.value,
            'feedback_mode': FeedbackMode.IMPLICIT.value,
            'action': action,
            'modified_content': modified_content,
            'timestamp': datetime.now().isoformat()
        }
        
        # Store feedback
        self._feedback_history.append(feedback_record)
        
        # Update statistics
        # Find original suggestion to get task
        task = 'unknown'
        for fb in reversed(self._feedback_history):
            if fb.get('suggestion_id') == suggestion_id and 'task' in fb:
                task = fb['task']
                break
        
        self._suggestion_outcomes[task][feedback_type.value] += 1
        
        # Trigger improvement if we have negative feedback with correction
        improvement_triggered = False
        if modified_content and feedback_type in [FeedbackType.POSITIVE, FeedbackType.STRONG_NEGATIVE]:
            improvement_triggered = self._trigger_improvement(suggestion_id, modified_content, task)
        
        return {
            'recorded': True,
            'feedback_type': feedback_type.value,
            'improvement_triggered': improvement_triggered
        }
    
    def record_explicit_feedback(self,
                                suggestion_id: str,
                                rating: int,
                                feedback_text: Optional[str] = None,
                                categories: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Record explicit feedback from user
        
        Pattern: Thumbs up/down, star ratings, text feedback
        Less natural than implicit but provides richer information
        
        Args:
            suggestion_id: ID of suggestion
            rating: Numeric rating (1-5 scale)
            feedback_text: Optional text feedback
            categories: Optional feedback categories (helpful, accurate, etc.)
        
        Returns:
            Feedback record
        """
        # Map rating to feedback type
        if rating >= 4:
            feedback_type = FeedbackType.STRONG_POSITIVE
        elif rating == 3:
            feedback_type = FeedbackType.POSITIVE
        elif rating == 2:
            feedback_type = FeedbackType.NEGATIVE
        else:
            feedback_type = FeedbackType.STRONG_NEGATIVE
        
        feedback_record = {
            'suggestion_id': suggestion_id,
            'feedback_type': feedback_type.value,
            'feedback_mode': FeedbackMode.EXPLICIT.value,
            'rating': rating,
            'feedback_text': feedback_text,
            'categories': categories or [],
            'timestamp': datetime.now().isoformat()
        }
        
        self._feedback_history.append(feedback_record)
        
        return {
            'recorded': True,
            'feedback_type': feedback_type.value
        }
    
    def _trigger_improvement(self, 
                           suggestion_id: str, 
                           corrected_content: Dict[str, Any],
                           task: str) -> bool:
        """
        Trigger model improvement from feedback
        
        Pattern: Data flywheel
        1. Good suggestions → accepted (positive labels)
        2. Bad suggestions → corrected (negative then positive labels)
        3. Use feedback to improve model
        
        Args:
            suggestion_id: ID of suggestion
            corrected_content: User's correction
            task: Task type
        
        Returns:
            Whether improvement was triggered
        """
        improvement_data = {
            'suggestion_id': suggestion_id,
            'task': task,
            'corrected_content': corrected_content,
            'timestamp': datetime.now().isoformat()
        }
        
        # Call registered callbacks
        for callback in self.improvement_callbacks:
            try:
                callback(improvement_data)
            except Exception as e:
                print(f"Improvement callback error: {e}")
        
        return len(self.improvement_callbacks) > 0
    
    def register_improvement_callback(self, callback: Callable):
        """
        Register callback for model improvement
        
        Callback receives: {'suggestion_id', 'task', 'corrected_content', 'timestamp'}
        
        Use to:
        - Fine-tune models
        - Update prompts
        - Retrain classifiers
        """
        self.improvement_callbacks.append(callback)
    
    def get_feedback_stats(self, task: Optional[str] = None) -> Dict[str, Any]:
        """
        Get feedback statistics
        
        Args:
            task: Optional task filter
        
        Returns:
            Feedback statistics
        """
        if task:
            outcomes = self._suggestion_outcomes[task]
            total = sum(outcomes.values())
        else:
            # Aggregate all tasks
            outcomes = defaultdict(int)
            total = 0
            for task_outcomes in self._suggestion_outcomes.values():
                for feedback_type, count in task_outcomes.items():
                    outcomes[feedback_type] += count
                    total += count
        
        # Calculate percentages
        percentages = {}
        if total > 0:
            for feedback_type, count in outcomes.items():
                percentages[feedback_type] = round((count / total) * 100, 1)
        
        # Calculate acceptance rate (strong positive + positive)
        acceptance_rate = 0
        if total > 0:
            accepted = (
                outcomes.get(FeedbackType.STRONG_POSITIVE.value, 0) +
                outcomes.get(FeedbackType.POSITIVE.value, 0)
            )
            acceptance_rate = round((accepted / total) * 100, 1)
        
        return {
            'task': task or 'all',
            'total_feedback': total,
            'outcomes': dict(outcomes),
            'percentages': percentages,
            'acceptance_rate': acceptance_rate,
            'rejection_rate': percentages.get(FeedbackType.NEGATIVE.value, 0) + 
                             percentages.get(FeedbackType.STRONG_NEGATIVE.value, 0)
        }
    
    def get_improvement_opportunities(self, min_count: int = 5) -> List[Dict[str, Any]]:
        """
        Identify improvement opportunities from feedback
        
        Args:
            min_count: Minimum feedback count to consider
        
        Returns:
            List of improvement opportunities
        """
        opportunities = []
        
        for task, outcomes in self._suggestion_outcomes.items():
            total = sum(outcomes.values())
            
            if total < min_count:
                continue
            
            # Calculate negative feedback rate
            negative = (
                outcomes.get(FeedbackType.NEGATIVE.value, 0) +
                outcomes.get(FeedbackType.STRONG_NEGATIVE.value, 0)
            )
            negative_rate = (negative / total) * 100
            
            # High negative feedback = improvement opportunity
            if negative_rate > 20:  # >20% negative
                opportunities.append({
                    'task': task,
                    'total_feedback': total,
                    'negative_rate': round(negative_rate, 1),
                    'priority': 'high' if negative_rate > 40 else 'medium',
                    'recommendation': f'Review {task} suggestions - {negative_rate:.0f}% rejection rate'
                })
        
        # Sort by negative rate (worst first)
        opportunities.sort(key=lambda x: x['negative_rate'], reverse=True)
        
        return opportunities
    
    def create_coding_assistant_ui(self, suggestion: str, confidence: float) -> Dict[str, Any]:
        """
        Create coding assistant UI pattern
        
        Pattern: Show suggestion inline, allow accept/modify/ignore
        
        Returns:
            UI configuration for coding assistant
        """
        return {
            'pattern': 'coding_assistant',
            'suggestion': suggestion,
            'confidence': confidence,
            'actions': [
                {
                    'action': 'accept',
                    'label': 'Accept',
                    'shortcut': 'Tab',
                    'feedback_type': FeedbackType.STRONG_POSITIVE.value
                },
                {
                    'action': 'accept_and_modify',
                    'label': 'Accept and Edit',
                    'shortcut': 'Ctrl+Tab',
                    'feedback_type': FeedbackType.POSITIVE.value
                },
                {
                    'action': 'ignore',
                    'label': 'Ignore',
                    'shortcut': 'Esc',
                    'feedback_type': FeedbackType.NEGATIVE.value
                }
            ],
            'implicit_tracking': True
        }
    
    def create_chatbot_ui(self, response: str) -> Dict[str, Any]:
        """
        Create chatbot UI pattern
        
        Pattern: Show response with thumbs up/down, regenerate option
        
        Returns:
            UI configuration for chatbot
        """
        return {
            'pattern': 'chatbot',
            'response': response,
            'actions': [
                {
                    'action': 'thumbs_up',
                    'label': '👍',
                    'feedback_type': FeedbackType.POSITIVE.value
                },
                {
                    'action': 'thumbs_down',
                    'label': '👎',
                    'feedback_type': FeedbackType.NEGATIVE.value
                },
                {
                    'action': 'regenerate',
                    'label': '🔄 Regenerate',
                    'feedback_type': FeedbackType.STRONG_NEGATIVE.value
                }
            ],
            'explicit_tracking': True
        }
    
    def create_image_generation_ui(self, images: List[str]) -> Dict[str, Any]:
        """
        Create image generation UI pattern (like Midjourney)
        
        Pattern: Show options to upscale, vary, or regenerate
        
        Returns:
            UI configuration for image generation
        """
        return {
            'pattern': 'image_generation',
            'images': images,
            'actions': [
                {
                    'action': 'upscale',
                    'label': 'Upscale & Download',
                    'feedback_type': FeedbackType.STRONG_POSITIVE.value
                },
                {
                    'action': 'vary',
                    'label': 'Create Variation',
                    'feedback_type': FeedbackType.POSITIVE.value
                },
                {
                    'action': 'regenerate',
                    'label': 'Generate New',
                    'feedback_type': FeedbackType.NEGATIVE.value
                }
            ],
            'implicit_tracking': True
        }
    
    def analyze_feedback_trends(self, days: int = 7) -> Dict[str, Any]:
        """
        Analyze feedback trends over time
        
        Args:
            days: Number of days to analyze
        
        Returns:
            Trend analysis
        """
        from datetime import timedelta
        
        cutoff = datetime.now() - timedelta(days=days)
        recent_feedback = [
            fb for fb in self._feedback_history
            if datetime.fromisoformat(fb['timestamp']) > cutoff
        ]
        
        if not recent_feedback:
            return {'error': 'No recent feedback'}
        
        # Group by day
        daily_feedback = defaultdict(lambda: defaultdict(int))
        for fb in recent_feedback:
            day = fb['timestamp'][:10]  # YYYY-MM-DD
            daily_feedback[day][fb['feedback_type']] += 1
        
        # Calculate daily acceptance rates
        daily_rates = {}
        for day, outcomes in daily_feedback.items():
            total = sum(outcomes.values())
            accepted = (
                outcomes.get(FeedbackType.STRONG_POSITIVE.value, 0) +
                outcomes.get(FeedbackType.POSITIVE.value, 0)
            )
            daily_rates[day] = round((accepted / total) * 100, 1) if total > 0 else 0
        
        # Calculate trend (improving or declining)
        rates = list(daily_rates.values())
        if len(rates) >= 2:
            recent_avg = sum(rates[-3:]) / min(3, len(rates))
            older_avg = sum(rates[:3]) / min(3, len(rates))
            trend = 'improving' if recent_avg > older_avg else 'declining'
            change = round(recent_avg - older_avg, 1)
        else:
            trend = 'insufficient_data'
            change = 0
        
        return {
            'days_analyzed': days,
            'total_feedback': len(recent_feedback),
            'daily_rates': daily_rates,
            'trend': trend,
            'change_pct': change,
            'current_rate': rates[-1] if rates else 0
        }
