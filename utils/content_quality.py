def content_is_weak(content):

    if not content:
        return True

    content = content.strip()

    if len(content) < 800:
        return True

    words = content.split()

    if len(words) < 150:
        return True

    return False