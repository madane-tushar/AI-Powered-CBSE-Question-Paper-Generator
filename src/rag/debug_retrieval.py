"""
Debug script for the RAG pipeline.

Shows which books are indexed in Qdrant, then runs the same steps the app
uses (search, prepare, filter) for a test question. Prints the full text of
every chunk sent to the LLM (so broken words from the PDF are visible) and
finally the streamed answer with its sources.

Usage (from project root):
    python -m src.rag.debug_retrieval "Your question here"
"""
import sys
from collections import Counter

import config
from src.rag.retriever import _client
from src.rag.rag_pipeline import (
    _rewrite_query,
    _search,
    _prepare_chunks,
    _filter_relevant_chunks,
    answer_stream,
)

# Usage (from project root):
#   python -m src.rag.debug_retrieval "Which locker numbers remain open when 100 people toggle the lockers?"

if __name__ == "__main__":
    # --- Step 1: count indexed chunks per book in the Qdrant collection ---
    c = _client()
    off, books = None, Counter()
    while True:
        # Scroll through the collection in batches of 1000 points
        p, off = c.scroll(config.COLLECTION, limit=1000, offset=off, with_payload=["book"], with_vectors=False)
        books.update(x.payload.get("book") for x in p)
        if off is None:
            break
    print("=== Indexed books (chunks) ===")
    for b, n in sorted(books.items(), key=lambda x: str(x[0])):
        print(f"{n:5d}  {b}")

    # --- Step 2: read the test question (CLI argument or a default one) ---
    q = " ".join(sys.argv[1:]) or "Which locker numbers remain open when 100 people toggle the lockers according to the rules in the chapter?"
    print(f"\nQuery: {q}")
    print(f"Rewritten: {_rewrite_query(q)}")

    # --- Step 3: show the active config so runs can be compared ---
    print(f"MIN_SCORE = {config.MIN_SCORE}")
    print(f"LLM_MODEL = {getattr(config, 'LLM_MODEL', getattr(config, 'OLLAMA_MODEL', '?'))}")
    print(f"TEMPERATURE = {getattr(config, 'LLM_TEMPERATURE', '?')}  REPEAT_PENALTY = {getattr(config, 'REPEAT_PENALTY', '?')}  MAX_TOKENS = {getattr(config, 'MAX_TOKENS', '?')}")

    # --- Step 4: run the same retrieval steps the app uses (no hard-coded book filter) ---
    chunks = _search(q)
    chunks = _prepare_chunks(q, chunks)
    chunks = _filter_relevant_chunks(q, chunks)

    # --- Step 5: print every chunk that will be sent to the LLM ---
    print(f"\n=== Chunks sent to the LLM: {len(chunks)} ===")
    for i, r in enumerate(chunks, 1):
        print(f"\n--- [{i}] {r.get('book')} p.{r.get('page')}  score={float(r.get('score', 0.0) or 0.0):.3f}")
        print(r.get("text") or "")   # FULL text, so broken words from the PDF are visible

    # --- Step 6: stream the final answer and show the sources used ---
    print("\n=== Final answer from answer_stream ===")
    for kind, val in answer_stream(q):
        if kind == "token":
            # Answer tokens arrive one by one; flush so they appear live
            print(val, end="", flush=True)
        elif kind == "sources":
            print(f"[sources: {val}]")
    print()