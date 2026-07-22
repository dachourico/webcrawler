import sys
from crawl import crawl_site_async
import asyncio

async def main_async():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    else:
        page_data = await crawl_site_async(sys.argv[1])
        print(len(page_data))
        for value in page_data.values():
            print(value)


if __name__ == "__main__":
    asyncio.run(main_async())
