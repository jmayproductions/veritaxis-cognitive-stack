# growth_loops.py
# Ascension, loyalty, re-sequencing for inactivity.

import time
from typing import Any, List
from value_ladder import ValueLadder, Offer

class GrowthLoops:
    def __init__(self, value_ladder: ValueLadder, email_engine: Any):
        self.value_ladder = value_ladder
        self.email_engine = email_engine

    def post_purchase_ascension(self, user, last_offer_id: str):
        next_offers: List[Offer] = self.value_ladder.next_offers_after_purchase(last_offer_id)
        purchased = user.properties.get("purchased_offers", [])
        for offer in next_offers:
            if offer.id not in purchased:
                # Notify via email sequence placeholder
                self.email_engine.send_sequence(user, "welcome")

    def loyalty_loop(self, user):
        if user.properties.get("total_spent", 0) > 500:
            user.properties["vip_status"] = True
            self.email_engine.send_sequence(user, "reactivation")  # placeholder for loyalty

    def inactivity_resequence(self, user):
        last_ts = user.properties.get("last_active_ts", time.time())
        days_inactive = int((time.time() - last_ts) / 86400)
        if days_inactive > 30:
            self.email_engine.send_sequence(user, "reactivation")
            user.properties["resequenced"] = True
