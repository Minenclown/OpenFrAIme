# KB-Architektur – Technische Dokumentation

**Datum:** 2026-04-15  
**Zweck:** Vollständige technische Dokumentation für HOW_TO_KB  
**Quelle:** Direkte Code-Analyse aller relevanten Module

---

## 1. Datenbank-Layer (SQLite)

### 1.1 Schema-Übersicht

```
knowledge.db (SQLite mit WAL Mode)
├── schema_version       – Versionshistorie
├── files                – Indextabelle für Dateien
├── file_sections        – Sections pro Datei (Header-basiert)
├── keywords             – Extrahierte Keywords
├── section_keywords      – Many-to-Many Verknüpfung
├── embeddings           – Tracking-Table für ChromaDB-Sync
├── entries              – Journal/Logbook Entries
├── attachments           – Dateianhänge
├── themen               – Themen-Kategorien
├── kontexte             – Kontext-Nummerierung (1, 2, 3...)
├── kategorie            – Kategorien
├── dateien              – Archivierte Dateien
├── zusammenfassungen    – Zusammenfassungen
├── abschnittszahler     – Laufende Nummern pro Kontext
├── scanner_*            – Scanner-Konfiguration und Status
├── circuit_breaker      – Resilience-Pattern
├── task_priority        – Task-Priorisierung
└── retry_history        – Retry-Tracking
```

### 1.2 Core-Tabellen

#### `files` – Datei-Metadaten
```sql
CREATE TABLE files (
    id TEXT PRIMARY KEY,              -- UUID
    file_path TEXT UNIQUE NOT NULL,   -- Absoluter Pfad
    file_name TEXT NOT NULL,          -- Dateiname
    file_category TEXT DEFAULT 'dokumentation',  -- learnings, adr, briefing, projektplanung
    file_type TEXT,                   -- Dateiendung (md, pdf, etc.)
    file_size INTEGER,                -- Bytes
    line_count INTEGER,               -- Zeilenanzahl
    file_hash TEXT NOT NULL,          -- MD5 für Change-Detection
    last_modified TIMESTAMP,          -- mtime
    index_status TEXT DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### `file_sections` – Content-Sections (Header-basiert)
```sql
CREATE TABLE file_sections (
    id TEXT PRIMARY KEY,              -- UUID
    file_id TEXT NOT NULL,            -- FK → files.id
    section_level INTEGER NOT NULL,    -- 1-6 (##, ###, etc.)
    section_header TEXT NOT NULL,      -- Header-Text
    parent_section_id TEXT,            -- FK → file_sections.id (Hierarchie)
    content_preview TEXT,             -- Erste 200 Zeichen
    content_full TEXT,                -- Gesamter Content
    line_start INTEGER,               -- Startzeile
    line_end INTEGER,                 -- Endzeile
    keywords TEXT,                    -- JSON Array [kw1, kw2, ...]
    word_count INTEGER DEFAULT 0,
    file_hash TEXT NOT NULL,          -- MD5 für Delta-Indexierung
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE,
    FOREIGN KEY (parent_section_id) REFERENCES file_sections(id) ON DELETE SET NULL
)
```

#### `embeddings` – ChromaDB-Tracking
```sql
CREATE TABLE embeddings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    section_id TEXT UNIQUE NOT NULL,  -- FK → file_sections.id
    file_id TEXT,                     -- FK → files.id
    model TEXT DEFAULT 'all-MiniLM-L6-v2',
    dimension INTEGER DEFAULT 384,
    embedding_hash TEXT,              -- SHA256 zum Erkennen von Änderungen
    chroma_collection TEXT,            -- Collection-Name (kb_sections)
    chroma_id TEXT,                   – ChromaDB-interner ID
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (section_id) REFERENCES file_sections(id) ON DELETE CASCADE,
    FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE
)
```

### 1.3 `files` vs `file_sections` –的关系

| Aspekt | `files` | `file_sections` |
|--------|---------|-----------------|
| **Granularität** | Pro Datei (1:1) | Pro Header-Section (1:N) |
| **Content** | Metadaten nur | Volltext aller Sections |
| **Änderungsdetection** | via `file_hash` | via `file_hash` + `content_hash` |
| **ChromaDB** | Nein | Ja (eigene Collection) |
| **CASCADE** | Löscht alle Sections | Löscht Keywords |

### 1.4 Indexierung

```sql
-- Indexes für Performance
CREATE INDEX idx_embeddings_section_id ON embeddings(section_id)
CREATE INDEX idx_embeddings_file_id ON embeddings(file_id)
CREATE INDEX idx_embeddings_hash ON embeddings(embedding_hash)
CREATE INDEX idx_section_keywords_section_id ON section_keywords(section_id)
CREATE INDEX idx_section_keywords_keyword_id ON section_keywords(keyword_id)
```

### 1.5 KBConnection – Connection Management

**Datei:** `kb/base/db.py`

```python
class KBConnection:
    """
    Context Manager für SQLite mit Connection Pooling.
    Thread-aware mit WAL Mode Optimierungen.
    """
    PRAGMAS = [
        ("journal_mode", "WAL"),      -- Write-Ahead Logging
        ("synchronous", "NORMAL"),    -- Sicher, aber performant
        ("cache_size", "-64000"),    -- 64MB Cache
        ("foreign_keys", "ON"),      -- Referential Integrity
        ("temp_store", "MEMORY"),    -- Temp Tables in RAM
        ("mmap_size", "268435456"),  -- 256MB Memory-Mapped I/O
    ]
