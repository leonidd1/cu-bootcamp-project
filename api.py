from typing import Optional, List

from fastapi import FastAPI, Query, HTTPException
from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "kp_news"
MONGO_COLLECTION = "news"

client = MongoClient(MONGO_URI)
col = client[MONGO_DB][MONGO_COLLECTION]

app = FastAPI(title="KP News API")


@app.get("/health")
def health():
    # простая проверка, что Mongo доступна
    try:
        client.admin.command("ping")
        return {"status": "ok", "mongo": "ok"}
    except Exception as e:
        return {"status": "error", "mongo": str(e)}


@app.get("/news")
def list_news(
    limit: int = Query(10, ge=1, le=100),
    q: Optional[str] = Query(None, description="Поиск по title/description/article_text"),
):
    """
    Возвращает список новостей из MongoDB.
    """
    filt = {}
    if q:
        filt = {
            "$or": [
                {"title": {"$regex": q, "$options": "i"}},
                {"description": {"$regex": q, "$options": "i"}},
                {"article_text": {"$regex": q, "$options": "i"}},
            ]
        }

    cursor = (
        col.find(filt, {"_id": 0})
        .sort("publication_datetime", -1)
        .limit(limit)
    )

    return list(cursor)


@app.get("/news/by_url")
def get_news_by_url(source_url: str):
    """
    Возвращает одну новость по source_url.
    """
    doc = col.find_one({"source_url": source_url}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Not found")
    return doc
