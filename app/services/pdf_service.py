# import pymupdf


# def extract_text_from_pdf(file_path: str):

#     document = pymupdf.open(file_path)

#     extracted_text = ""

#     for page in document:
#         extracted_text += page.get_text()

#     document.close()

#     return extracted_text


# import subprocess
# import tempfile
# import re
# from pathlib import Path


# def extract_text_from_pdf(file_path: str):

#     extracted_pages = []

#     with tempfile.TemporaryDirectory() as temp_dir:

#         output_prefix = str(Path(temp_dir) / "page")

#         # Step 1: Convert PDF pages into images
#         subprocess.run(
#             [
#                 "pdftoppm",
#                 "-png",
#                 "-r", "300",
#                 file_path,
#                 output_prefix
#             ],
#             check=True,
#             capture_output=True
#         )

#         # Step 2: Get generated page images
#         images = list(Path(temp_dir).glob("page-*.png"))

#         # Sort pages numerically
#         images.sort(
#             key=lambda image: int(
#                 re.search(r"-(\d+)\.png$", image.name).group(1)
#             )
#         )

#         # Step 3: Extract text using Tesseract OCR
#         for image in images:

#             result = subprocess.run(
#                 [
#                     "tesseract",
#                     str(image),
#                     "stdout",
#                     "-l", "eng+hin",
#                     "--psm", "4"
#                 ],
#                 capture_output=True,
#                 text=True,
#                 check=True
#             )

#             extracted_pages.append(result.stdout)

#     return "\n\n".join(extracted_pages)



import subprocess
import tempfile
import re
from pathlib import Path


def extract_text_from_pdf(file_path: str):
    # First try extracting the PDF's existing text
    result = subprocess.run(
        ["pdftotext", "-layout", file_path, "-"],
        capture_output=True,
        text=True,
        check=True
    )

    extracted_text = result.stdout

    if extracted_text.strip():
        # Remove Hindi Devanagari characters
        extracted_text = re.sub(
            r"[\u0900-\u097F\uA8E0-\uA8FF]+",
            "",
            extracted_text
        )

        # Remove excessive blank lines
        extracted_text = re.sub(
            r"\n\s*\n\s*\n+",
            "\n\n",
            extracted_text
        )

        # return extracted_text.strip()

        cleaned_lines = []

        for line in extracted_text.splitlines():
            line = re.sub(r"[\u0900-\u097F\uA8E0-\uA8FF]", "", line)

            # Remove leftover symbols from Hindi OCR/text mapping
            line = re.sub(r"[/?-]+", "", line)

            cleaned_lines.append(line.rstrip())

        return "\n".join(cleaned_lines).strip()

    # OCR fallback for scanned PDFs
    extracted_pages = []

    with tempfile.TemporaryDirectory() as temp_dir:
        output_prefix = str(Path(temp_dir) / "page")

        subprocess.run(
            ["pdftoppm", "-png", "-r", "300", file_path, output_prefix],
            check=True,
            capture_output=True
        )

        images = list(Path(temp_dir).glob("page-*.png"))

        images.sort(
            key=lambda image: int(
                re.search(r"-(\d+)\.png$", image.name).group(1)
            )
        )

        for image in images:
            result = subprocess.run(
                [
                    "tesseract",
                    str(image),
                    "stdout",
                    "-l", "eng",
                    "--psm", "4"
                ],
                capture_output=True,
                text=True,
                check=True
            )

            extracted_pages.append(result.stdout)

    return "\n\n".join(extracted_pages)