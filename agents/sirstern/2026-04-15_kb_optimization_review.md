# KB-Optimierung Review – Sir Stern 🔍

**Datum:** 2026-04-15  
**Quelle:** `~/.openfraime/agents/biblio/2026-04-15_kb_architecture_analysis.md`  
**Bewertung:** Schwachstellen-Analyse & Empfehlungen

---

## 1. Schwachstellen-Bewertung

### 1.1 Hybride Suche: 60/40 Gewichtung

| Aspekt | Bewertung | Kommentar |
|--------|-----------|-----------|
| **Gewichtung statisch?** | ⚠️ Problem | Keine Anpassung nach Query-Typ, Dokumentart oder Kontext |
| **Semantic (60%)** | Nur mäßig |all-MiniLM-L6-v2 ist gut, aber 384 Dimensionen begrenzt |
| **Keyword (40%)** | Schwach | LIKE-basiert statt echtes FTS → Quality Score steigt nicht mit Matches |

**Problem:** Die Gewichtung ist sinnvoll für natürlichsprachliche Queries, aber für technische Terms (Funktionsnamen, Config-Keys) zu semantisch-lastig.

### 1.2 Keyword-Extraktion: 38 Stopwords

| Aspekt | Bewertung | Kommentar |
|--------|-----------|-----------|
| **Anzahl** | ⚠️ Zu wenig | NLTK German Stopwords: ~300+ |
| **Filterung** | Manuell | Keine linguistische Normalisierung (Lemmatisierung) |
| **Keywords-Hardlimit** | 10 pro Section | Könnte zu aggressiv sein |

**Problem:** Qualität der extrahierten Keywords bestimmt die Keyword-Suche. 38 Stopwords filtern zu wenig Rauschen.

### 1.3 Embedding-Modell: all-MiniLM-L6-v2

| Eigenschaft | Bewertung | Status |
|-------------|-----------|--------|
| **Aktualität** | ⚠️ Veraltet | Seit 2022, neuere Modelle performen besser |
| **Dimensionen** | 384 | Begrenzt, neuere Modelle: 768-1536 |
| **Performance (CPU)** | Gut | ~3800 Sentences/sec |

**Empfohlene Alternativen:**
- `all-mpnet-base-v2` (768 dim, besser für semantische Suche)
- `paraphrase-multilingual-MiniLM-L12-v2` (für deutschsprachige Dokumente!)
- `BAAI/bge-base-en-v1.5` (state-of-the-art, 768 dim)

---

## 2. Verbesserungspotenzial

### 2.1 Line-Number-Tracking

| Aktuell | Verbesserung |
|---------|--------------|
| `section_header` + `line_start`/`line_end` | Fine-grained: **pro sentence/paragraph Tracking** |

**Warum:** Eine Suche nach "config.database" gibt die gesamte Section zurück, nicht den exakten Treffer. Line-Tracking auf Sentence-Level erhöht Precision dramatisch.

**Empfehlung:**
```sql
-- Neue Tabelle für Sentence-Level Tracking
CREATE TABLE section_chunks (
    id TEXT PRIMARY KEY,
    section_id TEXT NOT NULL,
    chunk_type TEXT DEFAULT 'sentence',  -- 'sentence', 'paragraph'
    chunk_text TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,         -- Position in Section
    line_start INTEGER,
    line_end INTEGER,
    word_count INTEGER,
    embedding_hash TEXT,
    FOREIGN KEY (section_id) REFERENCES file_sections(id) ON DELETE CASCADE
);
```

### 2.2 Kontext-Fenster für Sätze

