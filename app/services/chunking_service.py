import re


# Actual section headings from your PDF
SECTION_HEADINGS = {
    1: "Everyday Words",
    2: "Daily Conversation and Office Communication",
    3: "Work and Task Words",
    4: "Interview and Behavioural Words",
    5: "Words for Explaining Technical / Backend Work",
    6: "Useful Connecting Words and Phrases",
    7: "Additional Useful Words"
}


def split_text_into_chunks(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50
):
    """
    Original line-based chunking function.
    Retained for backward compatibility.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap")

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    chunks = []
    current_chunk = []
    current_length = 0

    for line in lines:

        # Handle unusually long lines
        if len(line) > chunk_size:
            if current_chunk:
                chunks.append("\n".join(current_chunk))
                current_chunk = []
                current_length = 0

            for start in range(0, len(line), chunk_size - chunk_overlap):
                chunks.append(line[start:start + chunk_size])

            continue

        line_length = len(line) + 1

        if current_chunk and current_length + line_length > chunk_size:

            chunks.append("\n".join(current_chunk))

            overlap_lines = []
            overlap_length = 0

            for previous_line in reversed(current_chunk):

                previous_length = len(previous_line) + 1

                if overlap_length + previous_length > chunk_overlap:
                    break

                overlap_lines.insert(0, previous_line)
                overlap_length += previous_length

            current_chunk = overlap_lines
            current_length = overlap_length

        current_chunk.append(line)
        current_length += line_length

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks



def split_text_into_section_chunks(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50
):
    """
    Create section-aware chunks when recognized headings exist.
    Otherwise, use normal text chunking.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap")

    sections = []
    current_section = None
    current_lines = []

    heading_lookup = {
        name.lower(): number
        for number, name in SECTION_HEADINGS.items()
    }

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        match = re.match(r"^\s*(\d+)\.\s+(.+?)\s*$", line)

        if match:

            heading_text = match.group(2).strip()
            section_number = heading_lookup.get(heading_text.lower())

            if section_number is not None:

                if current_section is not None:
                    sections.append({
                        "section_number": current_section["section_number"],
                        "section_name": current_section["section_name"],
                        "text": "\n".join(current_lines)
                    })

                current_section = {
                    "section_number": section_number,
                    "section_name": SECTION_HEADINGS[section_number]
                }

                current_lines = []
                continue

        if current_section is not None:
            current_lines.append(line)

    if current_section is not None:
        sections.append({
            "section_number": current_section["section_number"],
            "section_name": current_section["section_name"],
            "text": "\n".join(current_lines)
        })

    section_chunks = []

    # Fallback for PDFs without recognized section headings
    if not sections:

        chunks = split_text_into_chunks(
            text,
            chunk_size,
            chunk_overlap
        )

        for index, chunk in enumerate(chunks):
            section_chunks.append({
                "section_number": 0,
                "section_name": "General Content",
                "chunk_index": index,
                "text": chunk
            })

        return section_chunks

    # Normal section-aware chunking
    for section in sections:

        chunks = split_text_into_chunks(
            section["text"],
            chunk_size,
            chunk_overlap
        )

        for index, chunk in enumerate(chunks):

            section_chunks.append({
                "section_number": section["section_number"],
                "section_name": section["section_name"],
                "chunk_index": index,
                "text": chunk
            })

    return section_chunks