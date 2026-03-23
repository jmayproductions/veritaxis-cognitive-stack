import snscrape.modules.twitter as sntwitter
from transformers import pipeline
from sentence_transformers import SentenceTransformer, util
import torch
import sqlite3
import datetime
import json

# Load models
nli = pipeline("text-classification", model="facebook/bart-large-mnli")
encoder = SentenceTransformer("all-mpnet-base-v2")

# === DB SETUP ===
def init_db():
    conn = sqlite3.connect("contradictions.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS contradictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        entity TEXT,
        claim TEXT,
        contradicts TEXT,
        similarity REAL,
        fallacy_tag TEXT,
        esa_modifier REAL,
        trigger_time TEXT
    )''')
    conn.commit()
    return conn

def save_contradiction(conn, contradiction):
    c = conn.cursor()
    c.execute('''INSERT INTO contradictions 
        (entity, claim, contradicts, similarity, fallacy_tag, esa_modifier, trigger_time) 
        VALUES (?, ?, ?, ?, ?, ?, ?)''',
        (
            contradiction["entity"],
            contradiction["claim"],
            contradiction["contradicts"],
            contradiction["similarity"],
            contradiction["fallacy_tag"],
            contradiction["esa_modifier"],
            contradiction["trigger_time"]
        )
    )
    conn.commit()

def generate_esa_modifier_report(conn, entity):
    c = conn.cursor()
    c.execute("SELECT esa_modifier, fallacy_tag FROM contradictions WHERE entity=?", (entity,))
    results = c.fetchall()
    if not results:
        return f"No ESA modifier triggers found for {entity}."
    total_penalty = sum([r[0] for r in results])
    flag_summary = {}
    for _, tag in results:
        flag_summary[tag] = flag_summary.get(tag, 0) + 1
    return {
        "entity": entity,
        "total_esa_modifier_penalty": total_penalty,
        "fallacy_flags": flag_summary,
        "modifier_recommendation": f"{total_penalty:+.1f} ESA score impact"
    }

# === CONTRADICTION LOGIC ===
# Memory of past claims
past_claims = {
    "Joe Politico": [
        {"claim": "I support public healthcare.", "timestamp": "2025-05-10"}
    ]
}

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

# === TWEET SCRAPER ===
def fetch_recent_tweets(username, limit=10):
    tweets = []
    for tweet in sntwitter.TwitterUserScraper(username).get_items():
        if len(tweets) >= limit:
            break
        tweets.append({"content": tweet.content, "date": tweet.date.strftime("%Y-%m-%d")})
    return tweets

# === MAIN LOOP ===
if __name__ == "__main__":
    conn = init_db()
    entity = "Joe Politico"
    handle = "joepolitico"  # Replace with real X handle

    print(f"Checking {entity} for new contradictions...")
    tweets = fetch_recent_tweets(handle)

    for t in tweets:
        contradiction = detect_contradiction(entity, t["content"])
        if contradiction:
            save_contradiction(conn, contradiction)
            print("🚨 Contradiction Detected:")
            print(json.dumps(contradiction, indent=2))

    print("\n📊 ESA Modifier Report:")
    report = generate_esa_modifier_report(conn, entity)
    print(json.dumps(report, indent=2) if isinstance(report, dict) else report)
