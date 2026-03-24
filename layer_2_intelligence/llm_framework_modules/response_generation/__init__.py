"""
Response Generation Module

Provides intelligent answer synthesis from retrieved chunks:
- Answer generation from multiple sources
- Citation tracking and formatting
- Confidence scoring
- Answer quality validation
- Multi-turn conversation support
- Source attribution
- Answer refinement

Components:
- ResponseGenerator: Main orchestrator for answer generation
- CitationManager: Track and format citations
- ConfidenceScorer: Score answer confidence
- AnswerValidator: Validate answer quality
- SourceFusion: Combine information from multiple sources
- ConversationManager: Handle multi-turn conversations

Architecture:
    Retrieved Chunks → Source Fusion → Answer Generation
          ↓
    Citation Tracking → Confidence Scoring
          ↓
    Answer Validation → Final Response with Citations

Benefits:
- Accurate answers with proper attribution
- Confidence scores for reliability
- Quality validation prevents hallucination
- Multi-source synthesis
- Citation formatting (APA, MLA, numeric)
"""

from .core import (
    ResponseGenerator,
    GeneratedResponse,
    GenerationConfig,
    ResponseFormat,
    CitationStyle,
)

from .citation import (
    CitationManager,
    Citation,
    CitationType,
    SourceMetadata,
    CitationFormatter,
)

from .confidence import (
    ConfidenceScorer,
    ConfidenceScore,
    ConfidenceFactor,
    ScoreBreakdown,
)

from .validation import (
    AnswerValidator,
    ValidationResult,
    ValidationType,
    QualityIssue,
    IssueType,
)

from .fusion import (
    SourceFusion,
    FusedSource,
    FusionStrategy,
    SourceAgreement,
    ConflictResolution,
)

from .conversation import (
    ConversationManager,
    ConversationTurn,
    ConversationContext,
    ContextWindow,
)

__all__ = [
    # Core
    'ResponseGenerator',
    'GeneratedResponse',
    'GenerationConfig',
    'ResponseFormat',
    'CitationStyle',
    
    # Citation
    'CitationManager',
    'Citation',
    'CitationType',
    'SourceMetadata',
    'CitationFormatter',
    
    # Confidence
    'ConfidenceScorer',
    'ConfidenceScore',
    'ConfidenceFactor',
    'ScoreBreakdown',
    
    # Validation
    'AnswerValidator',
    'ValidationResult',
    'ValidationType',
    'QualityIssue',
    'IssueType',
    
    # Fusion
    'SourceFusion',
    'FusedSource',
    'FusionStrategy',
    'SourceAgreement',
    'ConflictResolution',
    
    # Conversation
    'ConversationManager',
    'ConversationTurn',
    'ConversationContext',
    'ContextWindow',
]
