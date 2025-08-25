# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class BleepingcrawlerItem(scrapy.Item):
    title = scrapy.Field()
    author = scrapy.Field()
    date = scrapy.Field()
    category = scrapy.Field()
    description = scrapy.Field()
    link = scrapy.Field()
    pass