```

**Verwendung:**
```python
with KBConnection(config.db_path) as conn:
    rows = conn.fetchall("SELECT * FROM file_sections")
    conn.commit()
```

---

## 2. ChromaDB-Integration

### 2.1 Initialisierung

**Datei:** `kb/library/knowledge_base/chroma_integration.py`

```python
class ChromaIntegration:
    """
    Singleton für ChromaDB Connection.
    Lazy Loading: Client und Model werden erst bei Erstverwendung geladen.
    """
    _instance: Optional['ChromaIntegration'] = None
    
    def __init__(self, chroma_path: str = None, model_name: str = "all-MiniLM-L6-v2"):
        self.chroma_path = Path(chroma_path)
        self.model_name = model_name
        self._model = None
        self._client = None
    
    @property
    def client(self) -> chromadb.PersistentClient:
        """Lazy-Load: PersistentClient mit anonymized_telemetry=False"""
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=str(self.chroma_path),
                settings=Settings(anonymized_telemetry=False)
            )
        return self._client
    
    @property
    def model(self):
        """Lazy-Load: SentenceTransformer Model"""
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return self._model
```

### 2.2 Embedding-Modell

**Modell:** `sentence-transformers/all-MiniLM-L6-v2`

| Eigenschaft | Wert |
|-------------|------|
| **Dimension** | 384 |
| **Normalization** | L2 (normalize_embeddings=True) |
| **Batch Size** | 32 |
| **Performance** | ~3800 Sentences/sec auf CPU |

### 2.3 Collection-Struktur

**Collection:** `kb_sections`

```python
collection = client.get_or_create_collection(
    name="kb_sections",
    metadata={
        "description": "Knowledge Base Sections Embeddings",
        "embedding_model": "all-MiniLM-L6-v2",
        "dimension": 384
    }
)
```

**Dokument-Struktur in ChromaDB:**

```python
{
    "ids": ["uuid-section-id"],
    "embeddings": [[0.123, -0.456, ...]],  # 384-dim Vektor
    "metadatas": [{
        "file_id": "uuid-file-id",
        "file_path": "/path/to/file.md",
        "section_header": "Header Text",
        "section_level": 2,
        "importance_score": 0.75,
        "keywords": "[\"kw1\", \"kw2\"]"
    }],
    "documents": ["Header | Header | Content Preview | keywords"]  # Max 2000 chars
}
```

### 2.4 Sync: SQLite → ChromaDB

**Flow:**

```
1. BiblioIndexer.index_file()
   ↓ (Markdown parsen, Sections extrahieren)
2. file_sections Tabelle in SQLite befüllt
   ↓ (optional: Plugins)
3. ChromaIntegration.upsert_to_chroma() via EmbeddingPipeline
   ↓
4. ChromaDB kb_sections Collection aktualisiert
```

**Delta-Sync-Logik:**

```python
def _sync_stats(conn):
    sqlite_data = _get_sqlite_sections(conn)  # Alle IDs aus SQLite
    chroma_sections = _get_chroma_sections()  # Alle IDs aus ChromaDB
    
    missing = set(sqlite_data.keys()) - chroma_sections   # In SQLite, fehlt in ChromaDB
    orphans = chroma_sections - set(sqlite_data.keys())   # In ChromaDB, nicht mehr in SQLite
