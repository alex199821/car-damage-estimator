import json
import time
import requests

URL = "https://www.copart.co.uk/public/lots/search-results"

# Paste values from your DevTools request (they expire/rotate, so refresh if you get 401/403)
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://www.copart.co.uk",
    "Referer": "https://www.copart.co.uk/lotSearchResults",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "X-Search-Origin": "vehicleFinder",
    "X-Search-Refinement-Type": "PAGINATION",
    "X-Xsrftoken": "PASTE_X_XSRF_TOKEN_HERE",
    "Cookie": "PASTE_COOKIE_HEADER_HERE",
}

BASE_PAYLOAD = {
    "query": ["*"],
    "filter": {
        "YEAR": ["lot_year:[2020 TO 2027]"],
        "TITL": ["(sale_title_type:S AND -site_code:CPRTMEA)"],
    },
    "sort": ["auction_date_type desc", "auction_date_utc asc"],
    "searchName": "",
    "watchListOnly": False,
    "freeFormSearch": False,
    "bidStatus": "ALL",
    "defaultSort": False,
    "size": 100,
}

def fetch_pages(start_page=1, end_page=5, size=100):
    all_lots = []
    for page in range(start_page, end_page + 1):
        payload = {
            **BASE_PAYLOAD,
            "page": page,
            "size": size,
            "start": (page - 1) * size,  # confirm against DevTools if Copart shifts start on page 4
        }
        r = requests.post(URL, headers=HEADERS, json=payload, timeout=30)
        r.raise_for_status()
        data = r.json()

        lots = (
            data.get("data", {})
            .get("results", {})
            .get("content", [])
        )
        print(f"Page {page}: {len(lots)} lots")
        if not lots:
            break

        all_lots.extend(lots)
        time.sleep(1.5)  # gentle pacing

    with open("copart_lots.json", "w", encoding="utf-8") as f:
        json.dump(all_lots, f, indent=2)
    return all_lots

if __name__ == "__main__":
    fetch_pages(start_page=1, end_page=5, size=100)