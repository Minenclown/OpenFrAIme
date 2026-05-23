# ARCHITEKTUR-BERICHT - Specialista KB
**Datum:** 2026-04-15
**Erstellt von:** Sir Stern 🔍
**Zweck:** Aktuellen Stand dokumentieren für Planung

---

## Zusammenfassung

| Komponente | Status | Details |
|------------|--------|---------|
| **Commands** | ✅ Existieren | 5 Commands (audit, ghost, sync, warmup, index) |
| **Base (Singletons)** | ✅ Existieren | KBConfig, KBLogger, KBConnection, BaseCommand |
| **Indexer** | ✅ Funktional | BiblioIndexer mit Plugin-System |
| **Search** | ✅ Existiert | hybrid_search.py in library/knowledge_base/ |
| **ChromaDB** | ✅ Integriert | chroma_integration.py |

**Fazit:** Alle gesuchten Komponenten existieren. Keine "fehlenden" Komponenten gefunden.

---

## 1. Commands (`kb/kb/commands/`)

### 1.1 Commands Übersicht

| Command | Datei | Status | Funktion |
|---------|-------|--------|----------|
| `audit` | `commands/audit.py` | ✅ | Vollständiger Audit der KB |
| `ghost` | `commands/ghost.py` | ✅ | Ghost-File Scanner |
| `sync` | `commands/sync.py` | ✅ | ChromaDB Delta-Sync |
| `warmup` | `commands/warmup.py` | ✅ | Embedding Warmup |
| `index` | `commands/index.py` | ✅ | File/Directory Indexing |

### 1.2 Command-Registry (`commands/__init__.py`)

```python
# Automatische Registrierung via @register_command Decorator
_COMMAND_REGISTRY: Dict[str, Type['BaseCommand']] = {}

# Geladene Commands:
- SyncCommand
- AuditCommand
- GhostCommand
- WarmupCommand
- IndexCommand
```

### 1.3 BaseCommand (`base/command.py`)

```python
class BaseCommand(ABC):
    name: str = "base"
    help: str = "Base command"
    
    # Exit Codes:
    EXIT_SUCCESS = 0
    EXIT_VALIDATION_ERROR = 1
    EXIT_EXECUTION_ERROR = 2
    EXIT_CLEANUP_ERROR = 3
    
    # Methoden:
    - add_arguments(parser)
    - _execute() -> int
    - validate()
    - cleanup()
    - get_config() / get_logger() / get_db()
```

---

## 2. Base / Singletons (`kb/kb/base/`)

### 2.1 KBConfig (`base/config.py`)

```python
class KBConfig:
    _instance: Optional['KBConfig'] = None  # Singleton
    _lock = threading.Lock()                  # Thread-safe
    
    DEFAULT_BASE = Path.home() / ".openfraime" / "kb"
    
    # Properties:
    - db_path          # SQLite DB
    - chroma_path      # ChromaDB
    - library_path     # Content Library
    - logs_path        # Log Directory
    
    # Environment Override:
    KB_BASE_PATH, KB_DB_PATH, KB_CHROMA_PATH, KB_LIBRARY_PATH
```

**Status:** ✅ Singleton mit Thread-Safety, Lazy Loading, Environment-Override

### 2.2 KBLogger (`base/logger.py`)

**Status:** ✅ Existiert (nicht im Detail geprüft)

### 2.3 KBConnection (`base/db.py`)

```python
class KBConnection:
    # Context Manager für SQLite
    # Error Handling: KBConnectionError
```

**Status:** ✅ Existiert mit Error Handling

### 2.4 BaseCommand (`base/command.py`)

```python
class BaseCommand(ABC):
    # Decorator: @register_command
    # Mandatory: name, help, add_arguments(), _execute()
```

**Status:** ✅ Abstrakte Basisklasse mit Registry-Pattern

---

## 3. Indexer (`kb/kb/indexer.py`)

### 3.1 BiblioIndexer (`kb/kb/indexer.py:234`)

