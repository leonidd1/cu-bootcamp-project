from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["kp_news"]
col = db["articles"]

res = col.insert_one({"ping": "pong"})
print("inserted_id:", res.inserted_id)

doc = col.find_one({"_id": res.inserted_id})
print("doc:", doc)