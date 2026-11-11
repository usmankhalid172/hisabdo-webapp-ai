import pickle
import numpy as np
import json

with open('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/tfidf_vectorizer.pkl', 'rb') as f:
    vec = pickle.load(f)
vectors = np.load('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/embeddings.npy')
with open('hisabdo-webapp-ai/src/xictek_website_assistant/data/index/chunks.json', 'r', encoding='utf-8') as f:
    chunks = json.load(f)

test_queries = [
    'Where is your office located?',
    'What is your contact email address?',
    'Where is the company address in Pakistan or regional office?',
    'What are your office hours and support availability?',
    'Can I get a project estimate?',
    'Mujhe apne business ke liye software chahiye, contact kaise karun?'
]

for q in test_queries:
    qv = vec.transform([q]).toarray().astype(np.float32)[0]
    norm = np.linalg.norm(qv)
    if norm > 0:
        qv = qv / norm
    scores = vectors @ qv
    top_indices = np.argsort(-scores)[:3]
    print(f'\nQuery: "{q}"')
    for idx in top_indices:
        c = chunks[idx]
        print(f'  Score: {scores[idx]:.4f} | ID: {c["id"]} | URL: {c.get("url")} | Title: {c.get("title")}')

