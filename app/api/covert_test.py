from pathlib import Path;
from pypdf import PdfReader;

pdf_path = Path("report.pdf");
reader = PdfReader(pdf_path);

pages = [];
print(f"Parsing PDF with {len(reader.pages)} pages");

for page_no, page in enumerate(reader.pages, start=1) :

    text = page.extract_text() or "";
    pages.append(f"------Page Number: {page_no}----\n\n Content: \n{text}");

Path("report.md").write_text(data="\n\n".join(pages), encoding="utf-8");