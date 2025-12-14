# Automatic UAT Software

An AI-powered tool that automates **User Acceptance Testing (UAT)** by:
- Extracting text from requirement PDFs.
- Storing parsed content in a **vector database (ChromaDB)**.
- Enabling natural language search for relevant UAT information.

---

## 🚀 Features
- Upload and parse PDF requirement documents.
- Automatic text extraction using **PyMuPDF**.
- Chunked text storage with **ChromaDB Default**.
- Fast similarity search using **ChromaDB**.
- Simple web interface built with **Flask**.

---

## ⚙️ Installation
- Intall and setup python prior to running this.
```bash
git https://github.com/nobleaustine/vAIdya_IQVIA.git
cd vAIdya_IQVIA
pip install -r requirements.txt
```
install ollama
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve
ollama pull llama2
```
---

## ▶️ Usage
```bash
python app.py
```
-  Running on http://127.0.0.1:5000/

### Attach Data
- Upload a PDF file.
- Enter a Project Name and optional Document Number.
- The text will be extracted, chunked, embedded, and stored in ChromaDB.

### Query Data
- Select Query Data mode.
- Enter the same Project Name.
- Type a natural-language question like “What are the acceptance criteria for login?”.
- Get top relevant text chunks from the stored documents.
---