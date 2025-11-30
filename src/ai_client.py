"""
AI Client for pain point analysis
Supports Claude (Anthropic) and ChatGPT (OpenAI)
"""

import os
from typing import List, Dict
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def format_reddit_posts_for_analysis(posts: List[Dict]) -> str:
    """
    Format Reddit posts into a single string for AI analysis

    Args:
        posts: List of post dictionaries with 'post' and 'comments' keys

    Returns:
        Formatted string with posts separated by ---
    """
    formatted_sections = []

    for post_data in posts:
        post = post_data['post']
        comments = post_data['comments']

        # Format post
        section = f"## Post: {post['title']}\n\n"
        section += f"**Author:** u/{post['author']}\n"
        section += f"**Score:** {post['score']}\n"
        section += f"**Upvote Ratio:** {post['upvote_ratio']}\n\n"

        if post.get('body'):
            section += f"**Post Body:**\n{post['body']}\n\n"

        # Format comments
        if comments:
            section += "### Comments:\n\n"

            def format_comment(comment, indent=0):
                """Recursively format comments and replies"""
                text = ""
                prefix = "  " * indent + "- "
                text += f"{prefix}**u/{comment['author']}** (score: {comment['score']}): {comment['body']}\n"

                # Process replies
                for reply in comment.get('replies', []):
                    text += format_comment(reply, indent + 1)

                return text

            for comment in comments:
                section += format_comment(comment)

        formatted_sections.append(section)

    return "\n---\n\n".join(formatted_sections)


def analyze_with_claude(posts: List[Dict], prompt_template: str, api_key: str = None, model: str = "claude-sonnet-4-20250514") -> str:
    """
    Analyze Reddit posts using Claude API

    Args:
        posts: List of post dictionaries
        prompt_template: The analysis prompt (pain point extractor instructions)
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
        model: Claude model to use

    Returns:
        AI analysis response
    """
    try:
        from anthropic import Anthropic
    except ImportError:
        raise ImportError("anthropic package not installed. Run: uv add anthropic")

    if api_key is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")

    client = Anthropic(api_key=api_key)

    # Format posts
    reddit_data = format_reddit_posts_for_analysis(posts)

    # Combine prompt template with Reddit data
    full_prompt = f"{prompt_template}\n\n{reddit_data}"

    # Call Claude API
    message = client.messages.create(
        model=model,
        max_tokens=8000,
        messages=[
            {"role": "user", "content": full_prompt}
        ]
    )

    return message.content[0].text


def analyze_with_openai(posts: List[Dict], prompt_template: str, api_key: str = None, model: str = "gpt-4o") -> str:
    """
    Analyze Reddit posts using OpenAI API

    Args:
        posts: List of post dictionaries
        prompt_template: The analysis prompt (pain point extractor instructions)
        api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
        model: OpenAI model to use

    Returns:
        AI analysis response
    """
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("openai package not installed. Run: uv add openai")

    if api_key is None:
        api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set")

    client = OpenAI(api_key=api_key)

    # Format posts
    reddit_data = format_reddit_posts_for_analysis(posts)

    # Combine prompt template with Reddit data
    full_prompt = f"{prompt_template}\n\n{reddit_data}"

    # Call OpenAI API
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": full_prompt}
        ],
        max_tokens=8000
    )

    return response.choices[0].message.content


def analyze_pain_points(posts: List[Dict], provider: str = "openai", api_key: str = None) -> str:
    """
    Analyze Reddit posts for pain points using AI

    Args:
        posts: List of post dictionaries from scraper
        provider: AI provider ('claude' or 'openai')
        api_key: API key (optional, uses environment variable if not provided)

    Returns:
        Pain point analysis from AI
    """
    # Load the pain point extractor prompt
    prompt_path = Path(__file__).parent / "paint_point_extractor.md"

    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt template not found at {prompt_path}")

    with open(prompt_path, 'r', encoding='utf-8') as f:
        prompt_template = f.read()

    # Call appropriate AI provider
    if provider.lower() == "claude":
        return analyze_with_claude(posts, prompt_template, api_key)
    elif provider.lower() == "openai":
        return analyze_with_openai(posts, prompt_template, api_key)
    else:
        raise ValueError(f"Unknown provider: {provider}. Use 'claude' or 'openai'")