```

**Sync-Commands:**

```bash
kb sync --stats           # Statistiken anzeigen
kb sync --dry-run          # Was würde gemacht
kb sync                   # Delta-Sync (nur fehlende)
kb sync --delete-orphans   # Delta-Sync mit Cleanup
kb sync --full            # Full Re-Sync (delogiert an reembed_all.py)
kb sync --file-id <UUID>  # Einzelne Datei synchen
```

---

## 3. Hybrid Search

### 3.1 Architektur

**Datei:** `kb/library/knowledge_base/hybrid_search.py`

```
Query
  │
  ├─→ Semantic Search (ChromaDB)
  │     └─→ embedding.encode(query)
  │     └─→ collection.query(n_results=100)
  │     └─→ Returns: List[dict] mit semantic_score
  │
  └─→ Keyword Search (SQLite)
        └─→ SQL LIKE queries
        └─→ Returns: List[dict] mit keyword_score
  │
  └─→ Merge & Rank
        └─→ Normalize scores (0-1)
        └─→ Weighted combination
        └─→ Apply boosts (importance, recency)
        └─→ Return: List[SearchResult] sorted by combined_score
```

### 3.2 Gewichtung (60/40)

**SearchConfig Defaults:**

```python
@dataclass
class SearchConfig:
    semantic_weight: float = 0.60   # 60% ChromaDB
    keyword_weight: float = 0.40   # 40% SQLite
    
    semantic_limit: int = 100       # Mehr Results für bessere Qualität
    keyword_limit: int = 100
    
    final_limit: int = 20           # Finale Result-Zahl
    
    # Boosts
    importance_boost: bool = True   # importance_score × combined_score
    recency_boost: bool = False     # (zukünftig)
    keyword_exact_boost: float = 1.5  # Bonus für exakte Wort-Matches
    
    # Normalisierung
    normalize_scores: bool = True   # Auf 0-1 normalisieren
```

### 3.3 Keyword-Suche (SQLite FTS)

**Achtung:** Kein echtes FTS5, sondern LIKE-basiert!

```python
def _keyword_search(self, query: str, limit: int) -> list[dict]:
    terms = [t.strip().lower() for t in query.split() if len(t) > 1]
    
    # LIKE Clauses
    like_clauses = []
    for term in terms:
        like_clauses.append(
            "(content_full LIKE ? OR section_header LIKE ? OR keywords LIKE ?)"
        )
        params.extend([f"%{term}%"] * 3)
    
    sql = f"""
        SELECT id, file_id, file_path, section_header,
               content_preview, content_full, section_level,
               importance_score, keywords
        FROM file_sections
        WHERE {' AND '.join(like_clauses)}
        ORDER BY importance_score DESC
        LIMIT ?
    """
```

**Keyword-Parsing-Fix (Legacy):**

```python
def _parse_keywords(self, keywords_str):
    """2.353 Zeilen haben Comma-separated statt JSON."""
    if not keywords_str:
        return []
    try:
        return json.loads(keywords_str)  # JSON zuerst
    except json.JSONDecodeError:
        return [k.strip() for k in keywords_str.split(',')]  # Fallback: comma-separated
```

### 3.4 Semantic-Suche (ChromaDB)

```python
def _semantic_search(self, query: str, limit: int) -> list[dict]:
    collection = self.chroma.sections_collection
    
    results = collection.query(
        query_texts=[query],
        n_results=limit,
        include=["metadatas", "distances"]
    )
    
    # ChromaDB distance → similarity conversion
    # ChromaDB gibt Cosine Distance (0 = identical, 2 = opposite)
    for i, section_id in enumerate(results['ids'][0]):
        distance = results['distances'][0][i]
        semantic_score = max(0.0, 1.0 - distance)  # 0-1 similarity
```

### 3.5 Kombination und Ranking

```python
def _merge_and_rank(self, semantic_results, keyword_results) -> list[SearchResult]:
    # Dedup by section_id
    result_map = {}
    for r in semantic_results:
        result_map[r['section_id']] = {...}  # semantic_score=..., keyword_score=0
    
    for r in keyword_results:
        if r['section_id'] in result_map:
            result_map[r['section_id']]['keyword_score'] = r['keyword_score']
            result_map[r['section_id']]['source'] = 'hybrid'
        else:
            result_map[r['section_id']] = {...}  # keyword_score=..., semantic_score=0
    
    # Combined Score Calculation
    for sid, data in result_map.items():
        semantic = data['semantic_score']
        keyword = data['keyword_score']
        
        # Normalize if enabled
        semantic = semantic / max_semantic if max_semantic > 0 else 0
        keyword = keyword / max_keyword if max_keyword > 0 else 0
        
        # Weighted combination
        combined = semantic * 0.6 + keyword * 0.4
        
        # Importance boost
        if self.config.importance_boost:
            combined *= (0.5 + data['importance_score'])  # 0.5-1.5 multiplier
        
        data['combined_score'] = combined
    
    return sorted(results, key=lambda x: x.combined_score, reverse=True)[:final_limit]
