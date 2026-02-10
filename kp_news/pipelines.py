import os
import re
import hashlib
from urllib.parse import urlparse

import scrapy
from scrapy.pipelines.files import FilesPipeline
from pymongo import MongoClient


class PhotoDownloaderPipeline(FilesPipeline):
    """
    Скачивает header_photo_url в локальную папку photos/
    и записывает путь в header_photo_path
    """

    def get_media_requests(self, item, info):
        url = item.get("header_photo_url")
        if not url:
            return

        yield scrapy.Request(
            url,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
                "Referer": item.get("source_url", "https://www.kp.ru/"),
            },
            meta={"item": item},
            dont_filter=True,
        )

    def file_path(self, request, response=None, info=None, *, item=None):
        # стабильное имя файла по URL
        url = request.url
        ext = os.path.splitext(urlparse(url).path)[1] or ".jpg"
        name = hashlib.md5(url.encode("utf-8")).hexdigest() + ext
        return name

    def item_completed(self, results, item, info):
        # results: list of (success, file_info)
        for ok, fileinfo in results:
            if ok:
                item["header_photo_path"] = fileinfo.get("path")
                break
        return item


class MongoPipeline:
    def __init__(self, mongo_uri: str, mongo_db: str, mongo_collection: str):
        self.mongo_uri = mongo_uri
        self.mongo_db = mongo_db
        self.mongo_collection = mongo_collection
        self.client = None
        self.collection = None

    @classmethod
    def from_crawler(cls, crawler):
        mongo_uri = crawler.settings.get("MONGO_URI", "mongodb://localhost:27017")
        mongo_db = crawler.settings.get("MONGO_DB", "kp_news")
        mongo_collection = crawler.settings.get("MONGO_COLLECTION", "news")
        return cls(mongo_uri, mongo_db, mongo_collection)

    def open_spider(self, spider):
        self.client = MongoClient(self.mongo_uri)
        self.collection = self.client[self.mongo_db][self.mongo_collection]
        self.collection.create_index("source_url", unique=True)

    def close_spider(self, spider):
        if self.client:
            self.client.close()

    def process_item(self, item, spider):
        doc = dict(item)
        self.collection.update_one(
            {"source_url": doc.get("source_url")},
            {"$set": doc},
            upsert=True,
        )
        return item
