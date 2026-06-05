def classify_page(url, title="", content=""):
    text = f"{url} {title} {content}".lower()

    rules = {
        "faq": ["faq", "frequently asked", "questions"],
        "pricing": ["pricing", "plans", "subscription"],
        "product": ["product", "service", "features"],
        "about": ["about", "company", "our story"],
        "support": ["support", "help center", "documentation"],
        "blog": ["blog", "news", "article"]
    }

    for page_type, keywords in rules.items():
        for keyword in keywords:
            if keyword in text:
                return page_type

    return "general"