```

---

## 4. Indexierung

### 4.1 BiblioIndexer – Haupindexer

**Datei:** `kb/indexer.py`

```python
class BiblioIndexer:
    """
    Full indexer mit Plugin-System.
    Context Manager für automatische DB-Cleanup.
    """
    def __init__(self, db_path: str, plugins: List[IndexingPlugin] = None):
        self.db_path = db_path
        self.plugins = plugins or []
        self.indexer = MarkdownIndexer(db_path)
        self.conn = sqlite3.connect(db_path)
```

### 4.2 Markdown Parsing (Header-basiert)

```python
class MarkdownIndexer:
    """
    Parst Markdown-Dateien in Sections.
    Headers (# ## ###) definieren Section-Grenzen.
    """
    HEADER_PATTERN = re.compile(r'^(#{1,6})\s+(.+)$')
    
    def parse_file(self, file_path: Path) -> List[dict]:
        # Stack für Hierarchie
        header_stack = []
        current_section = {...}
        
        for line in lines:
            match = HEADER_PATTERN.match(line)
            if match:
                # Previous Section speichern
                # New Section starten
                # header_stack[:level-1] truncate
```

### 4.3 Keyword-Extraktion

**Stopwords (German):**

```python
STOPWORDS = {
    'der', 'die', 'das', 'und', 'oder', 'mit', 'fuer', 'von', 'auf', 'in', 'zu',
    'ist', 'sind', 'war', 'wurden', 'wird', 'werden', 'kann', 'koennen',
    # ... (38 Stopwords total)
}
```

**Extraktionslogik:**

```python
def _extract_keywords(self, text: str) -> List[str]:
    # 1. Wörter mit 4+ Buchstaben
    words = re.findall(r'\b[a-zA-ZäöüÄÖÜß]{4,}\b', text.lower())
    # 2. Stopwords entfernen
    keywords = [w for w in words if w not in self.STOPWORDS]
    # 3. Top 10 nach Frequency
    return [k for k, _ in Counter(keywords).most_common(10)]
```

### 4.4 Delta-Indexierung

```python
def check_and_update(self, watch_paths: List[str]) -> dict:
    """
    True Delta-Indexierung:
    - file_hash vergleichen
    - Nur geänderte Dateien neuindexieren
    - Entfernte Dateien aus Index löschen
    """
    md_files = {str(f): f for f in path.glob("**/*.md")}
    indexed_files = {row['file_path']: row['file_hash'] for row in cursor}
    
    # New/changed files
    for file_path, abs_path in md_files.items():
        current_hash = self.indexer._hash_file(abs_path)
        
        if file_path not in indexed_files:
            # New file
        elif indexed_files[file_path] != current_hash:
            # Changed file
    
    # Removed files
    for indexed_path in indexed_files:
        if indexed_path not in md_files:
            self.remove_file(indexed_path)
```

### 4.5 Plugin-System

```python
class IndexingPlugin(ABC):
    """Plugins für post-indexing Actions (z.B. ChromaDB)."""
    
    @abstractmethod
    def on_file_indexed(self, file_path: Path, sections: int, file_id: str) -> None:
        pass
    
    @abstractmethod
    def on_file_removed(self, file_path: Path) -> None:
        pass
    
    def on_indexing_complete(self, stats: dict) -> None:
        """Optional: nach Batch-Indexierung."""
        pass
