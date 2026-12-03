from app.services.pdf_service import extract_text_from_pdf

text = extract_text_from_pdf("uploads/English-Volcabulary.pdf")

print(text[:3000])
print("\nTotal characters:", len(text))
