import trafilatura

from bs4 import BeautifulSoup


def extract_clean_content(
    content,
    url=""
):

    try:

        # ---------------------------------
        # FIRST TRY TRAFILATURA
        # ---------------------------------
        extracted = trafilatura.extract(
            content,
            include_links=False,
            include_images=False,
            include_tables=True
        )

        if extracted:

            extracted = extracted.strip()

            if len(extracted) > 50:
                return extracted

        # ---------------------------------
        # XML FALLBACK
        # ---------------------------------
        soup = BeautifulSoup(
            content,
            "xml"
        )

        text = soup.get_text(
            separator="\n",
            strip=True
        )

        if text:

            text = text.strip()

            if len(text) > 50:
                return text

        return None

    except Exception as e:

        print(
            f"Extraction error for {url}: {e}"
        )

        return None