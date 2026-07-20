import sys
from crawl import get_html, crawl_page

def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    else:
        page_data = crawl_page(sys.argv[1])
        print(len(page_data))
        for value in page_data.values():
            print(value)


if __name__ == "__main__":
    main()
