import csv
import sqlite3
import logging
from io import StringIO
from pathlib import Path
from src.session import SessionRecord

logger = logging.getLogger(__name__)

class SessionRepository:
    """
    Class to handle persistence of session reports using SQLite.

    NOTE: the connection use a timeout of 30 seconds to avoid "database is locked" errors that may occur when multiple users access the DB simultaneously.
    """

    def __init__(self, path2db: str):
        self.path2db = Path(path2db)
        self._init_db()

    def _init_db(self):
        """Create the DB and table if they do not exist."""
        
        # Ensure the directory exists
        self.path2db.parent.mkdir(parents=True, exist_ok=True)
        
        # Create the sessions table
        with sqlite3.connect(self.path2db, timeout=30) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT UNIQUE NOT NULL,
                    status TEXT,
                    start_time TEXT,
                    duration REAL,
                    num_actions INTEGER,
                    num_cleaned_tiles INTEGER
                )
            """)

        logger.debug(f'Connected to database at {self.path2db}')

    def save_session(self, report: SessionRecord):
        """Saves the report returned by CleaningSession.get_report()."""
        query = """
            INSERT INTO sessions (session_id, status, start_time, duration, num_actions, num_cleaned_tiles)
            VALUES (?, ?, ?, ?, ?, ?)
        """

        with sqlite3.connect(self.path2db, timeout=30) as conn:
            conn.execute(query, (
                report.session_id,
                report.status,
                report.start_time,
                report.duration,
                report.actions_count,
                report.cleaned_count,
            ))

        logger.debug('Session report saved to database.')

    def get_history_stream(self) -> StringIO:
        """Returns a StringIO stream for the CSV writer."""
        output = StringIO()
        writer = csv.writer(output)
        
        with sqlite3.connect(self.path2db, timeout=30) as conn:
            cursor = conn.execute("SELECT * FROM sessions")
            headers = [description[0] for description in cursor.description]
            writer.writerow(headers)
            writer.writerows(cursor.fetchall())
            
        output.seek(0) # Rewind the stream
        return output