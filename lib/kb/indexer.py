#!/usr/bin/env python3
\"\"\"
MarkdownIndexer - Indexes Markdown files by header structure.
Core component of the knowledge base search engine.
\"\"\"

import hashlib
import json
import logging
import re
import sqlite3
import uuid
from abc import ABC, abstractmethod
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any, Generator

logger = logging.getLogger(__name__)

# Maximum content preview length for database storage
MAX_CONTENT_PREVIEW = 200

class IndexingPlugin(ABC):
    \"\"\"Abstract Base Class for indexing plugins.\"\"\"
    @abstractmethod
    def on_file_indexed(self, file_path: Path, sections: int, file_id: str) -> None:
        pass

    @abstractmethod
    def on_file_removed(self, file_path: Path) -> None:
        pass

    def on_indexing_complete(self, stats: dict) -> None:
        pass

class MarkdownIndexer:
    \"\"\"Indexes Markdown files by header structure.\"\"\"
    HEADER_PATTERN = re.compile(r'^(#{1,6})\\s+(.+)$')
    STOPWORDS = {
        'der', 'die', 'das', 'und', 'oder', 'mit', 'fuer', 'von', 'auf', 'in', 'zu',
        'ist', 'sind', 'war', 'wurden', 'wird', 'werden', 'kann', 'koennen',
        'eine', 'einer', 'einem', 'einen', 'als', 'an', 'auch', 'bei', 'bis',
        'durch', 'hat', 'nach', 'nicht', 'nur', 'ob', 'oder', 'sich',
        'sie', 'sind', 'so', 'sowie', 'um', 'unter', 'von', 'vor', 'wenn',
        'wie', 'wird', 'noch', 'schon', 'sehr', 'wurde', 'wurden', 'sein'
    }
    UMLAUT_MAP = {'ae': 'ae', 'oe': 'oe', 'ue': 'ue', 'ss': 'ss', 'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'ß': 'ss'}

    def __init__(self, db_path: str):
        self.db_path = db_path

    def parse_file_lazy(self, file_path: Path) -> Generator[Dict[str, Any], None, None]:
        \"\"\"
        Parse a MD file into sections using a generator to optimize memory.
        \"\"\"
        header_stack: List[tuple] = []
        current_section = {
            'header': None,
            'level': 0,
            'content': [],
            'line_start': 1,
            'parent_header': None,
            'parent_level': 0
        }

        with open(file_path, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                match = self.HEADER_PATTERN.match(line)
                if match:
                    if current_section['header']:
                        yield self._build_section(current_section, file_path, i - 1)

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
            # Note: For the last section, we need the actual total lines.
            # Since we are lazy loading, we'll use a placeholder or re-calculate.
            # To be precise, we can track the last line number.
            # But since this is a generator, we can't easily get 'len(lines)'.
            # We'll just store the current line index i.
            # If the file was empty or only had one section, i might be undefined.
            try:
                last_line = i
            except UnboundLocalError:
                last_line = 0
            yield self._build_section(current_section, file_path, last_line)

    def _build_section(self, section_data: dict, file_path: Path, line_end: int) -> dict:
        content = ''.join(section_data['content'])
        keywords = self._extract_keywords(content)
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
            'file_hash': self._hash_file(file_path)
        }

    def _extract_keywords(self, text: str) -> List[str]:
        words = re.findall(r'\\b[a-zA-ZäöüÄÖÜß]{4,}\\b', text.lower())
        keywords = [w for w in words if w not in self.STOPWORDS]
        return [k for k, _ in Counter(keywords).most_common(10)]

    def _hash_file(self, file_path: Path) -> str:
        return hashlib.md5(file_path.read_bytes()).hexdigest()

    def _categorize_file(self, path: Path) -> str:
        name = path.name.lower()
        parent = path.parent.name
        path_str = str(path)
        if 'learnings' in parent or 'learning' in name: return 'learnings'
        elif 'adr' in name or 'architecture' in parent: return 'adr'
        elif 'briefing' in name: return 'briefing'
        elif 'projektplanung' in path_str: return 'projektplanung'
        return 'dokumentation'

    def _normalize_keyword(self, keyword: str) -> str:
        normalized = keyword.lower()
        for k, v in self.UMLAUT_MAP.items():
            normalized = normalized.replace(k, v)
        return normalized

class BiblioIndexer:
    \"\"\"Full indexer with database connection and plugin system.\"\"\"
    def __init__(self, db_path: str, plugins: List[IndexingPlugin] = None):
        self.db_path = db_path
        self.plugins = plugins or []
        db_dir = Path(db_path).parent
        if db_dir and not db_dir.exists():
            raise FileNotFoundError(f\"Database directory not found: {db_dir}\")
        self.indexer = MarkdownIndexer(db_path)
        self.conn = sqlite3.connect(db_path)
        cursor = self.conn.cursor()
        cursor.execute(\"PRAGMA foreign_keys = ON\")
        self.conn.row_factory = sqlite3.Row
        cursor.execute(\"\"\"\n            CREATE TABLE IF NOT EXISTS embeddings (\n                id INTEGER PRIMARY KEY,\n                section_id TEXT UNIQUE NOT NULL,\n                file_id TEXT,\n                model TEXT DEFAULT 'all-MiniLM-L6-v2',\n                dimension INTEGER DEFAULT 384,\n                embedding_hash TEXT,\n                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n                FOREIGN KEY (section_id) REFERENCES file_sections(id) ON DELETE CASCADE,\n                FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE\n            )\n        \"\"\")
        cursor.execute(\"CREATE INDEX IF NOT EXISTS idx_embeddings_section_id ON embeddings(section_id)\")
        cursor.execute(\"CREATE INDEX IF NOT EXISTS idx_embeddings_file_id ON embeddings(file_id)\")
        cursor.execute(\"CREATE INDEX IF NOT EXISTS idx_embeddings_hash ON embeddings(embedding_hash)\")
        self.conn.commit()

    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb): self.close(); return False

    def close(self):
        if self.conn:
            try: self.conn.close()
            except sqlite3.Error: pass
            finally: self.conn = None

    def _get_or_create_keyword(self, keyword: str) -> Optional[str]:
        normalized = self.indexer._normalize_keyword(keyword)
        existing = self.conn.execute(\"SELECT id FROM keywords WHERE normalized = ?\", (normalized,)).fetchone()
        if existing:
            self.conn.execute(\"UPDATE keywords SET usage_count = usage_count + 1 WHERE id = ?\", (existing['id'],))
            return existing['id']
        keyword_id = str(uuid.uuid4())
        self.conn.execute(\"INSERT INTO keywords (id, keyword, normalized, usage_count) VALUES (?, ?, ?, 1)\", (keyword_id, keyword, normalized))
        return keyword_id

    def index_file(self, file_path: Path) -> int:
        if not file_path.exists() or not file_path.name.endswith('.md'): return 0
        current_hash = self.indexer._hash_file(file_path)
        existing = self.conn.execute(\"SELECT id, file_hash FROM files WHERE file_path = ?\", (str(file_path),)).fetchone()
        if existing and existing['file_hash'] == current_hash: return 0
        
        file_id = existing['id'] if existing else None
        if file_id:
            self.conn.execute(\"DELETE FROM file_sections WHERE file_id = ?\", (file_id,))
        self.conn.execute(\"DELETE FROM files WHERE file_path = ?\", (str(file_path),))

        file_id = str(uuid.uuid4())
        category = self.indexer._categorize_file(file_path)
        
        # Optimized line count
        with open(file_path, 'rb') as f:
            line_count = sum(1 for _ in f)

        self.conn.execute(\"\"\"\n            INSERT INTO files\n            (id, file_path, file_name, file_category, file_type,\n             file_size, line_count, file_hash, last_modified, index_status)\n            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'indexed')\n        \"\"\", (\n            file_id, str(file_path), file_path.name, category,\n            file_path.suffix[1:], file_path.stat().st_size, line_count,\n            current_hash, datetime.fromtimestamp(file_path.stat().st_mtime)\n        ))

        sections_count = 0
        section_id_map: dict = {}
        for section in self.indexer.parse_file_lazy(file_path):
            sections_count += 1
            section_id = str(uuid.uuid4())
            section_id_map[section['section_header']] = section_id
            parent_section_id = section_id_map.get(section.get('parent_header'))
            self.conn.execute(\"\"\"\n                INSERT INTO file_sections\n                (id, file_id, section_level, section_header, parent_section_id,\n                 content_preview, content_full, line_start, line_end,\n                 keywords, word_count, file_hash)\n                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)\n            \"\"\", (\n                section_id, file_id, section['section_level'], section['section_header'],\n                parent_section_id, section['content_preview'], section['content_full'],\n                section['line_start'], section['line_end'], json.dumps(section['keywords']),\n                section['word_count'], current_hash\n            ))
            for keyword in section['keywords']:
                keyword_id = self._get_or_create_keyword(keyword)
                if keyword_id:
                    self.conn.execute(\"INSERT OR IGNORE INTO section_keywords (section_id, keyword_id, weight) VALUES (?, ?, 1.0)\", (section_id, keyword_id))
        
        self.conn.commit()
        return sections_count
