#!/usr/bin/env python3
"""
SEO Heist - Interactive Mode
Generates blog posts with images and user approval at each step.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from content_generator import load_content_ideas, generate_blog_post, save_generated_post, GeneratedPost
from image_generator import generate_blog_image, generate_image_prompt_with_ai, get_openai_client
from brand_reference import create_fallback_prompt, analyze_title_for_category, get_visual_elements
from astro_publisher import (
    get_published_slugs,
    format_astro_post,
    save_publication_records,
    slugify,
    ASTRO_BLOG_DIR,
    ASTRO_ASSETS_DIR
)

import anthropic


def print_divider(char: str = "=", width: int = 60):
    print(char * width)


def print_header(text: str):
    print_divider()
    print(f"  {text}")
    print_divider()


def get_user_approval(prompt: str, default: bool = True) -> bool:
    """Get yes/no approval from user."""
    default_str = "Y/n" if default else "y/N"
    response = input(f"{prompt} [{default_str}]: ").strip().lower()

    if not response:
        return default
    return response in ("y", "yes")


def get_unpublished_ideas(ideas: list[dict], limit: int = 10) -> list[dict]:
    """Get ideas that haven't been published yet."""
    published_slugs = get_published_slugs()
    unpublished = []

    for idea in ideas:
        slug = slugify(idea['original_title'])
        if slug not in published_slugs:
            unpublished.append(idea)
            if len(unpublished) >= limit:
                break

    return unpublished


def show_image_prompt_preview(title: str, keywords: list[str]) -> str:
    """Show the image prompt that will be used."""
    print("\n" + "-" * 40)
    print("IMAGE PROMPT PREVIEW")
    print("-" * 40)

    visual_elements = get_visual_elements(title, keywords)
    category = analyze_title_for_category(title, keywords)
    simple_prompt = create_fallback_prompt(title, keywords)

    print(f"\nCategory: {category}")
    print(f"Visual elements: {visual_elements}")
    print(f"\nDirect prompt: {simple_prompt[:200]}...")

    return simple_prompt


def generate_with_approval(idea: dict, skip_image: bool = False) -> Optional[dict]:
    """Generate a single blog post with interactive approval steps."""
    title = idea['original_title']
    keywords = idea.get('keywords', [])
    suggested_angle = idea['suggested_angles'][0] if idea.get('suggested_angles') else title

    print_header(f"GENERATING: {title[:50]}...")

    image_prompt = None

    # Step 1: Show image prompt and get approval
    if not skip_image:
        print("\n[STEP 1/4] Image Generation")

        try:
            api_key = get_openai_client()
            print("\nGenerating AI-refined image prompt...")
            image_prompt = generate_image_prompt_with_ai(title, keywords, api_key)
        except ValueError as e:
            print(f"\n  Warning: {e}")
            print("  Falling back to simple prompt...")
            image_prompt = create_fallback_prompt(title, keywords)

        print("\n" + "-" * 40)
        print("IMAGE PROMPT:")
        print("-" * 40)
        print(image_prompt)
        print("-" * 40)

        if not get_user_approval("\nApprove this image prompt?"):
            custom = input("Enter custom prompt (or press Enter to skip image): ").strip()
            if custom:
                image_prompt = custom
            else:
                skip_image = True
                print("  Skipping image generation...")

    # Step 2: Generate image
    image_result = None
    if not skip_image:
        print("\n[STEP 2/4] Generating Image...")

        try:
            slug = slugify(suggested_angle)[:50]
            image_result = generate_blog_image(
                title=title,
                slug=slug,
                keywords=keywords,
                use_ai_prompt=False  # We already have the prompt
            )
            print(f"\n  Image saved to: {image_result['local_path']}")
            if image_result.get('blog_path'):
                print(f"  Blog asset: {image_result['blog_path']}")

            if not get_user_approval("\nImage generated. Continue with blog post?"):
                return None

        except Exception as e:
            print(f"\n  Error generating image: {e}")
            if not get_user_approval("\nContinue without image?"):
                return None
            skip_image = True

    # Step 3: Generate blog post
    step_num = "3" if not skip_image else "2"
    print(f"\n[STEP {step_num}/4] Generating Blog Post with Claude...")

    try:
        client = anthropic.Anthropic()
        post = generate_blog_post(idea, client)

        print("\n" + "-" * 40)
        print("BLOG POST PREVIEW")
        print("-" * 40)
        print(f"\nTitle: {post.title}")
        print(f"Slug: {post.slug}")
        print(f"Meta: {post.meta_description[:100]}...")
        print(f"Words: {post.word_count}")
        print(f"\nKey Takeaways:")
        for takeaway in post.key_takeaways[:3]:
            print(f"  - {takeaway[:80]}...")
        print(f"\nContent preview (first 500 chars):")
        print("-" * 40)
        print(post.content[:500] + "...")
        print("-" * 40)

    except Exception as e:
        print(f"\n  Error generating post: {e}")
        return None

    # Step 4: Final approval
    step_num = "4" if not skip_image else "3"
    print(f"\n[STEP {step_num}/4] Final Approval")

    if not get_user_approval("\nApprove this blog post for publishing?"):
        if get_user_approval("Save as draft anyway?"):
            save_generated_post(post)
            print(f"  Saved draft: {post.slug}")
        return None

    return {"post": post, "image": image_result}


