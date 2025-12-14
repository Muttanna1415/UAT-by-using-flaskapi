"""
script.py
Usage:
    python script.py input.pdf project_name doc_id

Example:
    python script.py test_pdf.pdf test_1 1
"""
import sys
from pathlib import Path

from parser import Dpdf_text_parser
from chroma_interface import insert2chroma


def main():
    if len(sys.argv) < 4:
        print("Usage: python script.py input.pdf PROJECT_NAME DOC_ID")
        raise SystemExit(1)

    pdf_path = Path(sys.argv[1])
    project = sys.argv[2]
    doc_id = sys.argv[3] 

    print("Extracting text from PDF...")
    text = Dpdf_text_parser(pdf_path)
    print("Storing text in ChromaDB...")
    insert2chroma(text, project, doc_id)

if __name__ == "__main__":
    main()
