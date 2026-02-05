from database import Database
import statistics

db = Database()


def top_whales(limit=10):
    """
    Wallets that traded the most total volume
    """

    rows = db.fetch_all("""
        SELECT wallet, SUM(amount * price) as total_volume
        FROM trades
        GROUP BY wallet
        ORDER BY total_volume DESC
        LIMIT ?
    """, (limit,))

    return rows


def abnormal_trade_sizes():
    """
    Detect trades much larger than normal
    (simple anomaly detection using statistics)
    """

    rows = db.fetch_all("SELECT amount FROM trades")

    if not rows:
        return []

    sizes = [r["amount"] for r in rows]

    avg = statistics.mean(sizes)
    std = statistics.stdev(sizes) if len(sizes) > 1 else 0

    # anything 3 standard deviations above normal = suspicious
    threshold = avg + 3 * std

    suspicious = db.fetch_all("""
        SELECT *
        FROM trades
        WHERE amount > ?
        ORDER BY amount DESC
    """, (threshold,))

    return suspicious


def late_market_trades(seconds_before_close=3600):
    """
    Find trades close to market end (possible insider trading)
    """

    rows = db.fetch_all("""
        SELECT t.*, m.end_time
        FROM trades t
        JOIN markets m
        ON t.condition_id = m.condition_id
    """)

    suspicious = []

    for r in rows:
        try:
            trade_time = int(r["timestamp"])
            # end_time is ISO string so skip complex parsing for now
            # (we’ll upgrade this later)
            suspicious.append(r)
        except:
            pass

    return suspicious


if __name__ == "__main__":
    print("\nTOP WHALES")
    for w in top_whales():
        print(w["wallet"], round(w["total_volume"], 2))

    print("\nABNORMAL TRADES")
    for t in abnormal_trade_sizes()[:5]:
        print(t["wallet"], t["amount"], t["price"])
