"""
YES_CHEF Engine - Palate Calibration
Handles user taste profiling through forced-choice questions.
"""

from typing import List, Optional, Dict
from datetime import datetime
import uuid
from core.schemas.taste import (
    TasteAxis,
    TasteAxisValue,
    ToleranceBand,
    TasteVector,
    CalibrationQuestion,
    CalibrationResponse,
    PalateProfile,
    PreferenceEvent
)
from core.schemas.canon import CuisineAnchor


# Calibration questions database
CALIBRATION_QUESTIONS: List[CalibrationQuestion] = [
    # Acid questions
    CalibrationQuestion(
        question_id="acid_01",
        prompt="When eating a salad, how do you prefer the dressing?",
        question_type="forced_choice",
        options=[
            "Bright and tangy",
            "Balanced with some tang",
            "Mild and creamy",
            "No vinegar taste at all"
        ],
        target_axis=TasteAxis.ACID,
        scoring_map={
            "Bright and tangy": 9,
            "Balanced with some tang": 6,
            "Mild and creamy": 3,
            "No vinegar taste at all": 1
        }
    ),
    
    # Heat questions
    CalibrationQuestion(
        question_id="heat_01",
        prompt="How spicy do you like your food?",
        question_type="forced_choice",
        options=[
            "Extra hot, bring the burn",
            "Spicy but not overwhelming",
            "Mild warmth",
            "No heat at all"
        ],
        target_axis=TasteAxis.HEAT,
        scoring_map={
            "Extra hot, bring the burn": 10,
            "Spicy but not overwhelming": 7,
            "Mild warmth": 4,
            "No heat at all": 0
        }
    ),
    
    # Sweet questions
    CalibrationQuestion(
        question_id="sweet_01",
        prompt="When it comes to savory dishes with a hint of sweetness:",
        question_type="forced_choice",
        options=[
            "I love a sweet contrast",
            "A subtle touch is nice",
            "Barely noticeable is best",
            "Keep sweetness out of savory food"
        ],
        target_axis=TasteAxis.SWEET,
        scoring_map={
            "I love a sweet contrast": 8,
            "A subtle touch is nice": 5,
            "Barely noticeable is best": 2,
            "Keep sweetness out of savory food": 0
        }
    ),
    
    # Fat questions
    CalibrationQuestion(
        question_id="fat_01",
        prompt="How do you feel about rich, creamy dishes?",
        question_type="forced_choice",
        options=[
            "The richer the better",
            "Rich but balanced",
            "Light with some richness",
            "Prefer lean and light"
        ],
        target_axis=TasteAxis.FAT,
        scoring_map={
            "The richer the better": 10,
            "Rich but balanced": 7,
            "Light with some richness": 4,
            "Prefer lean and light": 1
        }
    ),
    
    # Umami questions
    CalibrationQuestion(
        question_id="umami_01",
        prompt="What draws you to a dish?",
        question_type="forced_choice",
        options=[
            "Deep, savory, meaty flavors",
            "Balanced savory notes",
            "Fresh and bright flavors",
            "Simple and clean tastes"
        ],
        target_axis=TasteAxis.UMAMI,
        scoring_map={
            "Deep, savory, meaty flavors": 9,
            "Balanced savory notes": 6,
            "Fresh and bright flavors": 3,
            "Simple and clean tastes": 1
        }
    ),
    
    # Salt questions
    CalibrationQuestion(
        question_id="salt_01",
        prompt="How do you season your food?",
        question_type="forced_choice",
        options=[
            "Generously salted",
            "Well-seasoned",
            "Lightly salted",
            "Minimal salt"
        ],
        target_axis=TasteAxis.SALT,
        scoring_map={
            "Generously salted": 9,
            "Well-seasoned": 6,
            "Lightly salted": 3,
            "Minimal salt": 1
        }
    ),
    
    # Texture questions
    CalibrationQuestion(
        question_id="texture_01",
        prompt="What do you look for in a dish's texture?",
        question_type="forced_choice",
        options=[
            "Lots of crunch and contrast",
            "Some textural variety",
            "Smooth and uniform",
            "Soft and comforting"
        ],
        target_axis=TasteAxis.TEXTURE_CONTRAST,
        scoring_map={
            "Lots of crunch and contrast": 9,
            "Some textural variety": 6,
            "Smooth and uniform": 3,
            "Soft and comforting": 1
        }
    ),
    
    # Aromatic intensity questions
    CalibrationQuestion(
        question_id="aroma_01",
        prompt="How do you like your aromatics (garlic, herbs, spices)?",
        question_type="forced_choice",
        options=[
            "Bold and pronounced",
            "Noticeable but balanced",
            "Subtle background notes",
            "Very mild"
        ],
        target_axis=TasteAxis.AROMATIC_INTENSITY,
        scoring_map={
            "Bold and pronounced": 9,
            "Noticeable but balanced": 6,
            "Subtle background notes": 3,
            "Very mild": 1
        }
    ),
    
    # Bitter questions
    CalibrationQuestion(
        question_id="bitter_01",
        prompt="How do you feel about bitter flavors?",
        question_type="forced_choice",
        options=[
            "I enjoy pronounced bitterness",
            "A pleasant bitter note is good",
            "Very subtle bitterness only",
            "Avoid bitter flavors"
        ],
        target_axis=TasteAxis.BITTER,
        scoring_map={
            "I enjoy pronounced bitterness": 8,
            "A pleasant bitter note is good": 5,
            "Very subtle bitterness only": 2,
            "Avoid bitter flavors": 0
        }
    ),
    
    # Funk questions
    CalibrationQuestion(
        question_id="funk_01",
        prompt="How do you feel about funky, fermented flavors?",
        question_type="forced_choice",
        options=[
            "Love aged cheese, kimchi, fish sauce",
            "Enjoy some fermented foods",
            "Prefer mild versions",
            "Not for me"
        ],
        target_axis=TasteAxis.FUNK,
        scoring_map={
            "Love aged cheese, kimchi, fish sauce": 9,
            "Enjoy some fermented foods": 6,
            "Prefer mild versions": 3,
            "Not for me": 0
        }
    ),
]


