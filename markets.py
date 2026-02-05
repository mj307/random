from client import PolymarketClient
from database import Database


client = PolymarketClient()
db = Database()


def fetch_political_markets(limit_per_page=50, max_pages=3):
    """
    Pull political events and store their markets cleanly.
    We use pagination so it scales without overloading.
    """

    offset = 0
    pages_fetched = 0

    while pages_fetched < max_pages:
        # Fetch political events only (tag_id = 2)
        events = client.get_events(
            limit=limit_per_page,
            offset=offset,
            tag_id=2
        )

        if not events:
            break

        for event in events:
            event_title = event["title"]

            for market in event.get("markets", []):
                market_id = market["id"]
                condition_id = market.get("conditionId")
                question = market["question"]

                volume = float(market.get("volume", 0))
                liquidity = float(market.get("liquidityAmm", 0))

                status = "closed" if market.get("closed") else "open"
                end_time = market.get("endDate")

                # Store cleaned market
                db.insert(
                    """
                    INSERT OR IGNORE INTO markets
                    (market_id, condition_id, event_title, question, volume, liquidity, status, end_time)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        market_id,
                        condition_id,
                        event_title,
                        question,
                        volume,
                        liquidity,
                        status,
                        end_time
                    )
                )

        print(f"Fetched page {pages_fetched + 1}")

        offset += limit_per_page
        pages_fetched += 1


# -----------------------
# Test ingestion
# -----------------------

if __name__ == "__main__":
    fetch_political_markets(limit_per_page=20, max_pages=2)

    rows = db.fetch_all("SELECT COUNT(*) as count FROM markets")
    print("Markets stored:", rows[0]["count"])

    sample = db.fetch_all("SELECT * FROM markets LIMIT 3")
    for row in sample:
        print(dict(row))
