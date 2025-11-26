"""
Simple Reddit Post Scraper (No Authentication Required)
Uses Reddit's public JSON API to fetch posts and comments
"""

import requests
import json
import argparse
from datetime import datetime

def fetch_reddit_post_simple(post_url):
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
    print(f"Fetching: {json_url}")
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


def filter_post_data(data):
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


def save_to_json(data_list, filename="reddit_post.json"):
    """Save the structured data to a JSON file with only selected fields

    Args:
        data_list: Either a single post dict or a list of post dicts
        filename: Output filename
    """
    # Handle both single post and list of posts
    if isinstance(data_list, dict):
        data_list = [data_list]

    # Filter all posts
    filtered_posts = [filter_post_data(data) for data in data_list]

    # Save as array if multiple posts, single object if one post
    output_data = filtered_posts if len(filtered_posts) > 1 else filtered_posts[0]

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    print(f"Data saved to {filename}")


def print_comment_tree(comment, indent=0):
    """Print comments in a tree structure"""
    prefix = "  " * indent
    author = comment['author']
    body_preview = comment['body'][:80].replace('\n', ' ')
    print(f"{prefix}├─ {author}: {body_preview}...")
    
    for reply in comment.get('replies', []):
        print_comment_tree(reply, indent + 1)


# Example usage
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Fetch Reddit posts and comments using the public JSON API')
    parser.add_argument('post_urls', nargs='+', help='URL(s) of the Reddit post(s) to fetch')
    parser.add_argument('-o', '--output', default='reddit_post.json', help='Output filename (default: reddit_post.json)')

    args = parser.parse_args()

    try:
        print(f"Fetching {len(args.post_urls)} Reddit post(s) (no authentication needed)...\n")

        all_posts = []

        for post_url in args.post_urls:
            try:
                post_data = fetch_reddit_post_simple(post_url)
                all_posts.append(post_data)

                # Display post info
                print("=" * 80)
                print(f"Title: {post_data['post']['title']}")
                print(f"Author: u/{post_data['post']['author']}")
                print(f"Subreddit: r/{post_data['post']['subreddit']}")
                print(f"Score: {post_data['post']['score']}")
                print(f"Comments: {post_data['post']['num_comments']}")
                print(f"Created: {post_data['post']['created_datetime']}")
                print("=" * 80)

                if post_data['post']['selftext']:
                    print(f"\nPost Text:\n{post_data['post']['selftext'][:200]}{'...' if len(post_data['post']['selftext']) > 200 else ''}\n")

                # Display comments
                print(f"Fetched {len(post_data['comments'])} top-level comments\n")

            except Exception as e:
                print(f"Error fetching {post_url}: {e}")
                continue

        if not all_posts:
            print("No posts were successfully fetched.")
            exit(1)

        # Save all posts to JSON
        save_to_json(all_posts, args.output)

        # Print statistics
        total_comments = sum(len(post['comments']) for post in all_posts)
        print(f"\n✓ Successfully fetched {len(all_posts)} post(s) with {total_comments} total top-level comments")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()