#!/usr/bin/env python3
"""
Complete KB Reindexing Script
- Migrates database schema
- Reindexes all Markdown files with full content
- Generates embeddings via sentence-transformers
- Stores embeddings in ChromaDB

Run: python3 ~/.openfraime/kb/reindex_all.py
"""

import sqlite3
import hashlib
import json
import re
import uuid
import logging
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter
from typing import List, Optional
import threading
import time

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('${OPENFRAIME_DATA_HOME}/kb/reindex.log', mode='w')
    ]
)
logger = logging.getLogger(__name__)

# Paths
KB_ROOT = Path('${OPENFRAIME_DATA_HOME}/kb')
DB_PATH = KB_ROOT / 'knowledge.db'
CHROMA_PATH = KB_ROOT / 'chroma_db'
LIBRARY_AGENT = KB_ROOT / 'library' / 'agent'
LIBRARY_CONTENT = KB_ROOT / 'library' / 'content'

# Configuration
MAX_CONTENT_PREVIEW = 200
BATCH_SIZE = 64

# Stopwords
STOPWORDS = {
    'der', 'die', 'das', 'und', 'oder', 'mit', 'fuer', 'von', 'auf', 'in', 'zu',
    'ist', 'sind', 'war', 'wurden', 'wird', 'werden', 'kann', 'koennen',
    'eine', 'einer', 'einem', 'einen', 'als', 'an', 'auch', 'bei', 'bis',
    'durch', 'hat', 'nach', 'nicht', 'nur', 'ob', 'oder', 'sich',
    'sie', 'sind', 'so', 'sowie', 'um', 'unter', 'von', 'vor', 'wenn',
    'wie', 'wird', 'noch', 'schon', 'sehr', 'wurde', 'wurden', 'sein',
    'the', 'and', 'or', 'with', 'for', 'of', 'on', 'at', 'to', 'is', 'are',
    'was', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did',
    'will', 'would', 'could', 'should', 'may', 'might', 'must', 'shall',
    'can', 'this', 'that', 'these', 'those', 'a', 'an', 'it', 'its',
}

HEADER_PATTERN = re.compile(r'^(#{1,6})\s+(.+)$')


def _hash_file(file_path: Path) -> str:
    """Calculate MD5 hash of file."""
    return hashlib.md5(file_path.read_bytes()).hexdigest()


def _extract_keywords(text: str) -> List[str]:
    """Extract keywords from text."""
    words = re.findall(r'\b[a-zA-ZäöüÄÖÜß]{4,}\b', text.lower())
    keywords = [w for w in words if w not in STOPWORDS]
    return [k for k, _ in Counter(keywords).most_common(10)]


