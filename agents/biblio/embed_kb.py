#!/usr/bin/env python3
"""Embed all file_sections into ChromaDB kb_sections collection."""

import sqlite3
import time
import json
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# Config
DB_PATH = "${OPENFRAIME_DATA_HOME}/kb/knowledge.db"
CHROMA_PATH = "${OPENFRAIME_DATA_HOME}/kb/chroma_db"
COLLECTION_NAME = "kb_sections"
MODEL_NAME = "all-MiniLM-L6-v2"
BATCH_SIZE = 100
LOG_EVERY_N = 500

print(f"[{time.strftime('%H:%M:%S')}] Starting embedding pipeline")
print(f"Model: {MODEL_NAME}, Batch size: {BATCH_SIZE}")

t0 = time.time()

# Load model
print(f"[{time.strftime('%H:%M:%S')}] Loading embedding model...")
model = SentenceTransformer(MODEL_NAME)
embedding_dim = 384
print(f"[{time.strftime('%H:%M:%S')}] Model loaded.")

# Connect to ChromaDB
client = chromadb.PersistentClient(path=CHROMA_PATH)
# Recreate collection (empty start)
try:
    client.delete_collection(COLLECTION_NAME)
    print(f"Deleted existing collection '{COLLECTION_NAME}'")
except Exception:
    pass
collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"description": "Knowledge base file sections", "embedding_dimension": embedding_dim}
)
print(f"[{time.strftime('%H:%M:%S')}] Collection '{COLLECTION_NAME}' ready.")

# Read all sections from SQLite
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute("SELECT id, file_id, section_header, content_preview FROM file_sections")
rows = cur.fetchall()
total = len(rows)
print(f"[{time.strftime('%H:%M:%S')}] Fetched {total} sections from SQLite.")

# Track state
successful = 0
failed = []
batches_processed = 0

ids_batch = []
texts_batch = []
metadatas_batch = []

for i, row in enumerate(rows):
    try:
        section_id = row["id"]
        file_id = row["file_id"]
        header = row["section_header"] or ""
        preview = row["content_preview"] or ""

        # Build embedding text
        text = f"{header}\n{preview}".strip()
        if not text:
            text = "(empty section)"

        ids_batch.append(str(section_id))
        texts_batch.append(text)
        metadatas_batch.append({
            "file_id": file_id,
            "section_header": header,
            "content_preview": preview[:500] if preview else ""
        })

    except Exception as e:
        failed.append({"id": row["id"], "error": str(e)})

    # Flush batch when full
    if len(ids_batch) >= BATCH_SIZE:
        try:
            embeddings = model.encode(texts_batch, show_progress_bar=False)
            collection.add(
                ids=ids_batch,
                embeddings=embeddings.tolist(),
                documents=texts_batch,
                metadatas=metadatas_batch
            )
            successful += len(ids_batch)
            batches_processed += 1
        except Exception as e:
            failed.append({"batch_start_id": ids_batch[0], "error": str(e)})
            print(f"[{time.strftime('%H:%M:%S')}] BATCH ERROR starting id={ids_batch[0]}: {e}")

        ids_batch = []
        texts_batch = []
        metadatas_batch = []

        # Progress log
        if successful % LOG_EVERY_N == 0 or successful % LOG_EVERY_N >= BATCH_SIZE:
            print(f"[{time.strftime('%H:%M:%S')}] Progress: {successful}/{total} sections embedded ({batches_processed} batches)")

# Flush remaining
if ids_batch:
    try:
        embeddings = model.encode(texts_batch, show_progress_bar=False)
        collection.add(
            ids=ids_batch,
            embeddings=embeddings.tolist(),
            documents=texts_batch,
            metadatas=metadatas_batch
        )
        successful += len(ids_batch)
    except Exception as e:
        failed.append({"batch_start_id": ids_batch[0], "error": str(e)})
        print(f"[{time.strftime('%H:%M:%S')}] FINAL BATCH ERROR: {e}")

conn.close()

elapsed = time.time() - t0

# Final stats
print(f"\n{'='*50}")
print(f"EMBEDDING COMPLETE")
print(f"{'='*50}")
print(f"Total sections in DB:    {total}")
print(f"Successfully embedded:   {successful}")
print(f"Failed:                  {len(failed)}")
print(f"Batches processed:       {batches_processed}")
print(f"ChromaDB collection count: {collection.count()}")
print(f"Total time:              {elapsed:.1f}s")
print(f"Speed:                   {successful/elapsed:.1f} sections/sec")

# ChromaDB size
import os
chroma_size = os.path.getsize(CHROMA_PATH + "/chroma.sqlite3")
print(f"ChromaDB file size:      {chroma_size / 1024 / 1024:.2f} MB")

if failed:
    print(f"\nFailed items ({len(failed)}):")
    for f in failed[:20]:
        print(f"  {f}")

# Save report
report = {
    "total": total,
    "successful": successful,
    "failed_count": len(failed),
    "failed": failed[:50],
    "elapsed_seconds": round(elapsed, 1),
    "sections_per_second": round(successful/elapsed, 1),
    "chroma_db_size_mb": round(chroma_size / 1024 / 1024, 2),
    "collection_count": collection.count()
}
with open("${OPENFRAIME_DATA_HOME}/agents/biblio/embed_report.json", "w") as f:
    json.dump(report, f, indent=2)
print(f"\nReport saved to embed_report.json")
