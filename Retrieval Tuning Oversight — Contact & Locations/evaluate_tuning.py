import pickle
import numpy as np
import json
import re

with open('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/tfidf_vectorizer.pkl', 'rb') as f:
    vec = pickle.load(f)
vectors = np.load('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/embeddings.npy')
with open('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/chunks.json', 'r', encoding='utf-8') as f:
    chunks = json.load(f)

# Synonyms dict from embeddings.py
_SYNONYMS = {
    "touch": "contact email phone reach",
    "contact": "email phone reach touch",
    "reach": "contact email phone",
    "email": "contact reach",
    "phone": "contact reach call",
    "call": "contact phone reach",
    "based": "located location office address headquarters",
    "located": "based location office address headquarters",
    "location": "based located office address headquarters",
    "address": "location office located based",
    "headquarters": "based located location office",
    "office": "location located address based",
    "price": "pricing cost free paid plan subscription charge",
    "pricing": "price cost free paid plan subscription charge",
    "cost": "price pricing free paid plan charge",
    "free": "price pricing cost paid plan",
    "timeline": "duration long take weeks months typical time",
    "duration": "timeline long take weeks months time",
    "estimate": "quote consultation project discovery timeline",
    "quote": "estimate consultation project discovery timeline",
    "hours": "opening support availability time schedule",
    "support": "maintenance assistance packages help",
}

def expand_query(text: str) -> str:
    extra = []
    for word in re.findall(r"[a-z]+", text.lower()):
        extra.extend(_SYNONYMS.get(word, "").split())
    return " ".join(dict.fromkeys(extra))

def embed_query_expanded(text: str) -> np.ndarray:
    v = vec.transform([text]).toarray().astype(np.float32)[0]
    exp = expand_query(text)
    if exp:
        v_exp = vec.transform([exp]).toarray().astype(np.float32)[0]
        v = v + 0.5 * v_exp
        norm = np.linalg.norm(v)
        if norm > 0:
            v = v / norm
    return v

test_queries = [
    ("Q_DAY1_01", "Where is your office located?", "location"),
    ("Q_DAY1_02", "What is your contact email address?", "contact"),
    ("Q_DAY1_03", "Where is the company address in Pakistan or regional office?", "location"),
    ("Q_DAY1_04", "What are your office hours and support availability?", "support"),
    ("Q_DAY1_05", "Can I get a project estimate?", "project"),
    ("Q_DAY1_06", "What phone number should I call for XICTEK?", "location"),
    ("Q_DAY1_07", "What are your maintenance response times and support hours?", "support"),
    ("Q_DAY1_08", "Mujhe apne business ke liye software chahiye, contact kaise karun?", "contact")
]

print("=== EVALUATION WITH EXPANSION & DOMAIN FILTERING ===")
for qid, q, domain in test_queries:
    qv = embed_query_expanded(q)
    scores = vectors @ qv
    
    # Filter only corporate xicteksystems.com sources
    filtered_scores = scores.copy()
    for idx, c in enumerate(chunks):
        if "xicteksystems.com" not in c.get("url", ""):
            filtered_scores[idx] = -1.0
            
    top_indices = np.argsort(-filtered_scores)[:3]
    print(f"\n[{qid}] Query: '{q}'")
    for idx in top_indices:
        if filtered_scores[idx] > 0:
            c = chunks[idx]
            print(f"  Score: {filtered_scores[idx]:.4f} | ID: {c['id']} | URL: {c.get('url')} | Title: {c.get('title')}")

