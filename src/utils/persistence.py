import csv
import sqlite3
import logging
from io import StringIO
from pathlib import Path
from datetime import datetime

logger = logging.getLogger('db')

class SessionRepository:

    def __init__(self, path2db: str):
        self.path2db = Path(path2db)
        self._init_db()

    def _init_db(self):
        """Create the DB and table if they do not exist."""
        
        # Ensure the directory exists
        self.path2db.parent.mkdir(parents=True, exist_ok=True)
        
        # Create the sessions table
        with sqlite3.connect(self.path2db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status TEXT,
                    start_time TEXT,
                    duration REAL,
                    num_actions INTEGER,
                    num_cleaned_tiles INTEGER
                )
            """)

        logger.debug(f'Connected to database at {self.path2db}')

    def save_session(self, report: dict):
        """Saves the report returned by CleaningSession.get_report()."""
        query = """
            INSERT INTO sessions (status, start_time, duration, num_actions, num_cleaned_tiles)
            VALUES (?, ?, ?, ?, ?)
        """

        # convert start_time to datetime timestamp
        report['start_time'] = datetime.fromtimestamp(report['start_time']).strftime("%Y-%m-%d %H:%M:%S")

        # round duration to 4 decimal places
        report['duration'] = round(report['duration'], 4)

        with sqlite3.connect(self.path2db) as conn:
            conn.execute(query, (
                report['status'],
                report['start_time'],
                report['duration'],
                report['actions_count'],
                report['cleaned_count'],
            ))

        logger.debug('Session report saved to database.')

    def get_history_csv(self) -> str:
        """Returns all sessions as a CSV string for the history endpoint."""
        output = StringIO()
        writer = csv.writer(output)
        
        with sqlite3.connect(self.path2db) as conn:
            cursor = conn.execute("SELECT * FROM sessions")
            # Write header
            writer.writerow([column[0] for column in cursor.description])
            # Write data
            writer.writerows(cursor.fetchall())
            
        return output.getvalue()