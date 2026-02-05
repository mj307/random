import json
import os
from typing import Dict, List
from client import PolymarketClient


class TagsAPI:
    def __init__(self, client: PolymarketClient, cache_file: str = "tags_cache.json"):
        # Shared API client
        self.client = client

        # Where we store tag mapping locally for speed
        self.cache_file = cache_file

    def _fetch_tags_page(self, limit: int, offset: int) -> List[dict]:
        """
        Fetch one page of tags from the API.
        """

        return self.client._get(
            "tags",
            params={
                "limit": limit,
                "offset": offset
            }
        )

    def fetch_all_tags(self) -> List[dict]:
        """
        Pull ALL tags using pagination.
        """

        all_tags = []
        offset = 0
        page_size = 100

        while True:
            batch = self._fetch_tags_page(page_size, offset)

            if not batch:
                break

            all_tags.extend(batch)
            offset += page_size

        return all_tags

    def build_tag_map(self) -> Dict[str, str]:
        """
        Build mapping: tag name -> tag id
        Example: {"Politics": "2", "Crypto": "21"}
        """

        tags = self.fetch_all_tags()

        tag_map = {}

        for tag in tags:
            label = tag.get("label")
            tag_id = str(tag.get("id"))

            if label:
                tag_map[label] = tag_id

        return tag_map

    def save_tag_map(self, tag_map: Dict[str, str]):
        """
        Save tag map locally so future runs are instant.
        """

        with open(self.cache_file, "w") as f:
            json.dump(tag_map, f, indent=2)

    def load_tag_map(self) -> Dict[str, str]:
        """
        Load cached tag map if it exists.
        """

        if not os.path.exists(self.cache_file):
            return {}

        with open(self.cache_file, "r") as f:
            return json.load(f)

    def get_tag_map(self, force_refresh: bool = False) -> Dict[str, str]:
        """
        Main public method.

        Uses cache if available.
        Re-fetches from API only when needed.
        """

        if not force_refresh:
            cached = self.load_tag_map()
            if cached:
                return cached

        # Fetch fresh from API
        tag_map = self.build_tag_map()
        self.save_tag_map(tag_map)

        return tag_map


# -------------------------
# SIMPLE TEST
# -------------------------

if __name__ == "__main__":
    client = PolymarketClient()
    tags_api = TagsAPI(client)

    tag_map = tags_api.get_tag_map(force_refresh=True)

    print("Total tags:", len(tag_map))

    # Print a few examples
    for i, (name, tag_id) in enumerate(tag_map.items()):
        print(name, "->", tag_id)
        if i >= 5:
            break
