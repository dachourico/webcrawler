from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Tag
import requests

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
    
    
    
    
    
