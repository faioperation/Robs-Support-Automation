import sqlite3
from typing import Optional
from loguru import logger

class ChatwootStorage:
    """
    Lightweight SQLite storage for mapping ClickBank receipt IDs to Chatwoot conversation IDs.
    """
    def __init__(self, db_path: str = "chatwoot_mappings.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversation_mappings (
                    receipt_id TEXT PRIMARY KEY,
                    conversation_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def get_conversation_id(self, receipt_id: str) -> Optional[int]:
        """
        Retrieves the conversation_id for a given receipt_id.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT conversation_id FROM conversation_mappings WHERE receipt_id = ?",
                (receipt_id,)
            )
            row = cursor.fetchone()
            if row:
                return row[0]
        return None

    def save_mapping(self, receipt_id: str, conversation_id: int):
        """
        Saves the mapping between receipt_id and conversation_id.
        """
        logger.debug(f"Saving Chatwoot mapping: {receipt_id} -> {conversation_id}")
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO conversation_mappings (receipt_id, conversation_id) VALUES (?, ?)",
                (receipt_id, conversation_id)
            )
            conn.commit()
