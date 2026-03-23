# VeritaxisCore Module
# This module implements the ESA-100+ Text Report Format for ethical systems audit.

class ESA100Audit:
    def __init__(self):
        self.core_axes = {
            "WEI": {"description": "Wealth Exploitation Index", "weight": 1.5},
            "PBR": {"description": "Public Benefit Ratio", "weight": 1.5},
            "TnA": {"description": "Transparency & Accountability", "weight": 1.0},
            "PII": {"description": "Political Integrity Index", "weight": 1.0},
            "MvG": {"description": "Mobility vs. Greed", "weight": 1.0},
        }
        self.expanded_categories = {
            "Environmental": 0,
            "Human Rights": 0,
            "Inclusive Practices": 0,
            "Data Ethics": 0,
            "Philanthropy": 0,
        }
        self.modifiers = []

    def calculate_core_score(self, scores):
        core_score = 0
        for axis, value in scores.items():
            if axis in self.core_axes:
                core_score += value * self.core_axes[axis]["weight"]
        return core_score

    def calculate_expanded_score(self):
        return sum(self.expanded_categories.values())

    def apply_modifiers(self):
        modifier_impact = 0
        for modifier in self.modifiers:
            modifier_impact += modifier["value"]
        return modifier_impact

    def calculate_final_score(self, core_scores):
        core_score = self.calculate_core_score(core_scores)
        expanded_score = self.calculate_expanded_score()
        modifier_impact = self.apply_modifiers()
        final_score = core_score + expanded_score + modifier_impact
        return final_score

    def classify(self, final_score):
        if final_score >= 80:
            return "Ethical Operator"
        elif 50 <= final_score < 80:
            return "Neutral"
        else:
            return "High Risk"

    def add_modifier(self, description, value):
        self.modifiers.append({"description": description, "value": value})

    def update_expanded_category(self, category, score):
        if category in self.expanded_categories:
            self.expanded_categories[category] = score

# Example Usage
if __name__ == "__main__":
    audit = ESA100Audit()
    core_scores = {
        "WEI": 3.5,
        "PBR": 4.0,
        "TnA": 2.5,
        "PII": 3.0,
        "MvG": 2.0,
    }
    audit.update_expanded_category("Environmental", 2.5)
    audit.add_modifier("Whistleblower Bonus", 3.0)
    audit.add_modifier("Contradiction Penalty", -2.0)

    final_score = audit.calculate_final_score(core_scores)
    classification = audit.classify(final_score)

    print(f"Final Score: {final_score}")
    print(f"Classification: {classification}")
