"""
infer.py
Usage:
    python infer.py project_name "your query text" top_K

Example:
    python infer.py test_1 "acceptance criteria for login" 8
"""
import sys
from chroma_interface import query2chroma
import json 

def main():
    if len(sys.argv) < 4:
        print("Usage: infer.py project_name \"your query text\" top_K")
        raise SystemExit(1)

    project = sys.argv[1]
    query_text = sys.argv[2]
    top_k = int(sys.argv[3])

    try:
        matches = query2chroma(query_text, project=project, top_k=top_k)
    except Exception as e:
        print("Query failed:", str(e))
        raise SystemExit(1)

    print(json.dumps(matches, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
