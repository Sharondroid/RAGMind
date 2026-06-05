def chunk_text(
    content,
    chunk_size=500,
    overlap=100
):

    if not content:
        return []

    sections = content.split("\n\n")

    chunks = []

    current_chunk = ""

    for section in sections:

        section = section.strip()

        if not section:
            continue

        # if adding section still fits chunk
        if len(current_chunk) + len(section) < chunk_size:

            if current_chunk:
                current_chunk += "\n\n" + section
            else:
                current_chunk = section

        else:

            if current_chunk:

                chunks.append(current_chunk)

            # start new chunk
            current_chunk = section

    if current_chunk:
        chunks.append(current_chunk)

    # overlap pass

    final_chunks = []

    for i, chunk in enumerate(chunks):

        if i == 0:

            final_chunks.append(chunk)

        else:

            prev_chunk = chunks[i - 1]

            overlap_text = prev_chunk[-overlap:]

            final_chunks.append(
                overlap_text + "\n\n" + chunk
            )

    return final_chunks