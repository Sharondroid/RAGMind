import httpx
import heapq

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

from extractor.clean import extract_clean_content
from crawler.playwright_fetcher import fetch_rendered_html

from utils.content_quality import content_is_weak
from utils.normalize import normalize_url
from utils.dedupe import (
    content_hash,
    is_near_duplicate
)
from utils.page_quality import is_block_page

from utils.robots import get_robot_parser
from utils.sitemap import discover_sitemap_urls


visited = set()
seen_content_hashes = set()
seen_pages = []


# --------------------------------------------------
# URL PRIORITY SCORING
# --------------------------------------------------
def url_priority_score(
    url,
    depth=0,
    from_sitemap=False
):

    url = url.lower()

    score = 0.5

    # HIGH VALUE PAGES
    if any(
        x in url
        for x in [
            "/docs",
            "/help",
            "/support",
            "/api"
        ]
    ):
        score += 0.5

    # MEDIUM VALUE
    if any(
        x in url
        for x in [
            "/pricing",
            "/product",
            "/features"
        ]
    ):
        score += 0.3

    # LOW VALUE
    if any(
        x in url
        for x in [
            "/blog",
            "/news",
            "/changelog"
        ]
    ):
        score -= 0.3

    # VERY LOW VALUE
    if any(
        x in url
        for x in [
            "/tag/",
            "/author/",
            "?page=",
            "utm"
        ]
    ):
        score -= 0.5

    # DEPTH PENALTY
    score -= depth * 0.05

    # SITEMAP BOOST
    if from_sitemap:
        score += 0.2

    return score


# --------------------------------------------------
# URL VALIDATION
# --------------------------------------------------
def is_valid_url(
    url,
    base_domain
):

    try:

        parsed = urlparse(url)

        if parsed.netloc != base_domain:
            return False

        if url.startswith("mailto:"):
            return False

        if url.startswith("javascript:"):
            return False

        if not parsed.scheme.startswith("http"):
            return False

        return True

    except Exception:
        return False


# --------------------------------------------------
# LINK EXTRACTION
# --------------------------------------------------
def extract_links(
    content,
    base_url,
    is_xml=False
):

    parser = (
        "xml"
        if is_xml
        else "html.parser"
    )

    soup = BeautifulSoup(
        content,
        parser
    )

    links = set()

    # HTML LINKS
    if not is_xml:

        for a_tag in soup.find_all(
            "a",
            href=True
        ):

            full_url = urljoin(
                base_url,
                a_tag["href"]
            )

            full_url = full_url.split("#")[0]

            full_url = normalize_url(
                full_url
            )

            if full_url:
                links.add(full_url)

    # XML LINKS
    else:

        for loc in soup.find_all("loc"):

            full_url = normalize_url(
                loc.text.strip()
            )

            if full_url:
                links.add(full_url)

        for link_tag in soup.find_all("link"):

            full_url = normalize_url(
                link_tag.text.strip()
            )

            if full_url:
                links.add(full_url)

    return list(links)


