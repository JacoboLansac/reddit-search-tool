"""
Reddit Research CLI
Typer-based CLI for searching and scraping Reddit posts via Google
"""

import typer
from typing import List
from pathlib import Path

from src.search import google_reddit_search
from src.scraper import scrape_reddit_links, save_posts_to_json

app = typer.Typer(help="Reddit Research - Search and scrape Reddit posts via Google")


@app.command()
def google_search(
    keyword: str = typer.Argument(..., help="Search keyword to find Reddit posts about"),
    num_results: int = typer.Option(10, "--num-results", "-n", help="Number of results to return")
):
    """
    Search Google for Reddit posts about a keyword and print the links
    """
    try:
        links = google_reddit_search(keyword, num_results=num_results)

        if links:
            typer.echo(f"Found {len(links)} Reddit links for '{keyword}':\n")
            for link in links:
                typer.echo(link)
        else:
            typer.echo("No Reddit links found.")

    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(code=1)


@app.command()
def inspect_links(
    links: List[str] = typer.Argument(..., help="Reddit post URLs to inspect"),
    output: str = typer.Option(None, "--output", "-o", help="Output JSON file path (in data/ directory)"),
    save: bool = typer.Option(True, "--save/--no-save", help="Save results to JSON file")
):
    """
    Parse Reddit links and combine them into a single dictionary, optionally saving to JSON
    """
    try:
        posts = scrape_reddit_links(links)

        if not posts:
            typer.echo("No posts were successfully scraped.", err=True)
            raise typer.Exit(code=1)

        # Print summary
        typer.echo(f"Successfully scraped {len(posts)} post(s)\n")
        for i, post in enumerate(posts, 1):
            typer.echo(f"{i}. {post['post']['title']}")
            typer.echo(f"   Author: {post['post']['author']}, Score: {post['post']['score']}, Comments: {len(post['comments'])}")

        # Save to JSON if requested
        if save:
            if output is None:
                output = "scraped_posts.json"

            # Ensure output is in data/ directory
            output_path = Path("data") / output
            save_posts_to_json(posts, str(output_path))
            typer.echo(f"\nSaved to {output_path}")

    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(code=1)


@app.command()
def campaign_search(
    keyword: str = typer.Argument(..., help="Search keyword for the campaign"),
    num_results: int = typer.Option(10, "--num-results", "-n", help="Number of results to search for"),
    output: str = typer.Option(None, "--output", "-o", help="Output JSON file path (in data/ directory)"),
    save: bool = typer.Option(True, "--save/--no-save", help="Save results to JSON file")
):
    """
    Perform Google search for Reddit posts, scrape them, and print the results
    """
    try:
        # Step 1: Search Google for Reddit links
        typer.echo(f"Searching for Reddit posts about '{keyword}'...")
        links = google_reddit_search(keyword, num_results=num_results)

        if not links:
            typer.echo("No Reddit links found.")
            raise typer.Exit(code=1)

        typer.echo(f"Found {len(links)} links\n")

        # Step 2: Scrape the Reddit posts
        typer.echo("Scraping Reddit posts...")
        posts = scrape_reddit_links(links)

        if not posts:
            typer.echo("No posts were successfully scraped.", err=True)
            raise typer.Exit(code=1)

        # Step 3: Print results
        typer.echo(f"\nSuccessfully scraped {len(posts)} post(s):\n")
        typer.echo("=" * 80)

        for i, post in enumerate(posts, 1):
            typer.echo(f"\n{i}. {post['post']['title']}")
            typer.echo(f"   Author: u/{post['post']['author']}")
            typer.echo(f"   Score: {post['post']['score']}")
            typer.echo(f"   Upvote Ratio: {post['post']['upvote_ratio']}")
            typer.echo(f"   Comments: {len(post['comments'])} top-level comments")

            if post['post']['body']:
                preview = post['post']['body'][:150].replace('\n', ' ')
                typer.echo(f"   Preview: {preview}{'...' if len(post['post']['body']) > 150 else ''}")

            typer.echo("-" * 80)

        # Save to JSON if requested
        if save:
            if output is None:
                output = f"{keyword.replace(' ', '_')}_campaign.json"

            # Ensure output is in data/ directory
            output_path = Path("data") / output
            save_posts_to_json(posts, str(output_path))
            typer.echo(f"\nSaved to {output_path}")

    except Exception as e:
        typer.echo(f"Error: {e}", err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