class PalateCalibrationEngine:
    """
    Manages palate calibration through forced-choice questions.
    Builds and maintains user taste vectors.
    """
    
    def __init__(self):
        """Initialize calibration engine."""
        self.questions = CALIBRATION_QUESTIONS
        self.active_sessions: Dict[str, Dict] = {}
    
    def start_calibration(
        self,
        user_id: str,
        cuisine_context: Optional[List[CuisineAnchor]] = None,
        depth: str = "standard"
    ) -> Dict:
        """
        Initialize a new calibration session.
        
        Args:
            user_id: User identifier
            cuisine_context: Optional cuisines to focus calibration
            depth: "quick" (10 questions), "standard" (15), "comprehensive" (20)
        
        Returns:
            Session data with first question
        """
        
        session_id = str(uuid.uuid4())
        
        # Determine question count based on depth
        question_counts = {
            "quick": 10,
            "standard": 12,
            "comprehensive": len(self.questions)
        }
        total_questions = question_counts.get(depth, 12)
        
        # Select questions ensuring all axes covered
        selected_questions = self._select_questions(total_questions, cuisine_context)
        
        session = {
            "session_id": session_id,
            "user_id": user_id,
            "total_questions": len(selected_questions),
            "current_question_index": 0,
            "questions": selected_questions,
            "responses": [],
            "started_at": datetime.now()
        }
        
        self.active_sessions[session_id] = session
        
        return {
            "session_id": session_id,
            "total_questions": len(selected_questions),
            "current_question": 1,
            "question": self._format_question(selected_questions[0])
        }
    
    def submit_answer(
        self,
        session_id: str,
        question_id: str,
        selected_option: str
    ) -> Dict:
        """
        Submit an answer to a calibration question.
        
        Args:
            session_id: Active session identifier
            question_id: Question being answered
            selected_option: User's selected option
        
        Returns:
            Next question or completion status
        """
        
        if session_id not in self.active_sessions:
            raise ValueError(f"Session {session_id} not found")
        
        session = self.active_sessions[session_id]
        
        # Record response
        response = CalibrationResponse(
            question_id=question_id,
            selected_option=selected_option,
            response_timestamp=datetime.now()
        )
        session["responses"].append(response)
        
        # Move to next question
        session["current_question_index"] += 1
        current_idx = session["current_question_index"]
        
        # Check if complete
        if current_idx >= len(session["questions"]):
            taste_vector = self._compute_taste_vector(session)
            profile = self._build_profile(session["user_id"], taste_vector)
            
            return {
                "session_id": session_id,
                "complete": True,
                "progress": 1.0,
                "profile": profile
            }
        
        # Return next question
        next_question = session["questions"][current_idx]
        return {
            "session_id": session_id,
            "complete": False,
            "progress": current_idx / len(session["questions"]),
            "current_question": current_idx + 1,
            "question": self._format_question(next_question)
        }
    
    def _select_questions(
        self,
        count: int,
        cuisine_context: Optional[List[CuisineAnchor]]
    ) -> List[CalibrationQuestion]:
        """Select calibration questions ensuring axis coverage."""
        
        # Ensure at least one question per axis
        selected = []
        covered_axes = set()
        
        # First pass: one per axis
        for question in self.questions:
            if question.target_axis not in covered_axes:
                selected.append(question)
                covered_axes.add(question.target_axis)
            
            if len(selected) >= count:
                break
        
        return selected
    
    def _compute_taste_vector(self, session: Dict) -> TasteVector:
        """Compute taste vector from calibration responses."""
        
        # Aggregate scores by axis
        axis_scores: Dict[TasteAxis, List[float]] = {}
        
        questions_by_id = {q.question_id: q for q in session["questions"]}
        
        for response in session["responses"]:
            question = questions_by_id[response.question_id]
            score = question.scoring_map.get(response.selected_option, 5.0)
            
            if question.target_axis not in axis_scores:
                axis_scores[question.target_axis] = []
            axis_scores[question.target_axis].append(score)
        
        # Build axis values with tolerance bands
        axes = []
        for axis in TasteAxis:
            scores = axis_scores.get(axis, [5.0])
            avg_score = sum(scores) / len(scores)
            
            # Default tolerance band of ±2
            axes.append(TasteAxisValue(
                axis=axis,
                preference_score=int(round(avg_score)),
                tolerance_min=max(0, int(round(avg_score)) - 2),
                tolerance_max=min(10, int(round(avg_score)) + 2)
            ))
        
        return TasteVector(
            axes=axes,
            calibration_timestamp=datetime.now()
        )
    
    def _build_profile(self, user_id: str, taste_vector: TasteVector) -> PalateProfile:
        """Build complete palate profile from taste vector."""
        
        tolerance_bands = [
            ToleranceBand(
                axis=av.axis,
                min=av.tolerance_min,
                max=av.tolerance_max
            )
            for av in taste_vector.axes
        ]
        
        return PalateProfile(
            user_id=user_id,
            taste_vector=taste_vector,
            tolerance_bands=tolerance_bands,
            created_at=datetime.now(),
            last_calibration=datetime.now()
        )
    
    def _format_question(self, question: CalibrationQuestion) -> Dict:
        """Format question for API response."""
        return {
            "question_id": question.question_id,
            "type": question.question_type,
            "prompt": question.prompt,
            "options": question.options
        }
