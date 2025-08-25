# settings.py - IMPROVED VERSION
BOT_NAME = "bleepingcrawler"

SPIDER_MODULES = ["bleepingcrawler.spiders"]
NEWSPIDER_MODULE = "bleepingcrawler.spiders"

# Respect robots.txt - Set to False for more aggressive crawling
ROBOTSTXT_OBEY = False

# Request settings
CONCURRENT_REQUESTS = 8
CONCURRENT_REQUESTS_PER_DOMAIN = 2
DOWNLOAD_DELAY = 2  # 2 seconds delay between requests

# AutoThrottle settings for intelligent throttling
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1.0
AUTOTHROTTLE_MAX_DELAY = 10.0
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False  # Set to True to see throttling stats

# HTTP settings
DOWNLOAD_TIMEOUT = 180
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]

# Headers and User Agent
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
}

# Middleware configuration
DOWNLOADER_MIDDLEWARES = {
    # Disable default UserAgent middleware
    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
    # Enable random user agent if available
    # 'scrapy_user_agents.middlewares.RandomUserAgentMiddleware': 400,
    # Enable retry middleware
    'scrapy.downloadermiddlewares.retry.RetryMiddleware': 90,
    # Enable redirect middleware
    'scrapy.downloadermiddlewares.redirect.RedirectMiddleware': 600,
    # Enable cookies
    'scrapy.downloadermiddlewares.cookies.CookiesMiddleware': 700,
    # Enable HTTP compression
    'scrapy.downloadermiddlewares.compression.CompressionMiddleware': 810,
}

# Pipeline configuration - Order matters (lower numbers execute first)
ITEM_PIPELINES = {
    'bleepingcrawler.pipelines.CSVPipeline': 300,
    'bleepingcrawler.pipelines.ExcelPipeline': 400,
}

# Logging configuration
LOG_LEVEL = 'INFO'  # Options: CRITICAL, ERROR, WARNING, INFO, DEBUG
LOG_FILE = 'scrapy.log'

# Memory and performance settings
MEMUSAGE_ENABLED = True
MEMUSAGE_LIMIT_MB = 2048
MEMUSAGE_WARNING_MB = 1024

# Disable cookies if not needed (can improve performance)
COOKIES_ENABLED = True

# Cache settings (optional - helps with development)
HTTPCACHE_ENABLED = False  # Set to True during development
HTTPCACHE_EXPIRATION_SECS = 3600
HTTPCACHE_DIR = 'httpcache'

# Feed exports (alternative to pipelines - commented out since we're using pipelines)
"""
FEEDS = {
    'bleeping_articles.json': {
        'format': 'json',
        'encoding': 'utf8',
        'overwrite': True,
    },
    'bleeping_articles.csv': {
        'format': 'csv',
        'encoding': 'utf8',
        'overwrite': False,
    },
}
"""

# Additional settings for better crawling
URLLENGTH_LIMIT = 2000
DEPTH_LIMIT = 0  # No depth limit
DEPTH_PRIORITY = 1

# DNS settings
DNSCACHE_ENABLED = True
DNSCACHE_SIZE = 10000
DNS_TIMEOUT = 60