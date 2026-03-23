import snscrape.modules.twitter as sntwitter
from transformers import pipeline
from sentence_transformers import SentenceTransformer, util
import datetime
import json

# Load NLP models
nli = pipeline("text-classification", model="facebook/bart-large-mnli")
encoder = SentenceTransformer("all-mpnet-base-v2")

# Memory Store (mock database of past statements)
past_claims = {
    "Joe Politico": [
        {"claim": "I support public healthcare.", "timestamp": "2025-05-10"}
    ]
}

def fetch_recent_tweets(username, limit=10):
    tweets = []
    for tweet in sntwitter.TwitterUserScraper(username).get_items():
        if len(tweets) >= limit:
            break
        tweets.append({"content": tweet.content, "date": tweet.date.strftime("%Y-%m-%d")})
    return tweets

def detect_contradiction(entity, new_text):
    if entity not in past_claims:
        return None
    for prior in past_claims[entity]:
        combined = (new_text, prior["claim"])
        enc1 = encoder.encode(combined[0], convert_to_tensor=True)
        enc2 = encoder.encode(combined[1], convert_to_tensor=True)
        sim = float(util.pytorch_cos_sim(enc1, enc2)[0])
        entailment = nli(f"{new_text} </s> {prior['claim']}")[0]
        if entailment["label"] == "CONTRADICTION" or sim < 0.4:
            return {
                "entity": entity,
                "claim": new_text,
                "contradicts": prior["claim"],
                "similarity": sim,
                "fallacy_tag": "Policy Doublethink",
                "esa_modifier": -2.0,
                "trigger_time": str(datetime.datetime.now())
            }
    return None

# Example use
tweets = fetch_recent_tweets("joepolitico")  # Replace with real handle
for t in tweets:
    contradiction = detect_contradiction("Joe Politico", t["content"])
    if contradiction:
        print(json.dumps(contradiction, indent=2))
