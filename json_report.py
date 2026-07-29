import json


def write_json_report(page_data, filename="report.json"):
    result = [x for x in page_data.values() if x is not None]
    pages = sorted(result, key=lambda p: p["url"])
   
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(pages, f, indent=2)