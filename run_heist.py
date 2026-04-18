#!/usr/bin/env python3
"""
SEO Heist - Main Orchestrator
Runs the complete SEO heist pipeline: scrape → extract → generate → publish
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sitemap_scraper import scrape_all_competitors, save_results as save_scraped
from title_extractor import load_and_process_all, save_enriched_data, generate_content_ideas, save_content_ideas


def run_scrape():
    """Step 1: Scrape competitor sitemaps."""
    print("\n" + "=" * 60)
    print("STEP 1: Scraping Competitor Sitemaps")
    print("=" * 60)

    data = scrape_all_competitors()
    summary = save_scraped(data)
    return summary['total_posts']


def run_extract():
    """Step 2: Extract titles and generate content ideas."""
    print("\n" + "=" * 60)
    print("STEP 2: Extracting Titles & Generating Ideas")
    print("=" * 60)

    enriched_data = load_and_process_all(fetch_titles=False)
    save_enriched_data(enriched_data)

    ideas = generate_content_ideas(enriched_data)
    save_content_ideas(ideas)
    return len(ideas)


def run_generate(count: int = 3):
    """Step 3: Generate AI content."""
    print("\n" + "=" * 60)
    print(f"STEP 3: Generating {count} Blog Posts")
    print("=" * 60)

    import os
    if not os.environ.get('ANTHROPIC_API_KEY'):
        print("⚠️  ANTHROPIC_API_KEY not set - skipping generation")
        return 0

    from content_generator import load_content_ideas, generate_batch
    ideas = load_content_ideas()
    generated = generate_batch(ideas, count=count)
    return len(generated)


def run_publish_astro(count: int = 5, dry_run: bool = False):
    """Step 4: Publish to Astro blog."""
    print("\n" + "=" * 60)
    print(f"STEP 4: Publishing to Astro Blog {'[DRY RUN]' if dry_run else ''}")
    print("=" * 60)

    from astro_publisher import load_generated_posts, publish_to_astro, get_published_slugs

    posts = load_generated_posts()
    if not posts:
        print("⚠️  No generated posts found - run generate step first")
        return 0

    published_count = len(get_published_slugs())
    print(f"Found {len(posts)} generated posts, {published_count} already published")

    published = publish_to_astro(posts, limit=count, dry_run=dry_run)
    return len(published)


def run_interactive(count: int = 1, skip_images: bool = False, dry_run: bool = False):
    """Interactive mode with approval steps and image generation."""
    print("\n" + "=" * 60)
    print("INTERACTIVE MODE - Image + Blog Generation with Approval")
    print("=" * 60)

    from interactive_heist import run_interactive as interactive_run
    return interactive_run(count=count, skip_images=skip_images, dry_run=dry_run)


def main():
    parser = argparse.ArgumentParser(description="SEO Heist Pipeline")
    parser.add_argument(
        '--step',
        choices=['scrape', 'extract', 'generate', 'publish', 'all', 'astro', 'interactive'],
        default='all',
        help='Which step to run (astro = generate + publish, interactive = with approval)',
    )
    parser.add_argument('--count', type=int, default=3,
                        help='Number of posts to generate/publish (default: 3)')
    parser.add_argument('--dry-run', '-n', action='store_true',
                        help='Show what would be done without actually doing it')
    parser.add_argument('--no-images', action='store_true',
                        help='Skip image generation in interactive mode')

    args = parser.parse_args()

    print("=" * 60)
    print("🎯 SEO HEIST PIPELINE")
    print("=" * 60)

    results = {}

    if args.step == 'interactive':
        results['published'] = run_interactive(
            count=args.count,
            skip_images=args.no_images,
            dry_run=args.dry_run,
        )
    elif args.step == 'astro':
        results['generated'] = run_generate(args.count)
        results['published'] = run_publish_astro(args.count, dry_run=args.dry_run)
    else:
        if args.step in ['scrape', 'all']:
            results['scraped'] = run_scrape()

        if args.step in ['extract', 'all']:
            results['ideas'] = run_extract()

        if args.step in ['generate', 'all']:
            results['generated'] = run_generate(args.count)

        if args.step == 'publish' or args.step == 'all':
            results['published'] = run_publish_astro(args.count, dry_run=args.dry_run)

    print("\n" + "=" * 60)
    print("🏁 HEIST COMPLETE!")
    print("=" * 60)
    for key, value in results.items():
        print(f"  • {key.capitalize()}: {value}")

    if results.get('published', 0) > 0 and not args.dry_run:
        print(f"\n📝 View your blog at: http://localhost:4321/blog")


if __name__ == "__main__":
    main()
