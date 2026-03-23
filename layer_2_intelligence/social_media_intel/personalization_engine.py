# personalization_engine.py
# Persona & budget-based personalization

from typing import Dict
from ai_content_engine import AIContentEngine

class PersonalizationEngine:
    def __init__(self, ai_content_engine: AIContentEngine):
        self.ai = ai_content_engine

    def personalized_offer(self, user) -> str:
        if user.properties.get("budget", 0) > 500:
            return "High-Ticket Coaching Program"
        if user.properties.get("quiz_persona") == "freedom_seeker":
            return "Lifestyle Business Starter Pack"
        return "Core Product Bundle"

    def personalized_email(self, user, funnel_stage: str) -> str:
        goal_map: Dict[str, str] = {
            "awareness": "get started with your journey",
            "nurture": "build momentum",
            "sales": "make your first transformation",
            "loyalty": "unlock VIP benefits"
        }
        goal = goal_map.get(funnel_stage, "take action")
        return self.ai.generate_email(user, goal)
