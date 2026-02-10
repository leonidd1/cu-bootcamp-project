from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
col = client["kp_news"]["news"]

print("count:", col.count_documents({}))
print("one doc:", col.find_one({}, {"_id": 0}))
