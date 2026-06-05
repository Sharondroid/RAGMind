from bs4 import BeautifulSoup


def extract_xml_content(xml_text):

    soup = BeautifulSoup(
        xml_text,
        "xml"
    )

    text_parts = []

    for tag in soup.find_all():

        text = tag.get_text(
            strip=True
        )

        if text:
            text_parts.append(text)

    return "\n".join(text_parts)