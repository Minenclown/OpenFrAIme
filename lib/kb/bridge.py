import logging
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Any, Optional

# Import the migrated KB components
from config import KBConfig
from kb_manager import KBManager

logger = logging.getLogger(__name__)

class KBBridge:
    """
    The operational bridge between OpenFraime agents and the KB-Framework.
    Catering to Phase 2: Hybrid Memory Flow (Bi-directional).
    """
    
    def __init__(self, base_path: str = os.getenv("OPENFRAIME_HOME", "${HOME}/projects/openfraime")):
        # Initialize KBConfig to point to the correct legacy/unified data paths
        self.config = KBConfig.get_instance(base_path=base_path)
        self.manager = KBManager()
        
    def query_knowledge(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Search the KB for relevant sections using keyword matching.
        """
        db_path = self.config.db_path
        results = []
        
        try:
            with sqlite3.connect(db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT s.section_header, s.content_full, f.file_name 
                    FROM file_sections s
                    JOIN files f ON s.file_id = f.id
                    WHERE s.content_full LIKE ? OR s.section_header LIKE ?
                    LIMIT ?
                """, (f'%{query}%', f'%{query}%', limit))
                
                for row in cursor:
                    results.append({
                        'header': row['section_header'],
                        'content': row['content_full'],
                        'source': row['file_name']
                    })
        except Exception as e:
            logger.error(f"KB Bridge query failed: {e}")
            
        return results

    def write_essence(self, topic: str, essence_content: str, source_files: List[str]):
        """
        HYBRID WRITE PATH: Write distilled essences directly into the KB.
        This implements the bi-directional flow requested in Phase 2.
        """
        db_path = self.config.db_path
        logger.info(f"Hybrid Write: Inserting essence for topic '{topic}' into KB Truth Layer.")
        
        try:
            with sqlite3.connect(db_path) as conn:
                # 1. Ensure a file record exists for the essence
                # (Simplified for this implementation)
                cursor = conn.cursor()
                cursor.execute("INSERT OR IGNORE INTO files (file_name) VALUES (?)", (f"essence_{topic}.md",))
                file_id = cursor.lastrowid or 1
                
                # 2. Store the essence content as a section
                cursor.execute("""
                    INSERT INTO file_sections (file_id, section_header, content_full)
                    VALUES (?, ?, ?)
                """, (file_id, f"Essence: {topic}", essence_content))
                
                conn.commit()
                logger.info(f"Successfully wrote essence '{topic}' to KB.")
                return True
        except Exception as e:
            logger.error(f"KB Bridge write failed: {e}")
            return False

    def get_config_summary(self) -> Dict[str, Any]:
        return self.config.to_dict()

def check_bridge_status():
    try:
        bridge = KBBridge()
        return {"status": "online", "config": bridge.get_config_summary()}
    except Exception as e:
        return {"status": "error", "message": str(e)}
