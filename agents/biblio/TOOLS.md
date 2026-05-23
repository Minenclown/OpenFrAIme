# TOOLS.md - Biblio's KB Operations Guide

**Last updated:** 2026-05-13
**Agent:** Biblio — Knowledge Base Guardian
**Status:** ✅ FULLY INDEXED (326 files, 6,448 sections, 6,351 embeddings)

---

## ⚠️ Daily Audit Ergebnis (2026-05-19)

| Metrik | Wert | Status |
|--------|------|--------|
| DB-Größe | 31 MB | ✅ |
| files | 325 | ✅ |
| file_sections | 6,440 | ✅ |
| embeddings | 6,363 | ✅ |
| keywords | 6,479 | ✅ |
| search_index (FTS5) | 6,440 | ✅ |
| ChromaDB | 72 MB | ✅ |
| ChromaDB Einträge | 12,714 | ✅ |
| Ghost-Dateien | 16,704 | ⚠️ (Audit-Skript prüft falsche DB) |
| Backups | 3 (Apr 29, Mai 15, Mai 18) | ✅ |
| Foreign Keys | Deaktiviert | ⚠️ |

### Bekannte Probleme
1. **Audit-Skripte** zeigen auf falsche DB (`~/projects/kb-framework/kb/library/biblio.db` statt `~/.openfraime/kb/knowledge.db`) → `embeddings` wird als 0 angezeigt, Ghost-Scanner meldet 16,704 statt tatsächlicher 0
2. **Ghost-Scanner** findet 16,704 Dateien – aber nur weil er `biblio.db` (0 Einträge) prüft statt `knowledge.db` (325 Dateien)
3. **library/chroma_db/** existiert als veraltete Kopie (184 KB) – Haupt-DB ist `chroma_db/` (72 MB)
4. **Foreign Keys** sind deaktiviert (SQLite-Standard, kein kritischer Fehler)

### Empfohlene Aktionen
- [ ] `kb_full_audit.py` + `kb_ghost_scanner.py`: Hartkodiere `~/.openfraime/kb/knowledge.db` statt `get_default_db_path()`
- [ ] Prüfe ob `library/chroma_db/` noch gebraucht wird (184 KB, evtl. löschen)
- [ ] Optional: `PRAGMA foreign_keys = ON` in Verbindungs-Setup

---

## KB Directory Structure (2026-04-28)

---

## KB Directory Structure (2026-04-28)

```
~/.openfraime/kb/
├── knowledge.db              # SQLite DB (metadata + content + FTS5)
├── chroma_db/                 # ChromaDB (vector embeddings — NOW POPULATED)
│   └── kb_sections/           # 6,351 section embeddings
├── library/                   # Content files (.md, .pdf)
│   ├── agent/                # 34 folders — agent docs, workflows, ADRs
│   └── content/              # 16 folders — external content
└── kb.sh                     # CLI entry point (BROKEN — use Python API)
```

---

## Database Schema (knowledge.db) — 2026-04-29

### `files` table
| Column | Type | Note |
|--------|------|------|
| id | TEXT (UUID) | PK |
| file_path | TEXT UNIQUE | Absolute path |
| file_name | TEXT | File name |
| file_category | TEXT | Auto-categorized |
| file_type | TEXT | md, pdf, etc. |
| file_size | INTEGER | Bytes |
| line_count | INTEGER | |
| file_hash | TEXT | MD5 hash |
| last_indexed | TIMESTAMP | |
| last_modified | TIMESTAMP | |
| index_status | TEXT | 'indexed' |
| content_provider | TEXT | Dr. Georg Wiegand / Lumen |
| content_preview | TEXT | First non-empty line |

### `file_sections` table
| Column | Type | Note |
|--------|------|------|
| id | TEXT (UUID) | PK |
| file_id | TEXT FK | → files(id) |
| file_path | TEXT | Redundant for queries |
| section_level | INTEGER | H1=1, H2=2, etc. |
| section_header | TEXT | Section header |
| parent_section_id | TEXT FK | → file_sections(id) |
| content_preview | TEXT | First 200 chars |
| content_full | TEXT | **FULL CONTENT** ✅ |
| line_start | INTEGER | |
| line_end | INTEGER | |
| keywords | TEXT | JSON array |
| word_count | INTEGER | |
| file_hash | TEXT | |
| last_indexed | TIMESTAMP | |

### `keywords` table
| Column | Type | Note |
|--------|------|------|
| id | TEXT (UUID) | PK |
| keyword | TEXT UNIQUE | Original keyword |
| normalized | TEXT | Lowercase, umlauts replaced |
| category | TEXT | |
| usage_count | INTEGER | |
| last_used | TIMESTAMP | |

### `section_keywords` table
| Column | Type | Note |
|--------|------|------|
| section_id | TEXT FK | → file_sections(id) |
| keyword_id | TEXT FK | → keywords(id) |
| weight | REAL | Default 1.0 |
| position | INTEGER | |

### `embeddings` table
| Column | Type | Note |
|--------|------|------|
| id | INTEGER | PK, AUTOINCREMENT |
| section_id | TEXT UNIQUE | → file_sections(id) |
| file_id | TEXT | → files(id) |
| model | TEXT | 'all-MiniLM-L6-v2' |
| dimension | INTEGER | 384 |
| embedding_hash | TEXT | SHA256 of embedding vector |
| created_at | TIMESTAMP | |

### `search_index` table (FTS5)
| Column | Type | Note |
|--------|------|------|
| section_id | TEXT | PK for FTS5 |
| content | TEXT | Full section content |
| Tokenizer | | unicode61 remove_diacritics 2 |
| Entries | | **6,428** ✅ |

---

## ⚠️ KNOWN ISSUES (Status Update 2026-04-29)

### 1. LLM Backend — RESOLVED
- **Status:** ✅ `sentence-transformers` working with `all-MiniLM-L6-v2`
- **Impact:** Semantic search NOW AVAILABLE via ChromaDB
- **Collection:** `kb_sections` with 6,351 embeddings

### 2. Config Bug — get_default_base_path
- **Status:** Still present in `kb/base/config.py`
- **Impact:** Cannot use KBConfig / HybridSearch via Python API
- **Workaround:** Use direct sqlite3 + chromadb (see Method 3 below)

### 3. CLI Broken — kb.sh crashes
- **Status:** Still present (`llm.py` line 189)
- **Impact:** Cannot use `kb.sh search` or any CLI command
- **Workaround:** Use direct Python API or the new reindex script

---

## How to Search (Current State — 2026-04-29)

### Method 1: Raw SQLite (Content + Metadata) ✅
```python
import sqlite3
conn = sqlite3.connect('${OPENFRAIME_DATA_HOME}/kb/knowledge.db')
# Search titles, categories, keywords, AND content
results = conn.execute("""
    SELECT f.file_path, f.title, fs.section_header, fs.content_full
    FROM files f
    JOIN file_sections fs ON fs.file_id = f.id
    WHERE f.title LIKE '%OpenFraime%'
       OR fs.content_full LIKE '%OpenFraime%'
""").fetchall()
```

### Method 2: FTS5 Full-Text Search ✅
```python
import sqlite3
conn = sqlite3.connect('${OPENFRAIME_DATA_HOME}/kb/knowledge.db')
# FTS5 fast full-text search
results = conn.execute("""
    SELECT fs.file_path, fs.section_header, fs.content_preview
    FROM file_sections fs
    JOIN search_index si ON si.section_id = fs.id
    WHERE search_index MATCH 'OpenFraime'
""").fetchall()
```

### Method 3: Semantic Search via ChromaDB ✅
```python
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
client = chromadb.PersistentClient(path="${OPENFRAIME_DATA_HOME}/kb/chroma_db")
collection = client.get_collection("kb_sections")

# Embed query and search
query_emb = model.encode("How does OpenFraime work?")
results = collection.query(
    query_embeddings=[query_emb.tolist()],
    n_results=5
)
# results['documents'], results['metadatas'], results['distances']
```

### Method 4: Hybrid Search (Manual) ✅
```python
# Combine keyword + semantic results, deduplicate, rerank
# FTS5 for keyword matches + ChromaDB for semantic similarity
```

---

## KB Stats (2026-04-29)

| Metric | Value | Status |
|--------|-------|--------|
| Files indexed | 324 | ✅ |
| Sections | 6,428 | ✅ |
| Sections with content | 6,351 | ✅ |
| Keywords | 6,426 | ✅ |
| Section-Keywords | 44,883 | ✅ |
| ChromaDB collections | 1 | ✅ |
| ChromaDB entries | 6,351 | ✅ |
| FTS5 entries | 6,428 | ✅ |
| Semantic search | Available | ✅ |
| Keyword search | Available (content + metadata) | ✅ |
| Full-text search | Available (FTS5) | ✅ |

---

## Reindexing Commands

### Quick reindex (if needed)
```bash
cd ~/.openfraime/kb
python3 ${OPENFRAIME_DATA_HOME}/agents/biblio/reindex_all.py
```

### Check if file is indexed
```python
import sqlite3
conn = sqlite3.connect('${OPENFRAIME_DATA_HOME}/kb/knowledge.db')
result = conn.execute(
    "SELECT id FROM files WHERE file_path = ?",
    ("/path/to/file.md",)
).fetchone()
```

### Query ChromaDB
```python
import chromadb
client = chromadb.PersistentClient(path="${OPENFRAIME_DATA_HOME}/kb/chroma_db")
collection = client.get_collection("kb_sections")
print(f"Entries: {collection.count()}")
```

---

## Content Provider System

Column `content_provider` in `files` table:
- `Dr. Georg Wiegand` — Health, medical studies, books
- `Lumen` — Projects, agents, workflows, .openfraime/*
- `NULL` — Unassigned

---

## Important Files to Know

| File | Purpose |
|------|---------|
| `reindex_all.py` | Full reindex script (this run) |
| `kb/indexer.py` | Core indexer logic (BiblioIndexer) |
| `kb/framework/chroma_plugin.py` | ChromaDB plugin |
| `kb/framework/embedding_pipeline.py` | Embedding pipeline |
| `kb/base/config.py` | **Has bug — needs fix** |
| `library/` | All content files |
| `knowledge.db` | SQLite metadata + content DB |
| `chroma_db/` | Vector embeddings (now populated) |

---

## Emergency Contacts / Escalation

- **Config bug** → Softaware or Lumen
- **Indexer content bug** → Softaware
- **ChromaDB issues** → Check disk space, check embeddings model
- **Missing files** → Run audit, report to Lumen

---

_This file is Biblio's operational bible. Update when KB changes._