def _normalize_keyword(keyword: str) -> str:
    """Normalize keyword (lowercase, replace umlauts)."""
    normalized = keyword.lower()
    for k, v in {'ae': 'ae', 'oe': 'oe', 'ue': 'ue', 'ss': 'ss',
                 'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}.items():
        normalized = normalized.replace(k, v)
    return normalized


def _categorize_file(path: Path) -> str:
    """Categorize file based on path/name."""
    name = path.name.lower()
    parent = path.parent.name.lower()
    path_str = str(path).lower()

    if 'learnings' in parent or 'learning' in name:
        return 'learnings'
    elif 'adr' in name or 'architecture' in parent:
        return 'adr'
    elif 'briefing' in name:
        return 'briefing'
    elif 'projektplanung' in path_str:
        return 'projektplanung'
    elif 'health' in parent or 'gesundheit' in parent:
        return 'health'
    elif 'audit' in parent:
        return 'audit'
    elif 'daily_logs' in parent or 'log' in parent:
        return 'logs'
    elif 'research' in parent:
        return 'research'
    elif 'solution' in parent:
        return 'solutions'
    elif 'dokumentation' in parent or 'documentation' in parent:
        return 'dokumentation'
    elif 'workflow' in parent:
        return 'workflows'
    elif 'template' in parent:
        return 'templates'
    elif 'content' in path_str:
        return 'content'
    return 'dokumentation'


def parse_file(file_path: Path) -> List[dict]:
    """Parse a MD file into sections."""
    sections = []
    header_stack = []
    current_section = {
        'header': None,
        'level': 0,
        'content': [],
        'line_start': 1,
        'parent_header': None,
        'parent_level': 0
    }

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='latin-1') as f:
                lines = f.readlines()
        except Exception as e:
            logger.warning(f"Cannot read {file_path}: {e}")
            return []

    for i, line in enumerate(lines, 1):
        match = HEADER_PATTERN.match(line)
        if match:
            if current_section['header']:
                sections.append(_build_section(current_section, file_path, i - 1))

            level = len(match.group(1))
            header_text = match.group(2).strip()
            header_stack = header_stack[:level - 1]
            parent_header = header_stack[-1][1] if header_stack else None
            parent_level = header_stack[-1][0] if header_stack else 0
            header_stack.append((level, header_text))

            current_section = {
                'header': header_text,
                'level': level,
                'content': [],
                'line_start': i,
                'parent_header': parent_header,
                'parent_level': parent_level
            }
        else:
            current_section['content'].append(line)

    if current_section['header']:
        sections.append(_build_section(current_section, file_path, len(lines)))

    return sections


def _build_section(section_data: dict, file_path: Path, line_end: int) -> dict:
    """Build a section data record."""
    content = ''.join(section_data['content'])
    keywords = _extract_keywords(content)

    return {
        'file_path': str(file_path),
        'section_header': section_data['header'],
        'section_level': section_data['level'],
        'parent_header': section_data['parent_header'],
        'content_full': content,
        'content_preview': content[:MAX_CONTENT_PREVIEW] + '...' if len(content) > MAX_CONTENT_PREVIEW else content,
        'line_start': section_data['line_start'],
        'line_end': line_end,
        'word_count': len(content.split()),
        'keywords': keywords,
        'file_hash': _hash_file(file_path)
    }


