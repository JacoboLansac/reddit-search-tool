"""
Reddit Post Scraper (No Authentication Required)
Uses Reddit's public JSON API to fetch posts and comments
"""

import requests
import json
from datetime import datetime


def fetch_reddit_post(post_url: str) -> dict:
    """
    Fetch a Reddit post and comments using the public JSON API
    No authentication required!

    Args:
        post_url: URL of the Reddit post

    Returns:
        Dictionary containing the post and all comments
    """

    # Add .json to the URL to get JSON data
    json_url = post_url.rstrip('/') + '.json'

    # Set a user agent (Reddit requires this)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }

    # Fetch the data
    response = requests.get(json_url, headers=headers)
    response.raise_for_status()

    data = response.json()

    # Reddit returns an array with [post_data, comments_data]
    post_listing = data[0]['data']['children'][0]['data']
    comments_listing = data[1]['data']['children']

    # Structure the main post
    post_data = {
        "post": {
            "id": post_listing.get('id'),
            "title": post_listing.get('title'),
            "author": post_listing.get('author', '[deleted]'),
            "created_utc": post_listing.get('created_utc'),
            "created_datetime": datetime.fromtimestamp(post_listing.get('created_utc', 0)).isoformat(),
            "score": post_listing.get('score'),
            "upvote_ratio": post_listing.get('upvote_ratio'),
            "num_comments": post_listing.get('num_comments'),
            "url": post_listing.get('url'),
            "permalink": f"https://www.reddit.com{post_listing.get('permalink')}",
            "selftext": post_listing.get('selftext'),
            "subreddit": post_listing.get('subreddit'),
            "link_flair_text": post_listing.get('link_flair_text'),
            "distinguished": post_listing.get('distinguished'),
            "stickied": post_listing.get('stickied'),
            "edited": post_listing.get('edited')
        },
        "comments": []
    }

    def structure_comment(comment_data):
        """Recursively structure a comment and its replies"""

        # Skip "more" comments objects
        if comment_data.get('kind') == 'more':
            return None

        data = comment_data.get('data', {})

        # Skip if no body (deleted or removed)
        if not data.get('body'):
            return None

        comment_dict = {
            "id": data.get('id'),
            "author": data.get('author', '[deleted]'),
            "body": data.get('body'),
            "created_utc": data.get('created_utc'),
            "created_datetime": datetime.fromtimestamp(data.get('created_utc', 0)).isoformat() if data.get('created_utc') else None,
            "score": data.get('score'),
            "is_submitter": data.get('is_submitter', False),
            "distinguished": data.get('distinguished'),
            "stickied": data.get('stickied', False),
            "permalink": f"https://www.reddit.com{data.get('permalink')}" if data.get('permalink') else None,
            "parent_id": data.get('parent_id'),
            "depth": data.get('depth', 0),
            "replies": []
        }

        # Process replies
        replies = data.get('replies')
        if replies and isinstance(replies, dict):
            reply_children = replies.get('data', {}).get('children', [])
            for reply in reply_children:
                structured_reply = structure_comment(reply)
                if structured_reply:
                    comment_dict['replies'].append(structured_reply)

        return comment_dict

    # Process all comments
    for comment_obj in comments_listing:
        structured = structure_comment(comment_obj)
        if structured:
            post_data['comments'].append(structured)

    return post_data


def filter_post_data(data: dict) -> dict:
    """Filter a single post's data to keep only selected fields"""

    def filter_comment(comment):
        """Filter comment to keep only specified fields"""
        filtered = {
            "author": comment.get('author'),
            "body": comment.get('body'),
            "score": comment.get('score'),
            "replies": [filter_comment(reply) for reply in comment.get('replies', [])]
        }
        return filtered

    # Filter post data
    filtered_data = {
        "post": {
            "title": data['post'].get('title'),
            "author": data['post'].get('author'),
            "upvote_ratio": data['post'].get('upvote_ratio'),
            "body": data['post'].get('selftext'),
            "score": data['post'].get('score')
        },
        "comments": [filter_comment(comment) for comment in data.get('comments', [])]
    }

    return filtered_data


def scrape_reddit_links(post_urls: list[str]) -> list[dict]:
    """
    Scrape multiple Reddit posts and return structured data

    Args:
        post_urls: List of Reddit post URLs

    Returns:
        List of post dictionaries with filtered data
    """
    all_posts = []

    for post_url in post_urls:
        try:
            post_data = fetch_reddit_post(post_url)
            filtered_data = filter_post_data(post_data)
            all_posts.append(filtered_data)
        except Exception as e:
            print(f"Error fetching {post_url}: {e}")
            continue

    return all_posts


def save_posts_to_json(posts: list[dict], filename: str) -> None:
    """
    Save posts to a JSON file

    Args:
        posts: List of post dictionaries
        filename: Output filename
    """
    # Save as array if multiple posts, single object if one post
    output_data = posts if len(posts) > 1 else posts[0] if posts else {}

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
