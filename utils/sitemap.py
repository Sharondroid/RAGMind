import requests
from bs4 import BeautifulSoup

def discover_sitemap_urls(base_url):

    sitemap_url = base_url.rstrip("/") + "/sitemap.xml"

    try:

        response = requests.get(
            sitemap_url,
            timeout=10
        )

        soup = BeautifulSoup(
            response.text,
            "xml"
        )

        urls = []

        for loc in soup.find_all("loc"):
            urls.append(loc.text)

        return urls

    except:
        return []