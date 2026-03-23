# resonance_engine.py
# Resequencing & proof-based reinforcement

class ResonanceEngine:
    def __init__(self, sequencer, email_engine):
        self.sequencer = sequencer
        self.email_engine = email_engine

    def reinforce_behavior(self, user):
        if user.properties.get("clicked_offer") and not user.properties.get("purchased_offers"):
            self.email_engine.send_sequence(user, "welcome")

    def resequence_to_entry(self, user):
        if not user.properties.get("progressed"):
            if self.sequencer is not None and hasattr(self.sequencer, "start"):
                self.sequencer.start(user, start_funnel_id="quiz")