```

---

## 5. Commands (6 Commands)

### 5.1 `index` – Dateien indexieren

**Datei:** `kb/commands/index.py`

```bash
kb index <path> [--recursive] [--force]
```

**Funktionalität:**

- Einzelne Datei oder Verzeichnis
- `--recursive`: Auch Subdirectories
- `--force`: Neuindexierung trotz unchanged hash
- Delta-Indexierung bei unchanged Dateien

**Return-Codes:**

| Code | Bedeutung |
|------|-----------|
| 0 | Erfolg |
| 1 | Path not found oder anderes Problem |

### 5.2 `search` – Hybrid Search

**Datei:** `kb/commands/search.py`

```bash
kb search <query> [--limit N] [--semantic-only] [--keyword-only] [--format short|full]
```

**Flow:**

```python
searcher = HybridSearch(db_path, chroma_path)
results = searcher.search(
    query=query,
    limit=args.limit,
    semantic_only=args.semantic_only,
    keyword_only=args.keyword_only
)

# Fallback bei ChromaDB-Fehler
if not results and not args.semantic_only:
    results = _keyword_fallback(query, config)
```

**Output-Formate:**

```
📄 dateiname.md:50 [0.87] Section Header
📄 dateiname.md:150 [0.65] Another Header

# --format full:
📄 /full/path/to/file.md
   Section: Header Text
   Score: 0.873
   Preview: First 200 chars of content...
```

### 5.3 `sync` – ChromaDB Synchronisation

**Datei:** `kb/commands/sync.py`

```bash
kb sync [--stats] [--dry-run] [--delta] [--full] [--file-id UUID] [--delete-orphans]
```

**Subcommands:**

| Flag | Funktion |
|------|----------|
| `--stats` | Zeigt Sync-Statistiken |
| `--dry-run` | Simulation ohne Änderungen |
| `--delta` | Nur fehlende hinzufügen (default) |
| `--full` | Info: Full Re-Sync braucht reembed_all.py |
| `--file-id` | Einzelne Datei synchen |
| `--delete-orphans` | Verwaiste ChromaDB-Einträge löschen |
| `--batch-size N` | Batch-Size für Embedding (default: 32) |

**Statistiken:**

```
SQLite Sections:        16626
ChromaDB Sections:      16200
Coverage:              97.4%
Missing (in SQLite):   426
Orphans (in ChromaDB):   12
```

### 5.4 `audit` – Integritätscheck

**Datei:** `kb/commands/audit.py`

```bash
kb audit [--output-dir PATH] [--skip-chroma] [--skip-files] [--verbose] [--export-csv FILE]
```

**Checks:**

| Check | Funktion |
|-------|----------|
| `db_integrity` | PRAGMA foreign_keys, Tables/Indexes zählen |
| `schema` | Required Tables vorhanden (files, file_sections, embeddings) |
| `library_paths` | Dateien existieren auf Filesystem |
| `null_paths` | NULL/empty file_path |
| `embeddings_table` | Einträge zählen |
| `chroma_sync` | ChromaDB vs SQLite Count |
| `orphaned_entries` | Sections ohne gültigen file_id |

**Export:**

```bash
kb audit --export-csv issues.csv
```

### 5.5 `ghost` – Neue Dateien finden

**Datei:** `kb/commands/ghost.py`

```bash
kb ghost [--output-dir PATH] [--scan-dirs DIRS] [--extensions EXT] [--dry-run]
         [--exclude-dirs DIRS] [--min-size N] [--max-size N] [--json-output]
```

**Scan-Extensions:**

```python
DEFAULT_EXTENSIONS = {
    '.pdf', '.txt', '.md', '.html', '.xml',
    '.doc', '.docx', '.odt', '.rtf',
    '.epub', '.mobi', '.azw3',
    '.jpg', '.jpeg', '.png', '.tiff', '.webp',
    '.py', '.sh', '.js', '.ts', '.java', '.c', '.cpp', '.go',
    '.json', '.yaml', '.yml', '.csv', '.tsv',
    '.log', '.rst', '.tex',
}
```

**Output:**

```csv
path,name,extension,size,modified,directory
/path/to/file.pdf,file.pdf,.pdf,102400,2026-04-14T10:30:00,/path/to
```

### 5.6 `warmup` – ChromaDB Model vorladen

**Datei:** `kb/commands/warmup.py`

```bash
kb warmup [--verbose] [--timeout N] [--model MODEL] [--check] [--force]
```

**Zweck:** Erste Query sollte nicht 8s langsam sein.

**Flow:**

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
# Dummy encode to trigger actual loading
embeddings = model.encode(
    ["warmup text", "initializing embeddings"],
    normalize_embeddings=True
)
```

**Memory-Check:**

```python
# /proc/meminfo check
MemAvailable: 8GB
# Minimum: 500MB
```

---

