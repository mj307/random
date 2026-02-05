import sqlite3


class Database:
    def __init__(self, db_name="polymarket.db"):
        # Connect to SQLite file (creates it if it doesn't exist)
        self.conn = sqlite3.connect(db_name)
        self.conn.row_factory = sqlite3.Row

        # Create tables when database starts
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()

        # Table for markets (clean + minimal)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS markets (
            market_id TEXT PRIMARY KEY,
            condition_id TEXT,
            event_title TEXT,
            question TEXT,
            volume REAL,
            liquidity REAL,
            status TEXT,
            end_time TEXT
        )
        """)

        # Table for trades (we'll use later)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS trades (
            trade_id TEXT PRIMARY KEY,
            condition_id TEXT,
            wallet TEXT,
            side TEXT,
            amount REAL,
            price REAL,
            timestamp TEXT
        )
        """)

        # Indexes make queries very fast (important for scale)
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_condition ON trades(condition_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wallet ON trades(wallet)")

        self.conn.commit()

    def insert(self, query, values):
        cursor = self.conn.cursor()
        try:
            cursor.execute(query, values)
            self.conn.commit()
        except sqlite3.IntegrityError:
            pass  # skip duplicates cleanly


    def fetch_all(self, query, values=()):
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        return cursor.fetchall()
