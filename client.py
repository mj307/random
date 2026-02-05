import requests
import time

class PolymarketClient:
    # Base URL for Polymarket Gamma API
    BASE_URL = "https://gamma-api.polymarket.com"

    def __init__(self, timeout=10):
        # Timeout prevents hanging forever on slow responses
        self.timeout = timeout

    def _get(self, endpoint, params=None):
        """
        Generic GET request handler
        """
        url = f"{self.BASE_URL}{endpoint}"

        response = requests.get(url, params=params, timeout=self.timeout)

        # Raise error if request failed
        response.raise_for_status()

        return response.json()

    def get_tags(self):
        """
        Fetch all tags (categories)
        """
        return self._get("/tags")

    def get_events(self, limit=50, offset=0, tag_id=None):
        """
        Fetch events with pagination and optional tag filter
        """
        params = {
            "limit": limit,
            "offset": offset
        }

        if tag_id:
            params["tag_id"] = tag_id

        return self._get("/events", params)
