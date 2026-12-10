import scrapy
from scrapy.utils.serialize import ScrapyJSONEncoder


class BooksToScrapeSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    def __init__(self, max_output_mib="50", max_pages=None, **kwargs):
        super().__init__(**kwargs)
        try:
            output_limit_mib = int(max_output_mib)
        except ValueError as exc:
            raise ValueError("max_output_mib must be a positive integer") from exc
        if output_limit_mib < 1:
            raise ValueError("max_output_mib must be a positive integer")
        self.max_output_bytes = output_limit_mib * 1024 * 1024

        if max_pages is None:
            self.max_pages = None
        else:
            try:
                self.max_pages = int(max_pages)
            except ValueError as exc:
                raise ValueError("max_pages must be a positive integer") from exc
            if self.max_pages < 1:
                raise ValueError("max_pages must be a positive integer")

        self.output_bytes = 0
        self.json_encoder = ScrapyJSONEncoder(ensure_ascii=False)

    def parse(self, response):
        page = response.meta.get("page", 1)
        for book in response.css("article.product_pod"):
            title_link = book.css("h3 a")
            item = {
                "source": "books_to_scrape",
                "title": title_link.attrib.get("title"),
                "product_url": response.urljoin(
                    title_link.attrib.get("href", "")
                ),
                "price": book.css("p.price_color::text").get(),
                "availability": " ".join(
                    book.css("p.instock.availability ::text").getall()
                ).strip(),
                "rating": book.css("p.star-rating::attr(class)")
                .get(default="")
                .replace("star-rating", "")
                .strip(),
                "image_url": response.urljoin(
                    book.css("img::attr(src)").get(default="")
                ),
            }
            item_size = len(
                (self.json_encoder.encode(item) + "\n").encode("utf-8")
            )
            if self.output_bytes + item_size > self.max_output_bytes:
                self.crawler.engine.close_spider(
                    self, reason="50_mib_output_limit"
                )
                return

            self.output_bytes += item_size
            yield item

        next_page = response.css("li.next a::attr(href)").get()
        if next_page and (self.max_pages is None or page < self.max_pages):
            yield response.follow(
                next_page,
                callback=self.parse,
                meta={"page": page + 1},
            )
