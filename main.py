import sys
from crawl import crawl_site_async, AsyncCrawler
import asyncio

async def main_async():

    max_concurrency = 3
    max_pages = 50

    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) == 4:
        max_concurrency = int(sys.argv[2])
        max_pages = int(sys.argv[3])
    elif len(sys.argv) == 3 or len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)

    page_data = await crawl_site_async(sys.argv[1], max_concurrency, max_pages)
    count = sum(1 for value in page_data.values() if value is not None)
    print(count)
    for value in page_data.values():
        if value is not None:
            print(value["url"])
            print(value["heading"])
            print(value["first_paragraph"])
            print(value["outgoing_links"])


if __name__ == "__main__":
    asyncio.run(main_async())
