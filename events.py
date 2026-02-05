from typing import List, Optional
from client import PolymarketClient
from tags import TagsAPI


class Event:
    def __init__(self, raw: dict):
        # Clean readable fields
        self.id = raw.get("id")
        self.title = raw.get("title")
        self.description = raw.get("description")
        self.active = raw.get("active")
        self.volume = raw.get("volume")

        # Nested data
        self.markets = raw.get("markets", [])
        self.tags = raw.get("tags", [])

    def __repr__(self):
        return f"Event(title='{self.title}', markets={len(self.markets)}, volume={self.volume})"


class EventsAPI:
    def __init__(self, client: PolymarketClient):
        self.client = client

        # Load tag map once (cached locally)
        self.tags_api = TagsAPI(client)
        self.tag_map = self.tags_api.get_tag_map()

    def _resolve_tag_to_id(self, tag: str) -> Optional[str]:
        """
        Convert tag name into tag ID using cached map.
        """

        return self.tag_map.get(tag)

    def list_events(
        self,
        limit: int = 20,
        tag: Optional[str] = None,
        active: Optional[bool] = None,
    ) -> List[Event]:
        """
        Fetch clean Event objects quickly using API filters.
        """

        tag_id = None

        # Convert tag name -> tag ID if provided
        if tag:
            tag_id = self._resolve_tag_to_id(tag)
            if not tag_id:
                raise ValueError(f"Unknown tag: {tag}")

        # Pull exactly what we need from API (fast)
        raw_events = self.client.paginate_events(
            max_results=limit,
            tag_id=tag_id,
            active=active
        )

        # Convert raw JSON to Event objects
        return [Event(e) for e in raw_events]


# -------------------------
# SIMPLE TEST
# -------------------------

if __name__ == "__main__":
    client = PolymarketClient()
    events_api = EventsAPI(client)

    events = events_api.list_events(
        limit=5,
        tag="Politics"
    )

    print("Fetched:", len(events))
    for e in events:
        print(e)
