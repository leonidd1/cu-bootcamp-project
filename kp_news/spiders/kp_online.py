import json
import re
import scrapy
from scrapy_playwright.page import PageMethod
from kp_news.items import KpNewsItem


NEWS_RE = re.compile(r"^https?://(www\.)?kp\.ru/online/news/\d+/?$")


class KpOnlineSpider(scrapy.Spider):
    name = "kp_online"
    allowed_domains = ["kp.ru"]
    start_urls = ["https://www.kp.ru/online/"]

    custom_settings = {
        "DOWNLOAD_DELAY": 1,
        "CONCURRENT_REQUESTS": 2,
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_TIMEOUT": 60,
    }

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_timeout", 1500),
                        PageMethod("wait_for_selector", "a[href*='/online/news/']", timeout=60_000),
                    ],
                },
                callback=self.parse,
            )

    def parse(self, response):
        links = set()
        for href in response.css("a::attr(href)").getall():
            if not href:
                continue
            url = response.urljoin(href)
            if NEWS_RE.match(url):
                links.add(url)

        self.logger.info("Found %s news links", len(links))

        for url in sorted(links):
            yield scrapy.Request(
                url,
                callback=self.parse_news,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_timeout", 1500),
                        PageMethod("wait_for_selector", "h1", timeout=60_000),
                    ],
                },
            )

    def parse_news(self, response):
        def clean_list(xs):
            return [x.strip() for x in xs if x and x.strip()]

        item = KpNewsItem(
            source_url=response.url,
            title=None,
            description=None,
            article_text=None,
            publication_datetime=None,
            keywords=[],
            authors=[],
            header_photo_url=None,
        )

        # title
        h1 = response.css("h1::text").get()
        item["title"] = h1.strip() if h1 else None

        # description
        item["description"] = response.css("meta[name='description']::attr(content)").get()

        # photo
        item["header_photo_url"] = response.css("meta[property='og:image']::attr(content)").get()

        # publication datetime: несколько вариантов
        item["publication_datetime"] = (
            response.css("meta[property='article:published_time']::attr(content)").get()
            or response.css("meta[itemprop='datePublished']::attr(content)").get()
            or response.css("time::attr(datetime)").get()
        )

        # keywords
        kw = response.css("meta[name='keywords']::attr(content)").get()
        if kw:
            item["keywords"] = clean_list(kw.split(","))

        # authors (meta)
        author_meta = response.css("meta[name='author']::attr(content)").get()
        if author_meta:
            item["authors"] = clean_list([author_meta])

        # ld+json fallback: datePublished / author / keywords
        if not item["publication_datetime"] or not item["authors"] or not item["keywords"]:
            for raw in response.css("script[type='application/ld+json']::text").getall():
                raw = raw.strip()
                if not raw:
                    continue
                try:
                    data = json.loads(raw)
                except Exception:
                    continue

                objs = data if isinstance(data, list) else [data]
                for obj in objs:
                    if not isinstance(obj, dict):
                        continue

                    if not item["publication_datetime"]:
                        item["publication_datetime"] = obj.get("datePublished") or obj.get("dateCreated")

                    if not item["keywords"]:
                        kws = obj.get("keywords")
                        if isinstance(kws, str):
                            item["keywords"] = clean_list(kws.split(","))
                        elif isinstance(kws, list):
                            item["keywords"] = clean_list([str(x) for x in kws])

                    if not item["authors"]:
                        auth = obj.get("author")
                        if isinstance(auth, str):
                            item["authors"] = clean_list([auth])
                        elif isinstance(auth, dict):
                            name = auth.get("name")
                            if name:
                                item["authors"] = clean_list([name])
                        elif isinstance(auth, list):
                            names = []
                            for a in auth:
                                if isinstance(a, dict) and a.get("name"):
                                    names.append(a["name"])
                                elif isinstance(a, str):
                                    names.append(a)
                            item["authors"] = clean_list(names)

        # text
        paragraphs = clean_list(response.css("article p::text").getall())
        if not paragraphs:
            paragraphs = clean_list(response.css("div[class*='text'] p::text").getall())
        if not paragraphs:
            paragraphs = clean_list(response.css("p::text").getall())

        item["article_text"] = " ".join(paragraphs) if paragraphs else None

        return item