def migrate_database(db_path: Path):
    """Migrate database to full schema with all tables."""
    logger.info("=== Migrating database schema ===")

    # Open fresh connection with foreign keys off
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = OFF")
    conn.commit()

    # Drop all existing tables
    cursor.execute("SELECT name, type FROM sqlite_master WHERE type IN ('table', 'trigger', 'index') AND name NOT LIKE 'sqlite_%'")
    objects = cursor.fetchall()
    for name, obj_type in objects:
        try:
            if obj_type == 'table':
                cursor.execute(f"DROP TABLE IF EXISTS {name}")
                logger.info(f"Dropped table: {name}")
            elif obj_type == 'trigger':
                cursor.execute(f"DROP TRIGGER IF EXISTS {name}")
            elif obj_type == 'index':
                cursor.execute(f"DROP INDEX IF EXISTS {name}")
        except Exception as e:
            logger.warning(f"Could not drop {obj_type} {name}: {e}")

    # Also drop sqlite_sequence for clean state
    cursor.execute("DELETE FROM sqlite_sequence")
    conn.commit()

    # Create new schema tables
    cursor.execute("""
        CREATE TABLE files (
            id TEXT PRIMARY KEY,
            file_path TEXT UNIQUE NOT NULL,
            file_name TEXT NOT NULL,
            file_category TEXT,
            file_type TEXT,
            file_size INTEGER,
            line_count INTEGER,
            file_hash TEXT,
            last_modified TIMESTAMP,
            last_indexed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            index_status TEXT DEFAULT 'indexed',
            content_provider TEXT,
            content_preview TEXT
        )
    """)
    cursor.execute("CREATE INDEX idx_file_category ON files(file_category)")
    cursor.execute("CREATE INDEX idx_file_hash ON files(file_hash)")
    cursor.execute("CREATE INDEX idx_file_path ON files(file_path)")

    cursor.execute("""
        CREATE TABLE file_sections (
            id TEXT PRIMARY KEY,
            file_id TEXT NOT NULL,
            file_path TEXT NOT NULL,
            section_level INTEGER,
            section_header TEXT NOT NULL,
            parent_section_id TEXT,
            content_preview TEXT,
            content_full TEXT,
            line_start INTEGER,
            line_end INTEGER,
            keywords TEXT,
            word_count INTEGER,
            file_hash TEXT,
            last_indexed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE
        )
    """)
    cursor.execute("CREATE INDEX idx_section_file ON file_sections(file_path)")
    cursor.execute("CREATE INDEX idx_section_header ON file_sections(section_header)")
    cursor.execute("CREATE INDEX idx_section_parent ON file_sections(parent_section_id)")

    cursor.execute("""
        CREATE TABLE keywords (
            id TEXT PRIMARY KEY,
            keyword TEXT UNIQUE NOT NULL,
            normalized TEXT NOT NULL,
            category TEXT,
            usage_count INTEGER DEFAULT 0,
            last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("CREATE INDEX idx_keyword_normalized ON keywords(normalized)")

    cursor.execute("""
        CREATE TABLE section_keywords (
            section_id TEXT REFERENCES file_sections(id) ON DELETE CASCADE,
            keyword_id TEXT REFERENCES keywords(id) ON DELETE CASCADE,
            weight REAL DEFAULT 1.0,
            position INTEGER,
            PRIMARY KEY (section_id, keyword_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE embeddings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            section_id TEXT UNIQUE NOT NULL,
            file_id TEXT,
            model TEXT DEFAULT 'all-MiniLM-L6-v2',
            dimension INTEGER DEFAULT 384,
            embedding_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (section_id) REFERENCES file_sections(id) ON DELETE CASCADE,
            FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE
        )
    """)
    cursor.execute("CREATE INDEX idx_embeddings_section_id ON embeddings(section_id)")
    cursor.execute("CREATE INDEX idx_embeddings_file_id ON embeddings(file_id)")
    cursor.execute("CREATE INDEX idx_embeddings_hash ON embeddings(embedding_hash)")

    try:
        cursor.execute("""
            CREATE VIRTUAL TABLE search_index USING fts5(
                section_id,
                content,
                tokenize='unicode61 remove_diacritics 2'
            )
        """)
        logger.info("FTS5 search_index created")
    except sqlite3.OperationalError as e:
        logger.warning(f"FTS5 not available: {e}")

    try:
        cursor.execute("""
            CREATE TRIGGER sections_ai AFTER INSERT ON file_sections
            BEGIN
                INSERT INTO search_index(section_id, content) 
                VALUES (new.id, new.content_full);
            END
        """)
        cursor.execute("""
            CREATE TRIGGER sections_ad AFTER DELETE ON file_sections
            BEGIN
                DELETE FROM search_index WHERE section_id = old.id;
            END
        """)
        cursor.execute("""
            CREATE TRIGGER sections_au AFTER UPDATE ON file_sections
            BEGIN
                DELETE FROM search_index WHERE section_id = old.id;
                INSERT INTO search_index(section_id, content) 
                VALUES (new.id, new.content_full);
            END
        """)
        logger.info("FTS5 triggers created")
    except sqlite3.OperationalError as e:
        logger.warning(f"Could not create FTS5 triggers: {e}")

    cursor.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    conn.close()
    logger.info("Database migration complete")


def index_all_files(conn: sqlite3.Connection) -> dict:
    """Index all Markdown files in library."""
    logger.info("=== Indexing all Markdown files ===")

    all_files = []
    for root in [LIBRARY_AGENT, LIBRARY_CONTENT]:
        if root.exists():
            all_files.extend(root.rglob('*.md'))

    # Also include any .md at library root
    library_root = KB_ROOT / 'library'
    if library_root.exists():
        all_files.extend(library_root.glob('*.md'))

    all_files = sorted(set(all_files))
    logger.info(f"Found {len(all_files)} Markdown files to index")

    stats = {'files': 0, 'sections': 0, 'errors': 0, 'skipped': 0}
    cursor = conn.cursor()

    # Track keywords for batch insert
    keyword_map = {}  # normalized -> (id, keyword, count)
    section_keywords = []  # (section_id, keyword_id, weight)

    for idx, file_path in enumerate(all_files, 1):
        try:
            # Skip if not a file or not readable
            if not file_path.is_file():
                stats['skipped'] += 1
                continue

            current_hash = _hash_file(file_path)

            # File metadata
            file_id = str(uuid.uuid4())
            category = _categorize_file(file_path)
            content = file_path.read_text(encoding='utf-8', errors='replace')
            line_count = len(content.splitlines())

            # Content provider detection
            content_provider = None
            if 'dr. georg' in content.lower() or 'wiegand' in content.lower():
                content_provider = 'Dr. Georg Wiegand'
            elif 'lumen' in content.lower() or 'openfraime' in content.lower():
                content_provider = 'Lumen'

            # Get content preview (first non-empty line or first 200 chars)
            content_preview = ''
            for line in content.splitlines()[:5]:
                stripped = line.strip()
                if stripped and not stripped.startswith('#'):
                    content_preview = stripped[:MAX_CONTENT_PREVIEW]
                    break
            if not content_preview:
                content_preview = content[:MAX_CONTENT_PREVIEW]

            cursor.execute("""
                INSERT INTO files
                (id, file_path, file_name, file_category, file_type,
                 file_size, line_count, file_hash, last_modified, index_status,
                 content_provider, content_preview)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'indexed', ?, ?)
            """, (
                file_id,
                str(file_path),
                file_path.name,
                category,
                file_path.suffix[1:],
                file_path.stat().st_size,
                line_count,
                current_hash,
                datetime.fromtimestamp(file_path.stat().st_mtime),
                content_provider,
                content_preview
            ))

            # Parse and index sections
            sections = parse_file(file_path)
            section_id_map = {}

            for section in sections:
                section_id = str(uuid.uuid4())
                section_id_map[section['section_header']] = section_id

                parent_section_id = None
                if section.get('parent_header') and section['parent_header'] in section_id_map:
                    parent_section_id = section_id_map[section['parent_header']]

                cursor.execute("""
                    INSERT INTO file_sections
                    (id, file_id, file_path, section_level, section_header,
                     parent_section_id, content_preview, content_full,
                     line_start, line_end, keywords, word_count, file_hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    section_id,
                    file_id,
                    str(file_path),
                    section['section_level'],
                    section['section_header'],
                    parent_section_id,
                    section['content_preview'],
                    section['content_full'],
                    section['line_start'],
                    section['line_end'],
                    json.dumps(section['keywords']),
                    section['word_count'],
                    current_hash
                ))

                # Track keywords
                for keyword in section['keywords']:
                    normalized = _normalize_keyword(keyword)
                    if normalized not in keyword_map:
                        keyword_id = str(uuid.uuid4())
                        keyword_map[normalized] = (keyword_id, keyword, 1)
                    else:
                        kid, kw, count = keyword_map[normalized]
                        keyword_map[normalized] = (kid, kw, count + 1)

                    section_keywords.append((section_id, keyword_map[normalized][0], 1.0))

            if sections:
                stats['files'] += 1
                stats['sections'] += len(sections)

            if idx % 50 == 0:
                logger.info(f"  Progress: {idx}/{len(all_files)} files, {stats['sections']} sections...")
                conn.commit()

        except Exception as e:
            stats['errors'] += 1
            logger.error(f"Error indexing {file_path}: {e}")

    # Insert keywords
    logger.info(f"Inserting {len(keyword_map)} unique keywords...")
    for normalized, (keyword_id, keyword, count) in keyword_map.items():
        cursor.execute("""
            INSERT OR IGNORE INTO keywords (id, keyword, normalized, usage_count)
            VALUES (?, ?, ?, ?)
        """, (keyword_id, keyword, normalized, count))

    # Insert section_keywords
    logger.info(f"Inserting {len(section_keywords)} section-keyword links...")
    cursor.executemany("""
        INSERT OR IGNORE INTO section_keywords (section_id, keyword_id, weight)
        VALUES (?, ?, ?)
    """, section_keywords)

    conn.commit()
    logger.info(f"=== Indexing complete: {stats['files']} files, {stats['sections']} sections ===")
    return stats


