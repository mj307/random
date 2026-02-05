import requests
from database import Database

# Initialize database connection
db = Database()

# Polymarket public trades API (REST)
TRADES_URL = "https://data-api.polymarket.com/trades"


def fetch_trades(condition_id, limit=100):
    """
    Fetch recent trades for a specific market (condition_id)
    """

    params = {
        "limit": limit,
        "market": condition_id   # Polymarket uses condition_id as "market"
    }

    response = requests.get(TRADES_URL, params=params)

    # Raise error if request failed
    response.raise_for_status()

    # Return list of trade dictionaries
    return response.json()


def store_trades(trades):
    """
    Store trades into SQLite database
    """

    for t in trades:
        db.insert("""
        INSERT OR IGNORE INTO trades (
            trade_id,
            condition_id,
            wallet,
            side,
            amount,
            price,
            timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            t["transactionHash"],   # unique blockchain transaction
            t["conditionId"],       # market identifier
            t["proxyWallet"],       # user wallet address
            t["side"],              # BUY or SELL
            float(t["size"]),       # amount traded
            float(t["price"]),      # price at trade
            str(t["timestamp"])     # unix timestamp as string
        ))


def fetch_and_store_for_one_market():
    """
    Pull one market from database and ingest its trades (for testing)
    """

    row = db.fetch_all("""
        SELECT condition_id 
        FROM markets 
        LIMIT 1
    """)

    if not row:
        print("No markets found in database.")
        return

    condition_id = row[0]["condition_id"]

    print("Fetching trades for:", condition_id)

    trades = fetch_trades(condition_id)

    print("Fetched:", len(trades))

    if trades:
        print("Sample trade:", trades[0])

    store_trades(trades)

    total = db.fetch_all("SELECT COUNT(*) as c FROM trades")[0]["c"]

    print("Trades stored:", total)


if __name__ == "__main__":
    fetch_and_store_for_one_market()
