from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Tag
import requests
import asyncio
import aiohttp

def normalize_url(input_url: str) -> str:
    lowered = input_url.lower()
    pieces = urlsplit(lowered)
    normalized = pieces.netloc + pieces.path.removesuffix("/")
    return normalized

def get_heading_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    h2 = soup.find("h2")
    if h1 is None:
        if h2 is not None:
            return h2.get_text()
        else:
            return ""
    else:
        return h1.get_text()

def get_first_paragraph_from_html(html: str):
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main")
    fallback = soup.find("p")
    if isinstance(main, Tag):
        main_p = main.find("p")
        if isinstance(main_p, Tag):
            return main_p.get_text()
    if isinstance(fallback, Tag):
        return fallback.get_text()
    return ""

def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    tags = soup.find_all("a")
    links = []
    for tag in tags:
        link = tag.get("href")
        if link is not None:
            absolute = urljoin(base_url, link)
            links.append(absolute)
    return links

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    tags = soup.find_all("img")
    images = []
    for tag in tags:
        image = tag.get("src")
        if image is not None:
            absolute = urljoin(base_url, image)
            images.append(absolute)
    return images

def extract_page_data(html: str, page_url: str):
    page_data = {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url)
                 }
    return page_data

def get_html(url):
    response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    content_type = response.headers.get("Content-Type", "")
    if response.status_code >= 400:
        raise Exception("HTTP status code is 400+")
    if "text/html" not in content_type:
        raise Exception("Invalid content-type")
    return response.text

def crawl_page(base_url, current_url=None, page_data=None):
    if current_url is None and page_data is None:
        page_data = {}
        current_url = base_url
    base_pieces = urlsplit(base_url)
    base_domain = base_pieces.netloc
    current_pieces = urlsplit(current_url)
    current_domain = current_pieces.netloc
    if current_domain != base_domain:
        return
    normalized = normalize_url(current_url)
    if normalized in page_data:
        return
    try:
        current_html = get_html(current_url)
        
    except Exception as e:
        print(f"Skipping {current_url}, error: {e}")
        return
    data = extract_page_data(current_html, current_url)
    page_data[normalized] = data
    new_urls = get_urls_from_html(current_html, current_url)
    for new_url in new_urls:
        crawl_page(base_url, new_url, page_data)
    return page_data
    

class AsyncCrawler():
    def __init__(self, base_url, max_concurrency, max_pages):
        self.base_url = base_url
        base_url_pieces = urlsplit(base_url)
        self.base_domain = base_url_pieces.netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = None
        self.max_pages: int = max_pages
        self.should_stop: bool = False
        self.all_tasks = set() 


    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop is True:
                return False
            count = sum(1 for value in self.page_data.values() if value is not None)
            if count >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                for task in self.all_tasks:
                    task.cancel()
                return False
            if normalized_url in self.page_data:
                return False
            
            self.page_data[normalized_url] = None
            return True
        
    async def get_html(self, url):
        async with self.session.get(url) as response:
            content_type = response.headers.get("Content-Type", "")

            if response.status >= 400:
                raise Exception("HTTP status code is 400+")
            if "text/html" not in content_type:
                raise Exception("Invalid content-type")
            return await response.text()
            
    async def crawl_page(self, current_url):
        if self.should_stop is True:
            return
        is_first_visit = await self.add_page_visit(normalize_url(current_url))
        if not is_first_visit:
            return
        current_pieces = urlsplit(current_url)
        current_domain = current_pieces.netloc
        if self.base_domain != current_domain:
            return
        
        async with self.semaphore:
            try:
                html = await self.get_html(current_url)
            except Exception as e:
                print(f"Skipping {current_url}. error {e}")
                return
            
            data = extract_page_data(html, current_url)

        async with self.lock:
            self.page_data[normalize_url(current_url)] = data

        tasks = []
        new_urls = get_urls_from_html(html, current_url)
        for url in new_urls:
            pieces = urlsplit(url)
            new_domain = pieces.netloc
            if self.base_domain != new_domain:
                continue
            task = asyncio.create_task(self.crawl_page(url))
            tasks.append(task)
            self.all_tasks.add(task)

        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        finally:
            for task in tasks:
                self.all_tasks.discard(task)


    async def crawl(self):
        crawled = await self.crawl_page(self.base_url)
        return self.page_data
    

async def crawl_site_async(base_url, max_concurrency=3, max_pages=50):
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        await crawler.crawl()
        return crawler.page_data

            
    
    
   