# --------------------------------------------------
# MAIN CRAWLER
# --------------------------------------------------
def crawl_site(
    start_url,
    max_pages=10,
    max_depth=3
):

    global visited
    global seen_content_hashes
    global seen_pages

    visited = set()
    seen_content_hashes = set()
    seen_pages = []

    base_domain = urlparse(
        start_url
    ).netloc

    robots = get_robot_parser(
        start_url
    )

    results = []

    # ------------------------------------------
    # PRIORITY QUEUE
    # ------------------------------------------
    to_visit = []

    sitemap_urls = discover_sitemap_urls(
        start_url
    )

    # Sitemap Seeds
    for url in sitemap_urls:

        norm = normalize_url(url)

        if norm:

            heapq.heappush(
                to_visit,
                (
                    -url_priority_score(
                        norm,
                        0,
                        True
                    ),
                    0,
                    norm
                )
            )

    # Fallback Seed
    heapq.heappush(
        to_visit,
        (
            -url_priority_score(
                start_url
            ),
            0,
            start_url
        )
    )

    # ------------------------------------------
    # MAIN LOOP
    # ------------------------------------------
    while (
        to_visit
        and len(results) < max_pages
    ):

        priority, depth, current_url = (
            heapq.heappop(
                to_visit
            )
        )

        if depth > max_depth:
            continue

        if current_url in visited:
            continue

        if (
            robots
            and not robots.can_fetch(
                "*",
                current_url
            )
        ):
            print(
                f"[ROBOTS BLOCKED] "
                f"{current_url}"
            )
            continue

        visited.add(current_url)

        try:

            print(
                f"Crawling: "
                f"{current_url} "
                f"| score={-priority:.2f}"
            )

            used_playwright = False

            response = httpx.get(
                current_url,
                timeout=15,
                follow_redirects=True,
                headers={
                    "User-Agent":
                    "Mozilla/5.0"
                }
            )

            content_type = (
                response.headers.get(
                    "content-type",
                    ""
                ).lower()
            )

            raw_content = response.text

            # ------------------------------------------
            # XML SUPPORT
            # ------------------------------------------
            if "xml" in content_type:

                soup = BeautifulSoup(
                    raw_content,
                    "xml"
                )

                title = (
                    soup.find("title").text.strip()
                    if soup.find("title")
                    else ""
                )

                is_xml = True

            else:

                soup = BeautifulSoup(
                    raw_content,
                    "html.parser"
                )

                title = (
                    soup.title.string.strip()
                    if (
                        soup.title
                        and soup.title.string
                    )
                    else ""
                )

                is_xml = False

            clean_content = (
                extract_clean_content(
                    raw_content,
                    current_url
                )
            )

            # ------------------------------------------
            # BLOCK PAGE CHECK
            # ------------------------------------------
            if is_block_page(
                clean_content
            ):

                print(
                    f"[BLOCK PAGE SKIPPED] "
                    f"{current_url}"
                )

                continue

            # ------------------------------------------
            # PLAYWRIGHT FALLBACK
            # ------------------------------------------
            if content_is_weak(
                clean_content
            ):

                print(
                    f"Weak content detected. "
                    f"Using Playwright: "
                    f"{current_url}"
                )

                rendered_html = (
                    fetch_rendered_html(
                        current_url
                    )
                )

                if rendered_html:

                    rendered_content = (
                        extract_clean_content(
                            rendered_html,
                            current_url
                        )
                    )

                    if rendered_content:

                        raw_content = rendered_html

                        clean_content = (
                            rendered_content
                        )

                        used_playwright = True

                        soup = BeautifulSoup(
                            rendered_html,
                            "html.parser"
                        )

                        title = (
                            soup.title.string.strip()
                            if (
                                soup.title
                                and soup.title.string
                            )
                            else title
                        )

            if not clean_content:
                continue

            # ------------------------------------------
            # DUPLICATE CHECKS
            # ------------------------------------------
            page_hash = content_hash(
                clean_content
            )

            if (
                page_hash
                in seen_content_hashes
            ):

                print(
                    f"[EXACT DUPLICATE SKIPPED] "
                    f"{current_url}"
                )

                continue

            if is_near_duplicate(
                clean_content,
                seen_pages
            ):

                print(
                    f"[NEAR DUPLICATE SKIPPED] "
                    f"{current_url}"
                )

                continue

            seen_content_hashes.add(
                page_hash
            )

            seen_pages.append(
                clean_content
            )

            # ------------------------------------------
            # LINK DISCOVERY
            # ------------------------------------------
            links = extract_links(
                raw_content,
                current_url,
                is_xml=is_xml
            )

            for link in links:

                if not is_valid_url(
                    link,
                    base_domain
                ):
                    continue

                if link in visited:
                    continue

                if depth + 1 > max_depth:
                    continue

                if (
                    robots
                    and not robots.can_fetch(
                        "*",
                        link
                    )
                ):
                    continue

                if any(
                    u == link
                    for _, _, u in to_visit
                ):
                    continue

                score = (
                    url_priority_score(
                        link,
                        depth + 1,
                        False
                    )
                )

                heapq.heappush(
                    to_visit,
                    (
                        -score,
                        depth + 1,
                        link
                    )
                )

            # ------------------------------------------
            # STORE RESULT
            # ------------------------------------------
            results.append({
    "url": current_url,
    "title": title,
    "content": clean_content,
    "chunk_index": 0,
    "chunk_length": len(clean_content),
    "content_length": len(clean_content),
    "used_playwright": used_playwright,
    "priority_score": -priority,
    "depth": depth,
    "is_duplicate": False
})

        except Exception as e:

            print(
                f"Error crawling "
                f"{current_url}: {e}"
            )

    return results