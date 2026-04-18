#!/usr/bin/env python3
"""
SEO Heist - Astro Blog Publisher
Publishes generated blog posts to Astro content collection.
"""

import json
import os
import re
import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional

# Paths
GENERATED_DIR = Path(__file__).parent / "generated"
PUBLISHED_DIR = Path(__file__).parent / "published"

# EDIT THIS (or set env vars) to point at your Astro blog repo.
# Default assumes a sibling directory named `my-astro-blog/`.
ASTRO_BLOG_DIR = Path(
    os.environ.get(
        "ASTRO_BLOG_DIR",
        str(Path(__file__).parent.parent / "my-astro-blog" / "src" / "content" / "blog"),
    )
)
ASTRO_ASSETS_DIR = Path(
    os.environ.get(
        "ASTRO_ASSETS_DIR",
        str(Path(__file__).parent.parent / "my-astro-blog" / "src" / "assets"),
    )
)
ASTRO_BLOG_ASSETS_DIR = ASTRO_ASSETS_DIR / "blog"

# Default hero images to cycle through
DEFAULT_HERO_IMAGES = [
    "blog-placeholder-1.jpg",
    "blog-placeholder-2.jpg",
    "blog-placeholder-3.jpg",
    "blog-placeholder-4.jpg",
    "blog-placeholder-5.jpg",
]


def get_hero_image_path(slug: str) -> Optional[str]:
    """Check if a custom hero image exists for this slug."""
    if not ASTRO_BLOG_ASSETS_DIR.exists():
        return None

    # Check for common image extensions
    for ext in ['.png', '.jpg', '.jpeg', '.webp']:
        img_path = ASTRO_BLOG_ASSETS_DIR / f"{slug}{ext}"
        if img_path.exists():
            return f"../../assets/blog/{slug}{ext}"

    return None


def slugify(text: str) -> str:
    """Convert text to URL-friendly slug."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    text = re.sub(r'-+', '-', text)
    return text.strip('-')


def load_generated_posts() -> list[dict]:
    """Load all generated posts from JSON files."""
    posts = []
    if not GENERATED_DIR.exists():
        return posts

    for json_file in GENERATED_DIR.glob("*.json"):
        try:
            with open(json_file) as f:
                post = json.load(f)
                post['_source_file'] = json_file.name
                posts.append(post)
        except Exception as e:
            print(f"  Warning: Could not load {json_file.name}: {e}")

    return posts


def get_published_slugs() -> set[str]:
    """Get set of already-published post slugs."""
    published = set()

    # Check published records
    PUBLISHED_DIR.mkdir(parents=True, exist_ok=True)
    records_file = PUBLISHED_DIR / "astro_published.json"
    if records_file.exists():
        with open(records_file) as f:
            records = json.load(f)
            published.update(r['slug'] for r in records)

    # Also check existing Astro blog files
    if ASTRO_BLOG_DIR.exists():
        for md_file in ASTRO_BLOG_DIR.glob("*.md"):
            published.add(md_file.stem)
        for mdx_file in ASTRO_BLOG_DIR.glob("*.mdx"):
            published.add(mdx_file.stem)

    return published


def format_astro_post(post: dict, hero_image: str) -> str:
    """Format a post as Astro-compatible markdown with frontmatter."""

    title = post.get('title', 'Untitled Post')
    description = post.get('meta_description', '')[:160]
    content = post.get('content', '')
    key_takeaways = post.get('key_takeaways', [])

    # Format date
    pub_date = datetime.now().strftime("%b %d %Y")

    # Escape quotes in title/description for YAML
    title_escaped = title.replace("'", "''")
    description_escaped = description.replace("'", "''")

    # Build frontmatter
    frontmatter = f"""---
title: '{title_escaped}'
description: '{description_escaped}'
pubDate: '{pub_date}'
heroImage: '../../assets/{hero_image}'
---"""

    # Build key takeaways section if available
    takeaways_section = ""
    if key_takeaways:
        takeaways_section = """
<div class="key-takeaways">
<div class="key-takeaways-title">
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
Key Takeaways
</div>