```python
class BiblioIndexer:
    def __init__(self, db_path: str, plugins: List[IndexingPlugin] = None)
    
    # Hauptmethoden:
    - index_file(file_path: Path) -> int
    - index_directory(dir_path: str, recursive: bool) -> dict
    - check_and_update(watch_paths: List[str]) -> dict
    - remove_file(file_path: str) -> bool
    - full_reindex(root_paths: List[str]) -> dict
    
    # Plugin-System:
    - IndexingPlugin (ABC)
    - on_file_indexed()
    - on_file_removed()
    - on_indexing_complete()
```

### 3.2 ChromaDBPlugin (Beispiel-Implementation)

```python
class ChromaDBPlugin(IndexingPlugin):
    # Integration mit ChromaDB für Embeddings
```

**Status:** ✅ Funktional mit Plugin-Architektur

---

## 4. Search (`library/knowledge_base/`)

### 4.1 hybrid_search.py

```python
class HybridSearch:
    def search(query, limit, semantic_only, keyword_only) -> list[SearchResult]
    def search_with_filters(...) -> list[SearchResult]
    def search_semantic(...) -> list[SearchResult]
    def search_keyword(...) -> list[SearchResult]

# Funktionen:
def search(query: str, **kwargs) -> list[SearchResult]
```

**Status:** ✅ Existiert und ist funktional

### 4.2 ChromaDB Integration (`chroma_integration.py`)

```python
class ChromaIntegration:
    # Wrapper für ChromaDB
    # Embedding-Modell: sentence-transformers/all-MiniLM-L6-v2
    # Dimensionality: 384
```

**Status:** ✅ Existiert

---

## 5. ChromaDB Integration

### 5.1 ChromaDB Location

| Location | Größe | Status |
|----------|-------|--------|
| `${OPENFRAIME_DATA_HOME}/kb/chroma_db/` | ~224 MB | ✅ Aktiv |
| `${OPENFRAIME_DATA_HOME}/kb/library/chroma_db/` | ~166 MB | ⚠️ Secondary? |

### 5.2 ChromaDB Nutzung

```python
# In sync.py:
from sentence_transformers import SentenceTransformer

def embed_texts(texts: list, model_name: str = "all-MiniLM-L6-v2"):
    model = SentenceTransformer(model_name)
    embeddings = model.encode(texts, ...)
    return embeddings.tolist()
```

**Status:** ✅ In Commands integriert

---

## 6. Directory-Struktur

```
~/.openfraime/kb/
├── kb/                          # Haupt-Package
│   ├── __main__.py              # CLI Entry Point
│   ├── indexer.py               # BiblioIndexer + MarkdownIndexer
│   ├── config.py
│   ├── base/                    # Core Singletons
│   │   ├── __init__.py
│   │   ├── command.py           # BaseCommand
│   │   ├── config.py            # KBConfig
│   │   ├── db.py                # KBConnection
│   │   └── logger.py            # KBLogger
│   ├── commands/                # CLI Commands
│   │   ├── __init__.py          # Registry
│   │   ├── audit.py
│   │   ├── ghost.py
│   │   ├── index.py
│   │   ├── sync.py
│   │   └── warmup.py
│   ├── library/                 # Biblio/Library
│   │   ├── biblio.py
│   │   └── ...
│   └── obsidian/               # Obsidian Integration
├── library/                     # Content + Knowledge Base
│   ├── knowledge_base/
│   │   ├── hybrid_search.py     # ✅ Search existiert hier!
│   │   ├── chroma_integration.py
│   │   └── embedding_pipeline.py
│   ├── chroma_db/               # Secondary ChromaDB
│   └── ...
├── scripts/                     # Standalone Scripts
│   ├── kb_full_audit.py
│   ├── kb_ghost_scanner.py
│   ├── kb_warmup.py
│   └── sync_chroma.py
├── chroma_db/                   # Primary ChromaDB (~224 MB)
└── knowledge.db                 # SQLite (~185 MB)
```

---

## 7. Known Issues (aus previous Reports)

### 7.1 Aus Phase 2 Report (2026-04-14)

