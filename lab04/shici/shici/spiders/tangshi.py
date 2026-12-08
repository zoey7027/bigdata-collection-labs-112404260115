import scrapy
from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        rows = response.xpath("//div[@class='typecont']/span")[:10]
        for row in rows:
            item = ShiciItem()
            item["name"] = row.xpath("./a/text()").get()
            author = row.xpath("./text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "")
            item["author"] = author

            url = row.xpath("./a/@href").get()
            url = "http://www.bspider.top" + url

            yield scrapy.Request(
                url,
                meta={"kk": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        item = response.meta["kk"]
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content

        yield item
