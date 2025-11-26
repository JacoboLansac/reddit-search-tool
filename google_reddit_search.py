"""
Google Reddit Search Script
Searches Google for Reddit posts about a specific topic with opinion/experience keywords
"""

import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus, urlparse
import argparse
from dotenv import load_dotenv

# Load environment variables from .env file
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
        print("Error: GOOGLE_API_KEY and GOOGLE_CSE_ID must be set in .env file")
        return []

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
        print(f"Error performing search: {e}")
        return []
    except KeyError as e:
        print(f"Error parsing API response: {e}")
        return []


def main():
    """Main function to execute the search"""
    parser = argparse.ArgumentParser(description="Search Google for Reddit posts about a topic")
    parser.add_argument("query_term", type=str, help="The search term to query")
    parser.add_argument("--num-results", type=int, default=10, help="Number of results to return (default: 10)")

    args = parser.parse_args()

    print(f"Searching Google for Reddit posts about '{args.query_term}'...")
    print("=" * 70)

    reddit_links = google_reddit_search(args.query_term, num_results=args.num_results)

    if reddit_links:
        print(f"\nFound {len(reddit_links)} Reddit links:\n")
        for i, link in enumerate(reddit_links, 1):
            print(f"{i}. {link}")
    else:
        print("\nNo Reddit links found or error occurred.")
        print("\nNote: Google may block automated requests. Consider using:")
        print("- Google Custom Search API (requires API key)")
        print("- SerpAPI or similar services")
        print("- Adding delays between requests")


if __name__ == "__main__":
    main()
