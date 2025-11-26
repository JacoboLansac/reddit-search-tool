"""
Google Reddit Search Module
Searches Google for Reddit posts about a specific topic with opinion/experience keywords
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")


def google_reddit_search(query_term: str, num_results: int = 10) -> list[str]:
    """
    Perform a Google Custom Search for Reddit posts with opinion/experience keywords.

    Args:
        query_term: The main search term (e.g., "collabstr")
        num_results: Number of Reddit links to return (default: 10)

    Returns:
        List of Reddit post URLs
    """
    if not GOOGLE_API_KEY or not GOOGLE_CSE_ID:
        raise ValueError("GOOGLE_API_KEY and GOOGLE_CSE_ID must be set in .env file")

    # Build the search query
    search_query = f'''"{query_term}" (inurl:comments OR inurl:thread) ("I think" OR "I feel" OR "I was" OR "I have been" OR "I experienced" OR "my experience" OR "in my opinion" OR "IMO" OR "my biggest struggle" OR "my biggest fear" OR "I found that" OR "I learned" OR "I realized" OR "my advice" OR "struggles" OR "problems" OR "problem" OR "issues" OR "issue" OR "challenge" OR "challenges" OR "difficulties" OR "hardships" OR "pain point" OR "barriers" OR "obstacles" OR "concerns" OR "frustrations" OR "worries" OR "hesitations" OR "what I wish I knew" OR "what I regret")'''

    reddit_links = []

    try:
        # Google Custom Search API allows max 10 results per request
        # We'll need to paginate if more results are requested
        start_index = 1

        while len(reddit_links) < num_results:
            # Calculate how many results to fetch in this request
            results_to_fetch = min(10, num_results - len(reddit_links))

            # Google Custom Search API endpoint
            url = "https://www.googleapis.com/customsearch/v1"

            params = {
                "key": GOOGLE_API_KEY,
                "cx": GOOGLE_CSE_ID,
                "q": search_query,
                "siteSearch": "reddit.com",
                "num": results_to_fetch,
                "start": start_index
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            # Extract links from search results
            if "items" in data:
                for item in data["items"]:
                    reddit_links.append(item["link"])
            else:
                # No more results available
                break

            # Check if we need to fetch more results
            if len(reddit_links) >= num_results or "items" not in data or len(data["items"]) < results_to_fetch:
                break

            # Update start index for next page
            start_index += 10

        return reddit_links[:num_results]

    except requests.RequestException as e:
        raise RuntimeError(f"Error performing search: {e}")
    except KeyError as e:
        raise RuntimeError(f"Error parsing API response: {e}")
