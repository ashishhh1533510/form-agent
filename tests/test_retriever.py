"""Quick test: does the RAG retriever return relevant chunks?"""

from rag.retriever import retrieve

queries = [
    "how to avoid bias in questions",
    "what makes a good feedback survey",
    "Likert scale design",
]

for q in queries:
    print(f"\n🔍 Query: {q}")
    chunks = retrieve(q, k=2)
    for c in chunks:
        snippet = c["text"][:120].replace("\n", " ")
        print(f"   📄 [{c['source']}] {snippet}...")