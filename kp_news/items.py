# Define here the models for your scraped items
import scrapy


class KpNewsItem(scrapy.Item):
    source_url = scrapy.Field()
    title = scrapy.Field()
    description = scrapy.Field()
    article_text = scrapy.Field()
    publication_datetime = scrapy.Field()
    keywords = scrapy.Field()
    authors = scrapy.Field()
    header_photo_url = scrapy.Field()
    header_photo_path = scrapy.Field()

