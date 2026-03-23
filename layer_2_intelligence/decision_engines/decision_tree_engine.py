# decision_tree_engine.py
# Persona/budget tagging and enrichment

from pipeline_engine import User

class DecisionTreeEngine:
    def evaluate(self, user: User):
        persona = user.properties.get("quiz_persona")
        if persona == "freedom_seeker":
            user.properties["tag"] = "persona_freedom"
        elif persona == "expert_scaler":
            user.properties["tag"] = "persona_scaler"

        budget = user.properties.get("budget", 0)
        user.properties["investment_level"] = "ready_to_invest" if budget >= 100 else "low_budget"
        return user.properties