## 6. Base-Architektur

### 6.1 KBConfig – Singleton Configuration

**Datei:** `kb/base/config.py`

```python
class KBConfig:
    """
    Singleton für KB Configuration.
    Thread-safe mit Lazy Loading.
    """
    _instance: Optional['KBConfig'] = None
    _lock = threading.Lock()
    
    DEFAULT_BASE = Path.home() / ".openfraime" / "kb"
    
    # Path Properties mit Environment Override
    @property
    def db_path(self) -> Path:
        env = os.getenv("KB_DB_PATH")
        return Path(env) if env else self._base_path / "knowledge.db"
    
    @property
    def chroma_path(self) -> Path:
        env = os.getenv("KB_CHROMA_PATH")
        return Path(env) if env else self._base_path / "chroma_db"
    
    @property
    def library_path(self) -> Path:
        # Default: ~/knowledge/library
        return Path.home() / "knowledge" / "library"
```

**Environment Variables:**

| Variable | Default | Beschreibung |
|----------|---------|--------------|
| `KB_BASE_PATH` | `~/.openfraime/kb` | Root-Verzeichnis |
| `KB_DB_PATH` | `{base}/knowledge.db` | SQLite DB |
| `KB_CHROMA_PATH` | `{base}/chroma_db` | ChromaDB |
| `KB_LIBRARY_PATH` | `~/knowledge/library` | Library-Dateien |
| `KB_WORKSPACE_PATH` | `~/.openfraime/workspace` | Workspace |

### 6.2 KBLogger – Logging

**Datei:** `kb/base/logger.py`

```python
class KBLogger:
    """
    Singleton Logger mit Colored Output.
    Thread-safe mit Logger Cache.
    """
    _initialized: bool = False
    _logger_cache: Dict[str, logging.Logger] = {}
    
    COLORS = {
        'DEBUG': GRAY,
        'INFO': GREEN,
        'WARNING': YELLOW,
        'ERROR': RED,
    }
    
    @classmethod
    def setup_logging(cls, level: int = logging.INFO):
        """Einmalige Initialisierung beim App-Start."""
        formatter = ColoredFormatter(cls._format_str)
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(formatter)
        
        root_logger = logging.getLogger()
        root_logger.setLevel(level)
        root_logger.handlers.clear()
        root_logger.addHandler(handler)
```

### 6.3 BaseCommand – Abstract Base Class

**Datei:** `kb/base/command.py`

```python
class BaseCommand(ABC):
    """
    Abstract Base Class für alle KB Commands.
    
    Subclasses müssen:
    - name: str definieren
    - add_arguments(parser) implementieren
    - _execute() implementieren
    """
    name: str = "base"
    help: str = "Base command"
    
    EXIT_SUCCESS = 0
    EXIT_VALIDATION_ERROR = 1
    EXIT_EXECUTION_ERROR = 2
    EXIT_CLEANUP_ERROR = 3
    
    def run(self, args: argparse.Namespace) -> int:
        """
        Execution Pipeline:
        1. _setup_command_logging()
        2. validate(args)
        3. _execute()
        4. cleanup()
        """
        self._args = args
        self._setup_command_logging()
        
        if not self._run_validation(args):
            return self.EXIT_VALIDATION_ERROR
        
        try:
            return self._execute()
        except KeyboardInterrupt:
            return 130  # Ctrl+C
        except Exception as e:
            log.error(f"Execution failed: {e}")
            return self.EXIT_EXECUTION_ERROR
        finally:
            self._run_cleanup()
```

### 6.4 Command Registration

**Datei:** `kb/commands/__init__.py`

```python
# Decorator für Command-Registrierung
COMMANDS = {}

def register_command(cls):
    """Decorator für BaseCommand subclasses."""
    COMMANDS[cls.name] = cls
    return cls

# Usage:
@register_command
class IndexCommand(BaseCommand):
    name = "index"
    help = "Index files..."
```

---

## 7. Embedding Pipeline

**Datei:** `kb/library/knowledge_base/embedding_pipeline.py`

