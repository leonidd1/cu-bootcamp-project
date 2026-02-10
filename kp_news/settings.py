# Scrapy settings for kp_news project

BOT_NAME = "kp_news"

SPIDER_MODULES = ["kp_news.spiders"]
NEWSPIDER_MODULE = "kp_news.spiders"

ADDONS = {}

# Robots / throttling
ROBOTSTXT_OBEY = False
DOWNLOAD_DELAY = 1
CONCURRENT_REQUESTS = 2
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# Encoding
FEED_EXPORT_ENCODING = "utf-8"

# Twisted reactor (нужно для scrapy-playwright)
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

# Playwright download handlers
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

PLAYWRIGHT_BROWSER_TYPE = "chromium"
PLAYWRIGHT_LAUNCH_OPTIONS = {"headless": False}

# Photos
FILES_STORE = "photos"

# Mongo
MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "kp_news"
MONGO_COLLECTION = "news"

# Pipelines (сначала фото, потом запись в Mongo)
ITEM_PIPELINES = {
    "kp_news.pipelines.PhotoDownloaderPipeline": 200,
    "kp_news.pipelines.MongoPipeline": 300,
}
