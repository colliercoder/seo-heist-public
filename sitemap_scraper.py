#!/usr/bin/env python3
"""
SEO Heist - Sitemap Scraper
Extracts blog post URLs and titles from competitor sitemaps.
"""

import requests
import json
import re
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional
import time

# EDIT THIS — the competitors (or any site) whose sitemaps you want to mine for
# content ideas. Replace these example entries with your own.
#
# Fields:
#   name:            Display name in logs/output
#   sitemap_url:     URL to the sitemap.xml (or sitemap index)
#   base_url:        Domain root, for reference
#   url_pattern:     Regex of URLs to INCLUDE (default r".*" = all)
#   exclude_pattern: Regex of URLs to EXCLUDE (careers, legal, locale dirs, etc.)
#
# Tip: point at competitors whose blogs consistently rank for keywords you want.
COMPETITORS = {
    "example-one": {
        "name": "Example Competitor One",
        "sitemap_url": "https://example.com/sitemap.xml",
        "base_url": "https://example.com",
        "url_pattern": r".*",
        "exclude_pattern": r"/(careers|privacy|terms|legal)$",
    },
    # Add more competitors:
    # "example-two": {
    #     "name": "Example Competitor Two",
    #     "sitemap_url": "https://example2.com/sitemap.xml",
    #     "base_url": "https://example2.com",
    #     "url_pattern": r".*",
    #     "exclude_pattern": r"/(de/|careers|privacy|terms|legal)$",
    # },
}


@dataclass
class BlogPost:
    """Represents a scraped blog post."""
    url: str
    slug: str
    competitor: str
    lastmod: Optional[str] = None
    title: Optional[str] = None
    scraped_at: str = None

    def __post_init__(self):
        if self.scraped_at is None:
            self.scraped_at = datetime.now().isoformat()


def fetch_sitemap(url: str, timeout: int = 30) -> Optional[str]:
    """Fetch sitemap XML content."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None


def parse_sitemap_urls(xml_content: str, url_pattern: str, exclude_pattern: str = None) -> list[dict]:
    """Parse sitemap XML and extract URLs matching pattern.

    Args:
        xml_content: Raw XML sitemap content
        url_pattern: Regex pattern for URLs to include
        exclude_pattern: Regex pattern for URLs to exclude (optional)
    """
    urls = []

    # Check if it's a sitemap index (contains references to other sitemaps)
    if '<sitemapindex' in xml_content:
        # Extract sitemap locations
        sitemap_locs = re.findall(r'<loc>([^<]+)</loc>', xml_content)
        for loc in sitemap_locs:
            if 'sitemap' in loc.lower() and loc.endswith('.xml'):
                sub_content = fetch_sitemap(loc)
                if sub_content:
                    urls.extend(parse_sitemap_urls(sub_content, url_pattern, exclude_pattern))
        return urls

    # Extract all URL entries using regex (handles namespace issues)
    # Find all <url>...</url> blocks
    url_blocks = re.findall(r'<url>(.*?)</url>', xml_content, re.DOTALL)

    for block in url_blocks:
        # Extract loc (URL)
        loc_match = re.search(r'<loc>([^<]+)</loc>', block)
        if not loc_match:
            continue

        url = loc_match.group(1)

        # Filter by include pattern
        if not re.search(url_pattern, url):
            continue

        # Filter by exclude pattern
        if exclude_pattern and re.search(exclude_pattern, url):
            continue

        # Skip homepage-only URLs (just the domain)
        if url.rstrip('/').count('/') <= 2:  # e.g., https://example.com
            continue

        # Extract lastmod if present
        lastmod_match = re.search(r'<lastmod>([^<]+)</lastmod>', block)
        lastmod = lastmod_match.group(1) if lastmod_match else None

        urls.append({
            "url": url,
            "lastmod": lastmod
        })

    return urls


def extract_slug(url: str) -> str:
    """Extract slug from URL."""
    # Remove trailing slash
    url = url.rstrip('/')
    # Get last path segment
    slug = url.split('/')[-1]
    return slug


def scrape_competitor(competitor_id: str) -> list[BlogPost]:
    """Scrape blog posts from a single competitor."""
    config = COMPETITORS.get(competitor_id)
    if not config:
        print(f"Unknown competitor: {competitor_id}")
        return []

    print(f"\nScraping {config['name']}...")

    xml_content = fetch_sitemap(config['sitemap_url'])
    if not xml_content:
        return []

    urls = parse_sitemap_urls(
        xml_content,
        config.get('url_pattern', config.get('blog_pattern', r'.*')),
        config.get('exclude_pattern')
    )

    posts = []
    for url_data in urls:
        post = BlogPost(
            url=url_data['url'],
            slug=extract_slug(url_data['url']),
            competitor=competitor_id,
            lastmod=url_data['lastmod']
        )
        posts.append(post)

    print(f"  Found {len(posts)} blog posts")
    return posts


def scrape_all_competitors() -> dict:
    """Scrape all competitors and return consolidated data."""
    all_posts = {}

    for competitor_id in COMPETITORS:
        posts = scrape_competitor(competitor_id)
        all_posts[competitor_id] = [asdict(p) for p in posts]
        time.sleep(1)  # Be respectful

    return all_posts


def save_results(data: dict, output_dir: Path = None):
    """Save scraped data to JSON files."""
    if output_dir is None:
        output_dir = Path(__file__).parent / "data"

    output_dir.mkdir(parents=True, exist_ok=True)

    # Save combined file
    combined_path = output_dir / "all_competitors.json"
    with open(combined_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\nSaved combined data to {combined_path}")

    # Save individual files
    for competitor_id, posts in data.items():
        filepath = output_dir / f"{competitor_id}.json"
        with open(filepath, 'w') as f:
            json.dump(posts, f, indent=2)
        print(f"Saved {len(posts)} posts to {filepath}")

    # Save summary
    summary = {
        "scraped_at": datetime.now().isoformat(),
        "competitors": {
            cid: {
                "name": COMPETITORS[cid]["name"],
                "count": len(posts)
            }
            for cid, posts in data.items()
        },
        "total_posts": sum(len(posts) for posts in data.values())
    }

    summary_path = output_dir / "summary.json"
    with open(summary_path, 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"\nSummary: {summary['total_posts']} total posts scraped")

    return summary


def main():
    """Main entry point."""
    print("=" * 60)
    print("SEO Heist - Sitemap Scraper")
    print("=" * 60)

    data = scrape_all_competitors()
    summary = save_results(data)

    print("\n" + "=" * 60)
    print("Scraping Complete!")
    print("=" * 60)
    for cid, info in summary["competitors"].items():
        print(f"  {info['name']}: {info['count']} posts")
    print(f"\n  TOTAL: {summary['total_posts']} posts")


if __name__ == "__main__":
    main()
