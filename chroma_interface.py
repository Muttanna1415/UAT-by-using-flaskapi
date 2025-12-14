import re
import uuid
import json
from tqdm import tqdm
# from sentence_transformers import SentenceTransformer
import chromadb

# Config
# EMBED_MODEL = "all-MiniLM-L6-v2"  # kept for optional local embedding use later
CHUNK_WORDS = 120  #300
OVERLAP_WORDS = 20 # 50
COLLECTION_NAME = "UAT_docs"
PERSIST_DIR = "chroma_db"
BATCH_SIZE = 64

def chunk_text(text, chunk_words=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    """Chunk text into overlapping segments by word count.
    Args:
        text: Full text to be chunked.
        chunk_words: Number of words per chunk.
        overlap: Number of overlapping words between chunks.
    Returns:
        List of text chunks.
    """
    words = text.split()
    if not words:
        raise ValueError("Text is empty or invalid.")
    
    chunks = []
    step = chunk_words - overlap
    
    for start in range(0, len(words), step):
        end = start + chunk_words
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
  
    return chunks

def insert2chroma(text: str, project: str, doc_id: str):
    """
    Insert text into ChromaDB collection in chunks with metadata.
    Args:
        text: Full text to be chunked and stored.
        project: Project name for metadata tagging.
        doc_id: Document identifier for metadata tagging.
    Returns:
        doc_id: The document ID used for storage.
    """
    pages = re.split(r"--- PAGE \d+ ---", text)

    # Initialize ChromaDB client
    client = chromadb.PersistentClient(path=PERSIST_DIR)

    try:
        col = client.get_collection(COLLECTION_NAME)
    except Exception:
        col = client.create_collection(COLLECTION_NAME)

    # Prepare chunks and metadata for insertion
    ids, documents, metadatas = [], [], []
    for p_idx, page in enumerate(pages, start=1):
        page = page.strip()
        if not page:
            continue
        chunks = chunk_text(page)
        for c_idx, chunk in enumerate(chunks):
            uid = f"{doc_id}::p{p_idx}::c{c_idx}::{uuid.uuid4().hex[:8]}"
            ids.append(uid)
            documents.append(chunk)
            metadatas.append({
                "doc_id": doc_id,
                "project": project,
                "page": p_idx,
                "chunk_idx": c_idx
            })

    if not documents:
        raise ValueError("No text chunks were created from the document.")

    # Index chunks into ChromaDB
    print(f"Indexing {len(documents)} chunks for doc_id={doc_id} under project={project} ...")
    for i in tqdm(range(0, len(documents), BATCH_SIZE), desc="Adding to Chroma"):
        sub_docs = documents[i:i+BATCH_SIZE]
        sub_meta = metadatas[i:i+BATCH_SIZE]
        sub_ids = ids[i:i+BATCH_SIZE]
        col.add(documents=sub_docs, metadatas=sub_meta, ids=sub_ids)


    print(f"Done. Indexed {len(documents)} chunks into collection '{COLLECTION_NAME}' at {PERSIST_DIR} with doc_id={doc_id}.")
    return doc_id

def query2chroma(query_text: str, project: str = None, top_k: int = 6):
    """Query the persistent Chroma collection with a natural-language query.
    Args:
        query_text: The natural-language query string.
        project: Optional project name to filter results.
        top_k: Number of top results to return.
    Returns:
        List of matching chunks with metadata and scores.
    """
    
    client = chromadb.PersistentClient(path=PERSIST_DIR)
    try:
        col = client.get_collection(COLLECTION_NAME)
    except Exception:
        raise RuntimeError(f"Collection '{COLLECTION_NAME}' not found in {PERSIST_DIR}.")

    # Set filtering condition for project if provided
    where = {"project": project} if project is not None else None

    # Run Query
    res = col.query(
        query_texts=[query_text],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    # 
    output = []
    docs = res.get("documents", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0] if "distances" in res else [None]*len(docs)
    ids = res.get("ids", [[]])[0] if "ids" in res else [None]*len(docs)

    for idx in range(len(docs)):
        output.append({
            "id": ids[idx],
            "score": float(dists[idx]) if dists and dists[idx] is not None else None,
            "text": docs[idx],
            "meta": metas[idx]
        })
    return output

# def pretty_print_matches(matches):
#     print(json.dumps(matches, indent=2, ensure_ascii=False))