"""
        for takeaway in key_takeaways:
            takeaways_section += f"- {takeaway}\n"
        takeaways_section += "\n</div>\n\n"

    return f"{frontmatter}\n\n{takeaways_section}{content}"


def publish_to_astro(posts: list[dict], limit: int = 5, dry_run: bool = False) -> list[dict]:
    """Publish posts to Astro blog directory."""

    published_slugs = get_published_slugs()
    published = []
    hero_index = 0

    for post in posts:
        if len(published) >= limit:
            break

        slug = post.get('slug', '')
        if not slug:
            slug = slugify(post.get('title', 'untitled'))

        # Skip if already published
        if slug in published_slugs:
            print(f"  Skipping (already published): {slug}")
            continue

        # Check for custom hero image first, try to generate one, otherwise use default
        custom_hero = get_hero_image_path(slug)
        if custom_hero:
            hero_image = custom_hero
            print(f"  Using custom hero image: {custom_hero}")
        else:
            # Try to generate a hero image
            try:
                from image_generator import generate_blog_image
                keywords = post.get('keywords', [])
                title = post.get('title', '')
                print(f"  Generating hero image...")
                img_result = generate_blog_image(title, slug, keywords, use_ai_prompt=True, save_to_astro=True)
                hero_image = img_result.get('astro_import', DEFAULT_HERO_IMAGES[hero_index % len(DEFAULT_HERO_IMAGES)])
                print(f"  Generated: {hero_image}")
            except Exception as e:
                print(f"  Could not generate image ({e}), using placeholder")
                hero_image = DEFAULT_HERO_IMAGES[hero_index % len(DEFAULT_HERO_IMAGES)]
        hero_index += 1

        # Format the post
        astro_content = format_astro_post(post, hero_image)

        # Output path
        output_path = ASTRO_BLOG_DIR / f"{slug}.md"

        if dry_run:
            print(f"  [DRY RUN] Would publish: {slug}.md")
            print(f"    Title: {post.get('title', 'Untitled')[:60]}...")
        else:
            # Ensure directory exists
            ASTRO_BLOG_DIR.mkdir(parents=True, exist_ok=True)

            # Write the file
            with open(output_path, 'w') as f:
                f.write(astro_content)

            print(f"  Published: {slug}.md")
            print(f"    Title: {post.get('title', 'Untitled')[:60]}...")

        # Record publication
        published.append({
            'slug': slug,
            'title': post.get('title'),
            'published_at': datetime.now().isoformat(),
            'source_file': post.get('_source_file'),
            'output_file': str(output_path),
        })

    # Save publication records
    if published and not dry_run:
        save_publication_records(published)

    return published


def save_publication_records(new_records: list[dict]):
    """Save publication records to track what's been published."""
    PUBLISHED_DIR.mkdir(parents=True, exist_ok=True)
    records_file = PUBLISHED_DIR / "astro_published.json"

    # Load existing records
    existing = []
    if records_file.exists():
        with open(records_file) as f:
            existing = json.load(f)

    # Append new records
    existing.extend(new_records)

    # Save
    with open(records_file, 'w') as f:
        json.dump(existing, f, indent=2)


def list_unpublished() -> list[dict]:
    """List posts that haven't been published yet."""
    posts = load_generated_posts()
    published_slugs = get_published_slugs()

    unpublished = []
    for post in posts:
        slug = post.get('slug', slugify(post.get('title', '')))
        if slug not in published_slugs:
            unpublished.append(post)

    return unpublished


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description="Publish generated posts to Astro blog")
    parser.add_argument('--count', '-c', type=int, default=5, help="Number of posts to publish")
    parser.add_argument('--dry-run', '-n', action='store_true', help="Show what would be published without actually publishing")
    parser.add_argument('--list', '-l', action='store_true', help="List unpublished posts")
    args = parser.parse_args()

    print("=" * 60)
    print("SEO Heist - Astro Blog Publisher")
    print("=" * 60)
    print(f"\nAstro blog directory: {ASTRO_BLOG_DIR}")

    if args.list:
        unpublished = list_unpublished()
        print(f"\nUnpublished posts: {len(unpublished)}")
        for i, post in enumerate(unpublished[:20], 1):
            print(f"  {i}. {post.get('title', 'Untitled')[:60]}...")
        if len(unpublished) > 20:
            print(f"  ... and {len(unpublished) - 20} more")
        return

    # Load generated posts
    posts = load_generated_posts()
    print(f"\nFound {len(posts)} generated posts")

    if not posts:
        print("\nNo generated posts found. Run content_generator.py first.")
        return

    # Get already published
    published_slugs = get_published_slugs()
    print(f"Already published: {len(published_slugs)} posts")

    # Publish
    print(f"\n{'[DRY RUN] ' if args.dry_run else ''}Publishing up to {args.count} posts...")
    print("-" * 40)

    published = publish_to_astro(posts, limit=args.count, dry_run=args.dry_run)

    # Summary
    print("\n" + "=" * 60)
    print("Publishing Complete!")
    print("=" * 60)
    print(f"Published: {len(published)} posts")

    if published and not args.dry_run:
        print(f"\nView your blog at: http://localhost:4321/blog")
        print("Run 'npm run dev' in your Astro repo to preview")


if __name__ == "__main__":
    main()
