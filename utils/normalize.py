from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode


def normalize_url(url):

    if not url:
        return url

    parsed = urlparse(url)

    # remove tracking parameters
    query_params = parse_qsl(parsed.query)

    cleaned_query = [
        (k, v)
        for k, v in query_params
        if not k.lower().startswith("utm_")
        and k.lower() not in ["ref", "source", "fbclid", "gclid"]
    ]

    return urlunparse(
        (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            parsed.path.rstrip("/"),
            "",
            urlencode(cleaned_query, doseq=True),
            ""  # remove fragment
        )
    )