def generate_embeddings(conn: sqlite3.Connection) -> dict:
    """Generate embeddings for all sections and store in ChromaDB."""
    logger.info("=== Generating embeddings ===")

    try:
        import chromadb
        from sentence_transformers import SentenceTransformer
    except ImportError as e:
        logger.error(f"Required packages not installed: {e}")
        return {'processed': 0, 'failed': 0, 'error': str(e)}

    # Load model
    logger.info("Loading embedding model all-MiniLM-L6-v2...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    logger.info("Model loaded")

    # Setup ChromaDB
    client = chromadb.PersistentClient(path=str(CHROMA_PATH))

    # Create or get collection
    try:
        collection = client.get_collection(name="kb_sections")
        logger.info("Using existing collection 'kb_sections'")
    except Exception:
        collection = client.create_collection(
            name="kb_sections",
            metadata={"description": "Knowledge base section embeddings"}
        )
        logger.info("Created new collection 'kb_sections'")

    cursor = conn.cursor()

    # Get all sections with content
    cursor.execute("""
        SELECT id, file_id, file_path, section_header, content_full, keywords, section_level
        FROM file_sections
        WHERE content_full IS NOT NULL AND content_full != ''
    """)
    sections = cursor.fetchall()
    logger.info(f"Found {len(sections)} sections to embed")

    # Also check what's already embedded
    cursor.execute("SELECT section_id FROM embeddings")
    already_embedded = {row[0] for row in cursor.fetchall()}
    logger.info(f"Already embedded: {len(already_embedded)} sections")

    stats = {'processed': 0, 'failed': 0, 'skipped': 0}

    # Process in batches
    for i in range(0, len(sections), BATCH_SIZE):
        batch = sections[i:i + BATCH_SIZE]

        # Filter out already embedded
        to_process = []
        for row in batch:
            if row[0] not in already_embedded:
                to_process.append(row)
            else:
                stats['skipped'] += 1

        if not to_process:
            continue

        try:
            # Prepare texts and metadata
            texts = []
            metadatas = []
            ids = []
            emb_hashes = []

            for row in to_process:
                section_id, file_id, file_path, header, content, keywords_json, level = row

                # Build embedding text: header + content preview
                text = f"{header}\n\n{content[:2000]}"  # Limit content length
                texts.append(text)

                keywords = []
                if keywords_json:
                    try:
                        keywords = json.loads(keywords_json)
                    except json.JSONDecodeError:
                        pass

                metadatas.append({
                    'file_path': file_path,
                    'section_header': header,
                    'section_level': level,
                    'keywords': ', '.join(keywords) if keywords else '',
                    'file_id': file_id
                })
                ids.append(section_id)

            # Generate embeddings
            embeddings = model.encode(texts, show_progress_bar=False)

            # Store in ChromaDB
            collection.add(
                ids=ids,
                embeddings=[e.tolist() for e in embeddings],
                metadatas=metadatas,
                documents=texts
            )

            # Store tracking in SQLite
            for idx, row in enumerate(to_process):
                section_id = row[0]
                file_id = row[1]
                # Calculate hash of embedding
                emb_str = json.dumps(embeddings[idx].tolist())
                emb_hash = hashlib.sha256(emb_str.encode()).hexdigest()

                cursor.execute("""
                    INSERT INTO embeddings (section_id, file_id, model, dimension, embedding_hash)
                    VALUES (?, ?, 'all-MiniLM-L6-v2', 384, ?)
                """, (section_id, file_id, emb_hash))

            conn.commit()
            stats['processed'] += len(to_process)

            if stats['processed'] % 500 == 0 or i + BATCH_SIZE >= len(sections):
                logger.info(f"  Embedded: {stats['processed']}/{len(sections)} sections...")

        except Exception as e:
            stats['failed'] += len(to_process)
            logger.error(f"Batch embedding failed at offset {i}: {e}")

    logger.info(f"=== Embedding complete: {stats['processed']} processed, {stats['failed']} failed, {stats['skipped']} skipped ===")
    return stats


def verify_index(conn: sqlite3.Connection) -> dict:
    """Verify the indexed data."""
    logger.info("=== Verification ===")
    cursor = conn.cursor()

    results = {}

    cursor.execute("SELECT COUNT(*) FROM files")
    results['files'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM file_sections")
    results['sections'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM keywords")
    results['keywords'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM section_keywords")
    results['section_keywords'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM embeddings")
    results['embeddings'] = cursor.fetchone()[0]

    # Check content
    cursor.execute("SELECT COUNT(*) FROM file_sections WHERE content_full IS NOT NULL AND content_full != ''")
    results['sections_with_content'] = cursor.fetchone()[0]

    # Category breakdown
    cursor.execute("SELECT file_category, COUNT(*) FROM files GROUP BY file_category ORDER BY COUNT(*) DESC")
    results['categories'] = cursor.fetchall()

    # FTS5 check
    try:
        cursor.execute("SELECT COUNT(*) FROM search_index")
        results['fts5_entries'] = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        results['fts5_entries'] = 'N/A (FTS5 not available)'

    logger.info(f"Files: {results['files']}")
    logger.info(f"Sections: {results['sections']}")
    logger.info(f"Sections with content: {results['sections_with_content']}")
    logger.info(f"Keywords: {results['keywords']}")
    logger.info(f"Section-Keywords: {results['section_keywords']}")
    logger.info(f"Embeddings: {results['embeddings']}")
    logger.info(f"FTS5 entries: {results['fts5_entries']}")
    logger.info("Categories:")
    for cat, count in results['categories']:
        logger.info(f"  {cat}: {count}")

    return results


def main():
    """Main entry point."""
    start_time = time.time()

    logger.info("=" * 60)
    logger.info("KB FULL REINDEXING STARTED")
    logger.info(f"Database: {DB_PATH}")
    logger.info(f"ChromaDB: {CHROMA_PATH}")
    logger.info("=" * 60)

    # Connect to database
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        # Step 1: Migrate schema
        migrate_database(DB_PATH)

        # Reconnect after migration
        conn = sqlite3.connect(str(DB_PATH))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")

        # Step 2: Index all files
        index_stats = index_all_files(conn)

        # Step 3: Generate embeddings
        embedding_stats = generate_embeddings(conn)

        # Step 4: Verify
        verify_results = verify_index(conn)

        # Summary
        elapsed = time.time() - start_time
        logger.info("=" * 60)
        logger.info("REINDEXING COMPLETE")
        logger.info(f"Time: {elapsed:.1f}s")
        logger.info(f"Files indexed: {index_stats['files']}")
        logger.info(f"Sections indexed: {index_stats['sections']}")
        logger.info(f"Embeddings created: {embedding_stats['processed']}")
        logger.info("=" * 60)

        # Print to stdout too
        print(f"\n{'='*60}")
        print("KB FULL REINDEXING COMPLETE")
        print(f"Time: {elapsed:.1f}s")
        print(f"Files: {verify_results['files']}")
        print(f"Sections: {verify_results['sections']}")
        print(f"Sections with content: {verify_results['sections_with_content']}")
        print(f"Keywords: {verify_results['keywords']}")
        print(f"Embeddings: {verify_results['embeddings']}")
        print(f"{'='*60}")

    except Exception as e:
        logger.exception("Fatal error during reindexing")
        raise
    finally:
        conn.close()


if __name__ == '__main__':
    main()
