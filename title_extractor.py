#!/usr/bin/env python3
"""
SEO Heist - Title Extractor
Extracts and enriches blog post titles from scraped data.
"""

import json
import re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from datetime import datetime

DATA_DIR = Path(__file__).parent / "data"


def slug_to_title(slug: str) -> str:
    """Convert URL slug to readable title."""
    # Replace hyphens and underscores with spaces
    title = slug.replace('-', ' ').replace('_', ' ')
    # Handle common patterns
    title = re.sub(r'\s+', ' ', title)  # Multiple spaces to one
    # Title case, but handle common words
    title = title.title()
    # Fix common lowercase words
    lowercase_words = ['a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at',
                       'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is',
                       'vs', 'how', 'why', 'what', 'when', 'your']
    words = title.split()
    for i, word in enumerate(words):
        if word.lower() in lowercase_words and i > 0:
            words[i] = word.lower()
    title = ' '.join(words)
    return title


def fetch_page_title(url: str, timeout: int = 10) -> str | None:
    """Fetch actual page title from URL."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()

        # Extract title from HTML
        match = re.search(r'<title[^>]*>([^<]+)</title>', response.text, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            # Clean up common title suffixes ("Post Title | Site Name").
            # EDIT this regex to strip your competitors' site-name suffixes.
            # Example: r'\s*[|–-]\s*(CompetitorOne|CompetitorTwo).*$'
            title = re.sub(r'\s*[|–-]\s*[A-Z][A-Za-z0-9 ]{2,40}$', '', title)
            return title
    except Exception as e:
        pass
    return None


def extract_keywords(title: str) -> list[str]:
    """Extract key terms from a title for SEO."""
    # Remove stop words
    stop_words = {'a', 'an', 'the', 'and', 'or', 'but', 'in', 'on', 'at',
                  'to', 'for', 'of', 'with', 'by', 'from', 'as', 'is', 'are',
                  'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
                  'do', 'does', 'did', 'will', 'would', 'could', 'should',
                  'may', 'might', 'must', 'shall', 'can', 'this', 'that',
                  'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
                  'my', 'your', 'his', 'her', 'its', 'our', 'their', 'what',
                  'which', 'who', 'whom', 'when', 'where', 'why', 'how', 'all',
                  'each', 'every', 'both', 'few', 'more', 'most', 'other',
                  'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same',
                  'so', 'than', 'too', 'very', 's', 't', 'just', 'now', 'get'}

    # Clean and tokenize
    words = re.findall(r'\b[a-z0-9]+\b', title.lower())
    keywords = [w for w in words if w not in stop_words and len(w) > 2]
    return keywords


def categorize_post(title: str, url: str) -> str:
    """Categorize post by topic.

    EDIT the keyword lists below to match your niche. These categories feed into
    priority scoring and visual/prompt templates. The ordering matters: the first
    match wins, so put your highest-priority category first.
    """
    title_lower = title.lower()
    url_lower = url.lower()

    # Comparison / Alternatives (great for SEO heist)
    if any(kw in title_lower for kw in ['vs', 'alternative', 'comparison', 'compare',
                                         'best', 'top', 'review']):
        return 'comparison'

    # AI/Automation topics
    if any(kw in title_lower for kw in ['ai', 'artificial intelligence', 'automation',
                                         'agent', 'llm', 'gpt', 'chatbot', 'workflow',
                                         'assistant', 'bot']):
        return 'ai_automation'

    # Business/Pricing topics
    if any(kw in title_lower for kw in ['pricing', 'business', 'revenue', 'roi',
                                         'client', 'agency', 'cost', 'enterprise']):
        return 'business'

    # Tutorial/How-to
    if any(kw in title_lower for kw in ['how to', 'guide', 'tutorial', 'step by step',
                                         'learn', 'ultimate', 'complete', 'getting started']):
        return 'tutorial'

    # Integration/Tools
    if any(kw in title_lower for kw in ['integration', 'connect', 'api', 'tool',
                                         'software', 'platform', 'webhook', 'zapier',
                                         'crm', 'salesforce', 'hubspot']):
        return 'integration'

    # Features
    if any(kw in url_lower for kw in ['/feature', '/product', '/capability']):
        return 'feature'

    return 'general'


def process_posts(posts: list[dict], fetch_titles: bool = False) -> list[dict]:
    """Process posts to add titles and metadata."""
    enriched = []

    for post in posts:
        # Generate title from slug if not already set
        if not post.get('title'):
            if fetch_titles:
                post['title'] = fetch_page_title(post['url'])
            if not post.get('title'):
                post['title'] = slug_to_title(post['slug'])

        # Add keywords and category
        post['keywords'] = extract_keywords(post['title'])
        post['category'] = categorize_post(post['title'], post['url'])

        enriched.append(post)

    return enriched


def load_and_process_all(fetch_titles: bool = False) -> dict:
    """Load all scraped data and enrich with titles."""
    combined_path = DATA_DIR / "all_competitors.json"

    with open(combined_path) as f:
        all_data = json.load(f)

    enriched_data = {}
    total_processed = 0

    for competitor_id, posts in all_data.items():
        print(f"Processing {competitor_id}... ({len(posts)} posts)")
        enriched_posts = process_posts(posts, fetch_titles=fetch_titles)
        enriched_data[competitor_id] = enriched_posts
        total_processed += len(enriched_posts)

    return enriched_data


def generate_content_ideas(enriched_data: dict) -> list[dict]:
    """Generate content ideas from competitor posts."""
    ideas = []

    for competitor_id, posts in enriched_data.items():
        for post in posts:
            # Create content idea with angle variations
            idea = {
                'original_title': post['title'],
                'original_url': post['url'],
                'competitor': competitor_id,
                'keywords': post['keywords'],
                'category': post['category'],
                'suggested_angles': generate_angles(post['title']),
                'priority': calculate_priority(post)
            }
            ideas.append(idea)

    # Sort by priority (higher is better)
    ideas.sort(key=lambda x: x['priority'], reverse=True)
    return ideas


def generate_angles(title: str) -> list[str]:
    """Generate alternative angles for a topic."""
    angles = []
    title_lower = title.lower()

    # How-to angle
    if not title_lower.startswith('how to'):
        angles.append(f"How to {title}")

    # Ultimate guide angle
    if 'ultimate' not in title_lower and 'guide' not in title_lower:
        angles.append(f"The Ultimate Guide to {title}")

    # Year angle (for evergreen updates)
    if '2025' not in title and '2026' not in title:
        angles.append(f"{title} in 2026")

    # Beginner angle
    if 'beginner' not in title_lower:
        angles.append(f"{title} for Beginners")

    # Comparison angle
    angles.append(f"Best {title} Tools Compared")

    return angles[:3]  # Return top 3 angles


def calculate_priority(post: dict) -> int:
    """Calculate content priority score.

    EDIT the keyword lists to bias the scorer toward YOUR niche. The higher
    the score, the earlier the post will be picked from the queue.
    """
    score = 0
    title = post['title'].lower()
    url = post.get('url', '').lower()

    # EDIT — your core niche keywords (highest priority)
    niche_keywords: list[str] = [
        # e.g. 'cold email', 'deliverability', 'outbound'
    ]
    for kw in niche_keywords:
        if kw in title or kw in url:
            score += 15

    # AI/automation keywords boost priority
    ai_keywords = ['ai', 'automation', 'workflow', 'llm', 'gpt', 'claude', 'openai',
                   'agent', 'assistant', 'bot', 'chatbot']
    for kw in ai_keywords:
        if kw in title:
            score += 10

    # Industry/use case keywords (EDIT to match the verticals you sell into)
    industry_keywords: list[str] = [
        # e.g. 'real estate', 'hvac', 'medical', 'legal', 'saas'
    ]
    for kw in industry_keywords:
        if kw in title:
            score += 8

    # Business keywords
    biz_keywords = ['money', 'revenue', 'client', 'business', 'agency', 'roi', 'pricing']
    for kw in biz_keywords:
        if kw in title:
            score += 5

    # Comparison/alternatives keywords (great for SEO heist)
    comparison_keywords = ['vs', 'alternative', 'comparison', 'compare', 'best', 'top']
    for kw in comparison_keywords:
        if kw in title:
            score += 10

    # How-to content ranks well
    if 'how to' in title:
        score += 8

    # Longer, more specific titles often rank better
    if len(post['keywords']) >= 3:
        score += 5

    # Recent posts (if lastmod available)
    if post.get('lastmod'):
        try:
            mod_date = datetime.fromisoformat(post['lastmod'].replace('Z', '+00:00'))
            days_old = (datetime.now(mod_date.tzinfo) - mod_date).days
            if days_old < 90:
                score += 10  # Recent content
            elif days_old < 180:
                score += 5
        except:
            pass

    return score


def save_enriched_data(data: dict):
    """Save enriched data to files."""
    output_dir = DATA_DIR / "enriched"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save individual competitor files
    for competitor_id, posts in data.items():
        filepath = output_dir / f"{competitor_id}_enriched.json"
        with open(filepath, 'w') as f:
            json.dump(posts, f, indent=2)
        print(f"Saved {len(posts)} enriched posts to {filepath}")

    # Save combined file
    combined_path = output_dir / "all_enriched.json"
    with open(combined_path, 'w') as f:
        json.dump(data, f, indent=2)


def save_content_ideas(ideas: list[dict]):
    """Save content ideas to file."""
    output_dir = DATA_DIR / "enriched"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save all ideas
    ideas_path = output_dir / "content_ideas.json"
    with open(ideas_path, 'w') as f:
        json.dump(ideas, f, indent=2)
    print(f"Saved {len(ideas)} content ideas to {ideas_path}")

    # Save top 50 ideas as CSV for easy review
    csv_path = output_dir / "top_content_ideas.csv"
    with open(csv_path, 'w') as f:
        f.write("Priority,Category,Original Title,Suggested Angle,Keywords,Competitor,URL\n")
        for idea in ideas[:50]:
            angle = idea['suggested_angles'][0] if idea['suggested_angles'] else ''
            keywords = '; '.join(idea['keywords'][:5])
            # Escape commas in title
            title = idea['original_title'].replace('"', '""')
            angle = angle.replace('"', '""')
            f.write(f'{idea["priority"]},{idea["category"]},"{title}","{angle}","{keywords}",{idea["competitor"]},{idea["original_url"]}\n')
    print(f"Saved top 50 ideas to {csv_path}")


def main():
    """Main entry point."""
    print("=" * 60)
    print("SEO Heist - Title Extractor")
    print("=" * 60)

    # Load and enrich data (use fetch_titles=True to actually fetch from pages)
    enriched_data = load_and_process_all(fetch_titles=False)
    save_enriched_data(enriched_data)

    # Generate content ideas
    print("\n" + "=" * 60)
    print("Generating Content Ideas...")
    print("=" * 60)
    ideas = generate_content_ideas(enriched_data)
    save_content_ideas(ideas)

    # Print top 10 ideas
    print("\n" + "=" * 60)
    print("Top 10 Content Ideas:")
    print("=" * 60)
    for i, idea in enumerate(ideas[:10], 1):
        print(f"\n{i}. [{idea['priority']}] {idea['original_title']}")
        print(f"   Category: {idea['category']}")
        print(f"   Angle: {idea['suggested_angles'][0] if idea['suggested_angles'] else 'N/A'}")
        print(f"   From: {idea['competitor']}")


if __name__ == "__main__":
    main()