```python
class EmbeddingPipeline:
    """
    Batch-Processing für Section-Embeddings.
    Cache für inkrementelle Updates.
    """
    def __init__(self, db_path, chroma_path, cache_path, batch_size=32):
        self.cache_path = cache_path  # library/embeddings/cache.json
    
    def run_full(self, limit=None, force_reload=False):
        """
        Full Embedding Pipeline.
        1. Collect sections from SQLite
        2. Batch embed via ChromaIntegration
        3. Upsert to ChromaDB
        4. Update cache
        """
        sections = list(self.get_sections_for_embedding(force_reload=force_reload))
        
        for batch in batches:
            jobs = self.process_batch(batch)  # embed_batch()
            self.upsert_to_chroma(jobs, batch)  # collection.upsert()
            self._save_cache()  # Every 10 batches
```

---

## 8. Daten-Flow Diagramm

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER QUERY                               │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    HybridSearch.search()                         │
│  ┌──────────────────────┐    ┌───────────────────────────────┐  │
│  │   Semantic (60%)      │    │      Keyword (40%)           │  │
│  │   ChromaDB            │    │      SQLite LIKE             │  │
│  │   collection.query()  │    │      content_full LIKE       │  │
│  └──────────┬─────────────┘    └──────────────┬───────────────┘  │
│             │                                   │                │
│             ▼                                   ▼                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Merge & Rank                                  │   │
│  │  - Normalize scores (0-1)                                 │   │
│  │  - Weighted combination (0.6 × sem + 0.4 × kw)           │   │
│  │  - Importance boost (0.5 + importance_score)             │   │
│  │  - Sort by combined_score DESC                            │   │
│  └──────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │  SearchResult[] │
                    │  (max 20)       │
                    └─────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      INDEXING FLOW                               │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   BiblioIndexer.index_file()                    │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ MarkdownIndexer.parse_file()                              │   │
│  │  - HEADER_PATTERN: ^(#{1,6})\s+(.+)$                      │   │
│  │  - Build section hierarchy (header_stack)                  │   │
│  │  - _extract_keywords() aus content                         │   │
│  │  - file_hash = md5(file.read_bytes())                     │   │
│  └───────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              ▼                                   │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ SQLite: files + file_sections + section_keywords           │   │
│  │  - Check if file_hash changed                              │   │
│  │  - DELETE old entries, INSERT new                          │   │
│  │  - CASCADE löscht auch section_keywords                    │   │
│  └───────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              ▼                                   │
│  ┌───────────────────────────────────────────────────────────┐   │
│  │ ChromaIntegration.upsert_to_chroma()                       │   │
│  │  - embed_text() via all-MiniLM-L6-v2                       │   │
│  │  - collection.upsert(ids, embeddings, metadatas, docs)     │   │
│  └───────────────────────────────────────────────────────────┘   │
└─────────────────────────────┬───────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │ ChromaDB        │
                    │ kb_sections     │
                    │ Collection      │
                    └─────────────────┘
```

---

## 9. Key Configuration Paths

| Konfiguration | Pfad |
|--------------|------|
| **Base** | `~/.openfraime/kb/` |
| **Database** | `~/.openfraime/kb/knowledge.db` |
| **ChromaDB** | `~/.openfraime/kb/chroma_db/` |
| **Library** | `~/knowledge/library/` |
| **Workspace** | `~/.openfraime/workspace/` |
| **Ghost Cache** | `~/.knowledge/ghost_cache.json` |
| **Backup** | `~/.knowledge/backup/` |

---

## 10. Embedding-Modell Details

| Property | Value |
|----------|-------|
| **Model Name** | `sentence-transformers/all-MiniLM-L6-v2` |
| **Embedding Dimension** | 384 |
| **Max Sequence Length** | 256 Tokens |
| **Normalization** | L2 (`normalize_embeddings=True`) |
| **Performance** | ~3800 sentences/sec (CPU) |
| **Cache** | `library/embeddings/cache.json` |
| **Batch Size** | 32 (configurierbar) |

---

## 11. Troubleshooting

### ChromaDB Connection Failed

```bash
# Check ChromaDB exists
ls -la ~/.openfraime/kb/chroma_db/

# Repair permissions
chmod 755 ~/.openfraime/kb/chroma_db/

# Reinitialize if corrupted
kb sync --full  # delegates to reembed_all.py
```

### Search Quality Issues

```bash
# Check sync status
kb sync --stats

# Force reembed missing
kb sync --delta

# Check embeddings table
kb audit --checks embeddings_table
```

### Memory Issues (warmup slow)

```bash
# Check available memory
kb warmup --verbose

# Ensure >500MB available
free -m
```

---

*Document generated: 2026-04-15*
*Source: Direct code analysis of `${OPENFRAIME_DATA_HOME}/kb/kb/`*