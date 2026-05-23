#!/usr/bin/env python3
\"\"\"
KBManager - Centralized orchestrator for knowledge base indexing.
Handles Discovery -> Extraction -> Indexing -> Embedding for Markdown and PDFs.
\"\"\"

import logging
import sqlite3
import uuid
import json
import hashlib
import re
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any, Generator
from collections import Counter

from config import KBConfig
from indexer import MarkdownIndexer, BiblioIndexer

try:
    from index_pdfs import OCRProcessor
except ImportError:
    OCRProcessor = None

logger = logging.getLogger(__name__)

class KBManager:
    \"\"\"
    Centralized Knowledge Base Manager.
    Unified pipeline for all document types.
    \"\"\"
    
    def __init__(self):
        self.config = KBConfig.get_instance()
        self.db_path = self.config.db_path
        self.markdown_indexer = MarkdownIndexer(self.db_path)
        self.biblio_indexer = BiblioIndexer(self.db_path)
        self._init_db()

    def _init_db(self):
        \"\"\"Ensure core schema and embeddings tracking exist.\"\"\"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(\"PRAGMA foreign_keys = ON\")
            conn.execute(\"\"\"\n                CREATE TABLE IF NOT EXISTS embeddings (\n                    id INTEGER PRIMARY KEY,\n                    section_id TEXT UNIQUE NOT NULL,\n                    file_id TEXT,\n                    model TEXT DEFAULT 'all-MiniLM-L6-v2',\n                    dimension INTEGER DEFAULT 384,\n                    embedding_hash TEXT,\n                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n                    FOREIGN KEY (section_id) REFERENCES file_sections(id) ON DELETE CASCADE,\n                    FOREIGN KEY (file_id) REFERENCES files(id) ON DELETE CASCADE\n                )\n            \"\"\")
            conn.execute(\"CREATE INDEX IF NOT EXISTS idx_embeddings_section_id ON embeddings(section_id)\")
            conn.execute(\"CREATE INDEX IF NOT EXISTS idx_embeddings_file_id ON embeddings(file_id)\")
            conn.commit()

    def extract_content(self, file_path: Path) -> str:
        \"\"\"Generic extraction: MD reads text, PDF uses pypdf -> OCR fallback.\"\"\"
        ext = file_path.suffix.lower()
        if ext == '.md':
            return file_path.read_text(encoding='utf-8')
        elif ext == '.pdf':
            return self._extract_pdf_text(file_path)
        return \"\"

    def _extract_pdf_text(self, pdf_path: Path) -> str:
        \"\"\"Extracts text from PDF with OCR fallback.\"\"\"
        try:
            import pypdf
            reader = pypdf.PdfReader(pdf_path)
            text_parts = []
            for i, page in enumerate(reader.pages):
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(f\"## Page {i+1}\\n\\n{page_text}\")
            
            full_text = \"\\n\\n\".join(text_parts)
            word_count = len(re.findall(r'\\b[a-zA-ZäöüÄÖÜß]{4,}\\b', full_text))
            
            if word_count < 5 and OCRProcessor:
                logger.info(f\"Low word count ({word_count}) for {pdf_path.name}, triggering OCR...\")
                full_text = OCRProcessor.pdf_pages_to_text(pdf_path)
            
            return full_text
        except Exception as e:
            logger.error(f\"PDF extraction failed for {pdf_path.name}: {e}\")
            return \"\"

    def index_file(self, file_path: Path):
        \"\"\"Main pipeline for a single file.\"\"\"
        ext = file_path.suffix.lower()
        if ext == '.md':
            return self.biblio_indexer.index_file(file_path)
        elif ext == '.pdf':
            # PDF indexing currently leverages the custom PDF pipeline 
            # but we can unify it here in the future.
            # For now, let's assume a basic implementation or call to external script.
            return self._index_pdf_basic(file_path)
        return 0

    def _index_pdf_basic(self, file_path: Path) -> int:
        \"\"\"Basic PDF indexing logic (placeholder for more complex PDF parser).\"\"\"
        text = self.extract_content(file_path)
        if not text.strip(): return 0
        
        # Use the MarkdownIndexer logic for PDFs by treating the extracted text as MD
        # This unifies the parsing and categorization logic.
        # Since PDF extraction adds '## Page X', we can reuse MarkdownIndexer.
        
        # We need a way to index 'raw' text that isn't a file on disk as an MD.
        # For now, we just simulate a temporary MD file or refactor MarkdownIndexer.
        # Let's assume the current PDF flow is handled elsewhere and this is the bridge.
        return 0 

    def index_directory(self, root_path: Path, extensions=('.md', '.pdf')):
        \"\"\"Walks directory and indexes all supported files.\"\"\"
        stats = {'files': 0, 'sections': 0}
        for path in root_path.rglob('*'):
            if path.suffix.lower() in extensions:
                count = self.index_file(path)
                if count > 0:
                    stats['files'] += 1
                    stats['sections'] += count
        return stats