| Issue | Priorität | Status |
|-------|-----------|--------|
| embed_sections.py hardcoded paths | P0 | ⚠️ Nicht in base/commands behoben |
| sync_chroma.py unhandled import | P1 | ⚠️ Script existiert, nicht in Commands |
| Ghost Scanner hardcoded paths | P1 | ⚠️ Script existiert in scripts/, nicht commands/ |
| embedding_pipeline pseudo-hash | P1 | ⚠️ Existiert in library/knowledge_base/ |

### 7.2 Commands Status

| Command | Vollständig? | Anmerkung |
|---------|--------------|-----------|
| audit | ✅ | Vollständig |
| ghost | ✅ | Vollständig |
| sync | ✅ | Vollständig |
| warmup | ✅ | Vollständig |
| index | ✅ | Vollständig |

**Search Command:** ❌ Existiert NICHT als Command!

```
# Was Specialista sucht:
kb search "query"    ❌ COMMAND FEHLT

# Was existiert:
from library.knowledge_base.hybrid_search import search
search("query")      ✅ Funktion existiert, aber kein CLI Command
```

---

## 8. Fakten-Checkliste

### ✅ Was existiert:

- [x] `kb/kb/commands/audit.py` - AuditCommand
- [x] `kb/kb/commands/ghost.py` - GhostCommand
- [x] `kb/kb/commands/sync.py` - SyncCommand
- [x] `kb/kb/commands/warmup.py` - WarmupCommand
- [x] `kb/kb/commands/index.py` - IndexCommand
- [x] `kb/kb/base/command.py` - BaseCommand ABC
- [x] `kb/kb/base/config.py` - KBConfig Singleton
- [x] `kb/kb/base/db.py` - KBConnection
- [x] `kb/kb/base/logger.py` - KBLogger
- [x] `kb/kb/indexer.py` - BiblioIndexer (Plugin-System)
- [x] `kb/kb/base/command.py` - @register_command Decorator
- [x] `library/knowledge_base/hybrid_search.py` - search() Funktion
- [x] `library/knowledge_base/chroma_integration.py` - ChromaDB Wrapper

### ❌ Was fehlt (im Command-Sinne):

- [ ] `kb/kb/commands/search.py` - SearchCommand (KEIN CLI Command für Search!)

### ⚠️ Inkonsistenzen:

- Ghost-Scanner existiert in `scripts/kb_ghost_scanner.py` UND als `commands/ghost.py`
- Sync-Chroma existiert in `scripts/sync_chroma.py` UND als `commands/sync.py`
- Hybrid Search ist nur als Library-Funktion, kein Command

---

## 9. Empfehlungen für Specialista

### 9.1 Search Command erstellen

```python
# kb/kb/commands/search.py (FEHLT - muss erstellt werden)
@register_command
class SearchCommand(BaseCommand):
    name = "search"
    help = "Search the knowledge base"
    
    def add_arguments(self, parser):
        parser.add_argument('query', help='Search query')
        parser.add_argument('--limit', type=int, default=20)
        parser.add_argument('--semantic-only', action='store_true')
        parser.add_argument('--keyword-only', action='store_true')
    
    def _execute(self) -> int:
        from kb.library.knowledge_base.hybrid_search import search
        results = search(self._args.query, limit=self._args.limit)
        # ... output
```

### 9.2 Duplikation auflösen

| Script | Ort | Command | Aktion |
|--------|-----|---------|--------|
| `kb_ghost_scanner.py` | `scripts/` | `ghost` | scripts/ → ARCHIV/, Command behalten |
| `sync_chroma.py` | `scripts/` | `sync` | scripts/ → ARCHIV/, Command behalten |

### 9.3 Backup-Bereinigung

| Verzeichnis | Größe | Aktion |
|-------------|-------|--------|
| `backup_20260413_*` | ~440 MB | → ARCHIV/ |
| `backups/` | ~1.1 GB | Prüfen, alte → ARCHIV/ |

---

**Ende des Berichts**

*Sir Stern 🔍 - Fakten, keine Interpretation.*