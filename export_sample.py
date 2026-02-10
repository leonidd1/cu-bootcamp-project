from pymongo import MongoClient
import json

client = MongoClient()
col = client["kp_news"]["news"]

with open("sample_1000.jsonl", "w", encoding="utf-8") as f:
    for doc in col.find({}, {"_id": 0}).limit(1000):
        f.write(json.dumps(doc, ensure_ascii=False) + "\n")