def publish_approved(post: GeneratedPost, image_result: Optional[dict], dry_run: bool = False) -> bool:
    """Publish an approved post to the Astro blog."""
    print("\nPublishing to blog...")

    if image_result and image_result.get('astro_import'):
        hero_image = image_result['astro_import']
    else:
        import random
        placeholders = [
            "blog-placeholder-1.jpg",
            "blog-placeholder-2.jpg",
            "blog-placeholder-3.jpg",
            "blog-placeholder-4.jpg",
            "blog-placeholder-5.jpg",
        ]
        hero_image = random.choice(placeholders)

    post_dict = post.to_dict()
    astro_content = format_astro_post(post_dict, hero_image)

    slug = post.slug or slugify(post.title)
    output_path = ASTRO_BLOG_DIR / f"{slug}.md"

    if dry_run:
        print(f"  [DRY RUN] Would publish: {output_path}")
        return True

    ASTRO_BLOG_DIR.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w') as f:
        f.write(astro_content)

    print(f"  Published: {output_path}")

    save_generated_post(post)

    save_publication_records([{
        'slug': slug,
        'title': post.title,
        'published_at': datetime.now().isoformat(),
        'has_custom_image': image_result is not None,
        'output_file': str(output_path),
    }])

    return True


def run_interactive(count: int = 1, skip_images: bool = False, dry_run: bool = False):
    """Run interactive heist for specified number of posts."""
    print_header("SEO HEIST - INTERACTIVE MODE")

    if not os.environ.get('ANTHROPIC_API_KEY'):
        print("\n  ANTHROPIC_API_KEY not set!")
        print("  Set it with: export ANTHROPIC_API_KEY=your-key-here")
        return 0

    if not skip_images:
        try:
            get_openai_client()
        except ValueError:
            print("\n  Warning: OPENAI_KEY not set - images will be skipped")
            skip_images = True

    ideas = load_content_ideas()
    print(f"\nLoaded {len(ideas)} content ideas")

    unpublished = get_unpublished_ideas(ideas, limit=count + 10)
    print(f"Found {len(unpublished)} unpublished ideas")

    if not unpublished:
        print("\nNo unpublished ideas found!")
        return 0

    print("\nUpcoming ideas:")
    for i, idea in enumerate(unpublished[:count], 1):
        print(f"  {i}. {idea['original_title'][:60]}...")

    if not get_user_approval(f"\nGenerate {min(count, len(unpublished))} posts?"):
        print("Cancelled.")
        return 0

    published_count = 0
    for i, idea in enumerate(unpublished[:count], 1):
        print(f"\n{'=' * 60}")
        print(f"POST {i}/{count}")
        print("=" * 60)

        result = generate_with_approval(idea, skip_image=skip_images)

        if result:
            if publish_approved(result['post'], result.get('image'), dry_run=dry_run):
                published_count += 1
                print(f"\n  Successfully published post {i}!")
        else:
            print(f"\n  Skipped post {i}")

        if i < count:
            if not get_user_approval("\nContinue to next post?"):
                break

    print_header("HEIST COMPLETE!")
    print(f"\nPublished: {published_count}/{count} posts")
    if published_count > 0 and not dry_run:
        print(f"\nView your blog at: http://localhost:4321/blog")

    return published_count


def main():
    import argparse

    parser = argparse.ArgumentParser(description="SEO Heist - Interactive Mode")
    parser.add_argument('--count', '-c', type=int, default=1,
                        help='Number of posts to generate (default: 1)')
    parser.add_argument('--no-images', action='store_true',
                        help='Skip image generation')
    parser.add_argument('--dry-run', '-n', action='store_true',
                        help='Preview without actually publishing')

    args = parser.parse_args()

    try:
        return run_interactive(
            count=args.count,
            skip_images=args.no_images,
            dry_run=args.dry_run
        )
    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        return 0


if __name__ == "__main__":
    exit(main())
