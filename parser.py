import sys
from pathlib import Path
import fitz

def Dpdf_text_parser(pdf_path: Path) -> str:
    """
    Extract text from a PDF file using PyMuPDF.
    Args:
        pdf_path: Path to the PDF file.
    Returns:
        Extracted text as a single string.
    """

    if fitz is None:
        raise ImportError("Please install PyMuPDF to use Dpdf_text_parser.")
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    doc = fitz.open(str(pdf_path))
    pages_text = []
    total_chars = 0
    for i, page in enumerate(doc, start=1):
        txt = page.get_text("text")
        pages_text.append(f"--- PAGE {i} ---\n" + txt)
        total_chars += len(txt)
    
    text = "".join(pages_text)

    if not text.strip():
        raise ValueError("Extracted text is empty. PDF may be scanned.")

    return text

if __name__ == "__main__":

    if len(sys.argv) < 3:
        print("Usage: python parser.py input.pdf output.txt")
        sys.exit(1)
    input_pdf = Path(sys.argv[1])
    output_txt = Path(sys.argv[2])

    if not input_pdf.exists():
        print("Input PDF not found:", input_pdf)
        sys.exit(1)

    text = Dpdf_text_parser(input_pdf)
    output_txt.write_text(text, encoding='utf-8')
    print(f"Saved extracted text to: {output_txt}")