| Aktuell | Verbesserung |
|---------|--------------|
| Header-basierte Sections (###, ####) | Sentence/Paragraph Chunks mit Kontext-Fenster |

**Problem:** Sections sind oft zu groß für präzise Suche. Kontext-Fenster (Sliding Window) ermöglicht:

- **vorher/nachher Sentences** als Metadata
- **exact-match highlighting** in Results
- **besserer RRF-Score** durch lokale Nähe

**Empfehlung:** Sliding Window mit 3-5 Sentences, 50% Overlap → mehr kleine Chunks statt einer großen Section.

### 2.3 Query-Expansion

| Status | Lösung |
|--------|--------|
| ❌ Nicht implementiert | Query-Expansion mit Synonymen & Related Terms |

**Implementierung:**

```python
# Synonym-Wörterbuch (German Technical Terms)
QUERY_EXPANSIONS = {
    'datenbank': ['db', 'database', 'sqlite', 'postgres'],
    'konfiguration': ['config', 'settings', 'einstellungen'],
    'suche': ['search', 'query', 'find', 'finden'],
    # ... erweiterbar
}

def expand_query(query: str) -> List[str]:
    terms = query.lower().split()
    expanded = [query]  # Original behalten
    
    for term in terms:
        if term in QUERY_EXPANSIONS:
            expanded.extend(QUERY_EXPANSIONS[term])
        # Levenshtein für Tippfehler (optional)
    
    return expanded
```

**Ergebnis:** Query "datenbank config" → Suche in beiden + Synonymen.

### 2.4 Re-Ranking nach Retrieval

| Status | Lösung |
|--------|--------|
| ❌ Nicht implementiert | Cross-Encoder Re-Ranking |

**Ablauf:**
1. **Retrieval** (Vector + Keyword) → Top 100 Results
2. **Re-Ranking** (Cross-Encoder) → Top 20 final

**Warum:** Vector-Search optimiert für Ähnlichkeit, nicht für Relevance. Cross-Encoder lernt Relevance-Judgment.

```python
# cross-encoder example (HuggingFace)
from sentence_transformers import CrossEncoder
cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

scores = cross_encoder.predict([(q, doc) for doc in top_results])
ranked = sorted(zip(top_results, scores), key=lambda x: x[1], reverse=True)
```

---

## 3. Präzisere Ergebnisse

### 3.1 Chunking-Strategie ändern

| Aktuell | Problem | Empfehlung |
|---------|---------|------------|
| Header-basiert | Sections unterschiedlich groß (50-500 Zeilen) | **Hybrid: Header + Max-Token-Limit** |

**Neue Chunking-Logik:**
```python
MAX_TOKENS = 256  # passt zu all-MiniLM-L6-v2

def chunk_section(content: str) -> List[dict]:
    # 1. Bei Header-Change: neuer Chunk
    # 2. Bei >MAX_TOKENS: split bei Satzgrenze
    # 3. Overlap: 50 Tokens (für Kontext-Kontinuität)
```

**Vorteil:** Konsistente Chunk-Größen → bessere Embedding-Qualität.

### 3.2 BM25 statt LIKE für Keywords

| Aktuell | Problem | Lösung |
|---------|---------|--------|
| `LIKE '%term%'` | Keine Term-Frequenz-Gewichtung, langsam bei großen DBs | **BM25 (Okapi BM25)** |

**Warum BM25 über LIKE:**
- **Term Frequency (TF):** Häufige Terms gewichtet
- **Inverse Document Frequency (IDF):** Seltene Terms wichtiger
- **Document Length Normalization:** Fair über verschiedene Section-Längen
- **Performance:** FTS5 mit BM25 ist index-basiert, nicht full-table-scan

**Implementierung:**
```python
# Option 1: SQLite FTS5 mit BM25
CREATE VIRTUAL TABLE file_sections_fts USING fts5(
    section_header, content_full, content='file_sections', content_rowid='rowid'
);

# Query mit Ranking
SELECT id, bm25(file_sections_fts) as score FROM file_sections_fts
WHERE file_sections_fts MATCH 'configuration'
ORDER BY score LIMIT 20;
```

**Empfehlung:** FTS5 + BM25 ist der größte einzelne Quality-Boost für Keyword-Suche.

### 3.3 Mehr Metadata

| Aktuell | Fehlt | Empfehlung |
|---------|-------|------------|
| `file_path`, `section_header`, `keywords` | **Recency, Author, Tags, Version** | Metadata erweitern |

**Empfehlte Zusatzfelder:**

```sql
-- Neue Felder in file_sections
ALTER TABLE file_sections ADD COLUMN author TEXT;
ALTER TABLE file_sections ADD COLUMN created_date TIMESTAMP;
ALTER TABLE file_sections ADD COLUMN modified_date TIMESTAMP;
ALTER TABLE file_sections ADD COLUMN tags TEXT;  -- JSON Array
ALTER TABLE file_sections ADD COLUMN version TEXT;
ALTER TABLE file_sections ADD COLUMN language TEXT DEFAULT 'de';

-- Neues Ranking-Signal: Recency
-- Je neuer das Dokument, desto höher der Boost
def recency_boost(modified_date, decay_factor=0.95):
    days_old = (today - modified_date).days
    return decay_factor ** (days_old / 30)  # 5% decay per Monat
```

**Für SearchResults:**
```python
# Recency Boost in _merge_and_rank()
if self.config.recency_boost:
    combined *= recency_boost(section['modified_date'])
```

---

## 4. Priorisierte Empfehlungen (nach Impact/ Aufwand)

| # | Empfehlung | Impact | Aufwand | Priorität |
|---|-----------|--------|---------|-----------|
| 1 | **BM25 via FTS5** | Hoch | Mittel | 🔴 P0 |
| 2 | **Query-Expansion (Synonyme)** | Hoch | Niedrig | 🔴 P0 |
| 3 | **Stopword-Liste erweitern (300+)** | Mittel | Niedrig | 🟠 P1 |
| 4 | **Neues Embedding-Modell (multilingual)** | Hoch | Mittel | 🟠 P1 |
| 5 | **Cross-Encoder Re-Ranking** | Hoch | Mittel | 🟠 P1 |
| 6 | **Metadata: Recency + Author + Tags** | Mittel | Niedrig | 🟠 P1 |
| 7 | **Sentence-Level Chunking mit Sliding Window** | Mittel | Hoch | 🟡 P2 |
| 8 | **60/40 Gewichtung dynamisch machen** | Niedrig | Mittel | 🟡 P2 |

---

## 5. Fazit

**Hauptproblem:** Die Keyword-Suche ist der schwächste Teil. LIKE-basierte Suche ohne TF/IDF-Gewichtung und ohne FTS5-Index verschwendet das 40%-Gewicht.

**Quick Wins:**
1. **BM25/FTS5** → größter einzelner Quality-Boost
2. **Synonym-Expansion** → minimaler Aufwand, hoher Nutzen
3. **Stopword-Liste** → 38 → 300+ German Stopwords

**Strategic Improvements:**
1. **Multilingual Embedding Model** → bessere Semantic-Suche für deutsche Docs
2. **Cross-Encoder Re-Ranking** → finale 20 Results präziser
3. **Sentence-Level Chunks** → precision bei Treffern

**Nicht empfohlen:**
- 60/40 Gewichtung dynamisch machen → zu komplex für marginalen Nutzen
- Line-Number-Tracking pro Sentence → besser: Sliding Window Chunking

---

*Review erstellt: 2026-04-15*  
*Bewerter: Sir Stern 🔍*