def is_block_page(content):

    content = content.lower()

    indicators = [
        "verifying your connection",
        "enable javascript and cookies",
        "checking your browser",
        "verify you are human",
        "access denied",
        "captcha",
        "attention required",
        "unusual traffic",
        "cloudflare"
    ]

    return any(
        phrase in content
        for phrase in indicators
    )