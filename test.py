from client import PolymarketClient

client = PolymarketClient()

# Test 1: Fetch tags
tags = client.get_tags()
print("Total tags:", len(tags))
print("First 3 tags:", tags[:3])

# Test 2: Fetch political events only (tag_id = 2)
events = client.get_events(limit=5, tag_id=2)
print("\nFetched events:", len(events))
print("First event title:", events[0]["title"])
