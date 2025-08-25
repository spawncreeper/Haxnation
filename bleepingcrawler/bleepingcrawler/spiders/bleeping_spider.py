# bleeping_spider.py - CORRECTED VERSION
import scrapy
from datetime import datetime
from bleepingcrawler.items import BleepingcrawlerItem


class BleepingSpider(scrapy.Spider):
    name = "bleeping"
    allowed_domains = ["bleepingcomputer.com"]
    start_urls = ["https://www.bleepingcomputer.com/news/"]

    custom_settings = {
        "DEFAULT_REQUEST_HEADERS": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/115.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
        }
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.article_count = 0

    def parse(self, response):
        """Parse the latest news listing page"""
        self.logger.info(f"🔍 Parsing page: {response.url}")
        
        # Updated CSS selectors based on actual BleepingComputer structure
        # Try multiple selectors to catch articles
        articles = response.css("div.bc_latest_news_text")
        
        if not articles:
            # Alternative selectors for different page layouts
            articles = response.css("article.articleListing")
            if not articles:
                articles = response.css("div.newsListing")
        
        self.logger.info(f"Found {len(articles)} article containers")
        
        for i, article in enumerate(articles):
            try:
                item = BleepingcrawlerItem()

                # Extract title and link
                title_link = article.css("h4 a, h3 a, .title a").xpath(".//@href | .//text()").getall()
                if len(title_link) >= 2:
                    item['link'] = response.urljoin(title_link[0])
                    item['title'] = title_link[1].strip()
                else:
                    # Alternative extraction
                    title = article.css("h4 a::text, h3 a::text, .title a::text").get()
                    link = article.css("h4 a::attr(href), h3 a::attr(href), .title a::attr(href)").get()
                    
                    if not title or not link:
                        self.logger.warning(f"⚠️ Article {i+1}: Missing title or link, skipping")
                        continue
                        
                    item['title'] = title.strip()
                    item['link'] = response.urljoin(link)

                # Extract other fields from listing page
                # Category
                category = article.css("div.bc_latest_news_category span.bc_news_cat a::text, .category a::text").get()
                item['category'] = category.strip() if category else ""

                # Author
                author = article.css("li.bc_news_author a::text, .author a::text").get()
                item['author'] = author.strip() if author else ""

                # Date
                raw_date = article.css("li.bc_news_date::text, .date::text, time::text").get()
                if raw_date:
                    try:
                        # Handle different date formats
                        raw_date = raw_date.strip()
                        if "," in raw_date:
                            parsed_date = datetime.strptime(raw_date, "%B %d, %Y").strftime("%d %B %Y")
                        else:
                            parsed_date = raw_date
                    except Exception as e:
                        self.logger.warning(f"Date parsing error: {e}")
                        parsed_date = raw_date
                    item['date'] = parsed_date
                else:
                    item['date'] = ""

                # Description
                desc = article.css("p::text, .excerpt::text").get()
                item['description'] = desc.strip() if desc else ""

                self.logger.info(f"📰 Processing article: {item['title']}")
                
                # Follow link for additional details
                yield response.follow(
                    item['link'], 
                    callback=self.parse_article, 
                    meta={'item': item},
                    dont_filter=True  # Allow refollowing if needed
                )
                
            except Exception as e:
                self.logger.error(f"Error processing article {i+1}: {e}")
                continue

        # Pagination
        next_page = response.css("a.nextpostslink::attr(href), .next-page::attr(href)").get()
        if next_page:
            self.logger.info("➡️ Following next page...")
            yield response.follow(next_page, callback=self.parse)
        else:
            self.logger.info("🔄 No more pages found")

    def parse_article(self, response):
        """Parse individual article page for enhanced details"""
        item = response.meta['item']
        self.logger.info(f"🔗 Parsing article page: {item.get('title', 'Unknown')}")

        try:
            # Enhanced category extraction from breadcrumbs
            if not item.get('category'):
                breadcrumbs = response.css("nav.breadcrumb a::text, .breadcrumb a::text").getall()
                if breadcrumbs and len(breadcrumbs) > 1:
                    # Skip 'Home' and get the category
                    category = [b.strip() for b in breadcrumbs if b.strip().lower() != 'home']
                    if category:
                        item['category'] = category[-1]

            # Enhanced description from article body
            if not item.get('description'):
                # Try multiple selectors for article content
                full_desc = response.css(
                    "div.articleBody p::text, "
                    ".article-content p::text, "
                    ".entry-content p::text"
                ).get()
                if full_desc:
                    item['description'] = full_desc.strip()

            # Enhanced author extraction
            if not item.get('author'):
                author = response.css(
                    ".author-name::text, "
                    ".byline a::text, "
                    "[rel='author']::text"
                ).get()
                if author:
                    item['author'] = author.strip()

            # Enhanced date extraction
            if not item.get('date'):
                article_date = response.css(
                    "time::attr(datetime), "
                    ".published::text, "
                    ".date::text"
                ).get()
                if article_date:
                    try:
                        if "T" in article_date:  # ISO format
                            parsed_date = datetime.fromisoformat(article_date.replace('Z', '+00:00'))
                            item['date'] = parsed_date.strftime("%d %B %Y")
                        else:
                            item['date'] = article_date.strip()
                    except Exception as e:
                        self.logger.warning(f"Date parsing error: {e}")
                        item['date'] = article_date.strip()

            self.article_count += 1
            self.logger.info(f"✅ Article scraped successfully: {item['title']}")
            yield item
            
        except Exception as e:
            self.logger.error(f"Error parsing article page: {e}")
            # Still yield the item with whatever data we have
            yield item

    def closed(self, reason):
        """Log summary when the spider finishes"""
        self.logger.info("=" * 60)
        self.logger.info(f"✅ Crawl finished! Total articles scraped: {self.article_count}")
        self.logger.info(f"Spider closed because: {reason}")
        self.logger.info("=" * 60)