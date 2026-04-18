#!/usr/bin/env python3
"""
SEO Heist - Image Generator
Generates blog hero images using OpenAI image APIs (DALL-E / gpt-image).

EDIT THIS FILE to match your setup:
  - BLOG_ASSETS_DIR: where your blog publishing pipeline looks for hero images
  - BRAND_LOGO_PATH: path to a PNG of your logo (GPT-4V analyzes it so DALL-E
    can recreate it faithfully). Leave as None to skip the logo step.
"""

import os
import json
import base64
import requests
from pathlib import Path
from datetime import datetime
from typing import Optional

from brand_reference import generate_smart_prompt, create_fallback_prompt, BRAND_NAME

# Local output directory for generated images
IMAGES_DIR = Path(__file__).parent / "generated_images"

# EDIT THIS — where your publisher expects hero images.
# Default is a sibling directory `my-astro-blog/src/assets/blog/` — change to match
# your blog repo layout, or set the BLOG_ASSETS_DIR env var.
BLOG_ASSETS_DIR = Path(
    os.environ.get(
        "BLOG_ASSETS_DIR",
        str(Path(__file__).parent.parent / "my-astro-blog" / "src" / "assets" / "blog"),
    )
)

# EDIT THIS — path to your brand logo (PNG). Used as a reference for DALL-E.
# Leave as None to skip logo-reference generation and use text-only prompts.
BRAND_LOGO_PATH_ENV = os.environ.get("BRAND_LOGO_PATH")
BRAND_LOGO_PATH = Path(BRAND_LOGO_PATH_ENV) if BRAND_LOGO_PATH_ENV else None


def get_openai_client():
    """Get OpenAI API key from environment."""
    api_key = os.environ.get('OPENAI_KEY') or os.environ.get('OPENAI_API_KEY')
    if not api_key:
        raise ValueError("OPENAI_KEY or OPENAI_API_KEY environment variable not set")
    return api_key


def generate_image_prompt_with_ai(title: str, keywords: list[str], api_key: str) -> str:
    """Use GPT to create a SPECIFIC, RELEVANT image prompt."""
    smart_context = generate_smart_prompt(title, keywords)

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": "gpt-4o",
            "messages": [{"role": "user", "content": smart_context}],
            "max_tokens": 300,
            "temperature": 0.8
        }
    )

    if response.status_code != 200:
        raise Exception(f"GPT API error: {response.status_code} - {response.text}")

    result = response.json()
    return result["choices"][0]["message"]["content"].strip()


def get_logo_base64() -> Optional[str]:
    """Get the brand logo as base64 for image generation reference."""
    if BRAND_LOGO_PATH and BRAND_LOGO_PATH.exists():
        with open(BRAND_LOGO_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return None


def generate_image_with_logo_reference(prompt: str, api_key: str, size: str = "1536x1024") -> dict:
    """Generate an image using GPT-4V to incorporate the brand logo.

    Two-step:
      1. Show GPT-4V the logo and get a detailed description
      2. Use that description in the image generation prompt
    """
    logo_b64 = get_logo_base64()

    if logo_b64:
        print(f"  Analyzing {BRAND_NAME} logo with GPT-4V...")
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "gpt-4o",
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    "Describe this logo in precise detail for an image generation prompt. "
                                    "Include exact colors, shapes, arrangement of elements. Be very specific "
                                    "so DALL-E can recreate it accurately. "
                                    f"Format: 'The {BRAND_NAME} logo consists of...'"
                                )
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{logo_b64}"
                                }
                            }
                        ]
                    }
                ],
                "max_tokens": 300
            }
        )

        if response.status_code == 200:
            logo_description = response.json()["choices"][0]["message"]["content"]
            print(f"  Logo description: {logo_description[:100]}...")

            enhanced_prompt = f"""IMPORTANT: Include the {BRAND_NAME} logo PROMINENTLY in the CENTER of the image.

{logo_description}

Make the {BRAND_NAME} logo LARGE (at least 1/4 of the image) and place it in the UPPER CENTER or CENTER of the composition.

Rest of the image:
{prompt}

The {BRAND_NAME} logo must be the most prominent element. Other elements should be smaller and arranged around or below it."""

            prompt = enhanced_prompt

    return generate_image(prompt, api_key, size)


def generate_image(prompt: str, api_key: str, size: str = "1536x1024") -> dict:
    """Generate an image using OpenAI Image API.

    Tries models in order: chatgpt-image-latest -> gpt-image-1.5 -> gpt-image-1 -> dall-e-3.
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    for model in ["chatgpt-image-latest", "gpt-image-1.5", "gpt-image-1"]:
        response = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers=headers,
            json={
                "model": model,
                "prompt": prompt,
                "n": 1,
                "size": size,
                "quality": "high",
                "output_format": "png"
            }
        )

        if response.status_code == 200:
            result = response.json()
            print(f"  Using model: {model}")
            return {
                "b64_json": result["data"][0]["b64_json"],
                "revised_prompt": result["data"][0].get("revised_prompt", prompt)
            }
        elif "verified" in response.text.lower() or response.status_code == 403:
            print(f"  {model} requires verification, trying next model...")
            continue
        else:
            print(f"  {model} failed: {response.status_code}, trying next model...")
            continue

    # Fallback to DALL-E 3
    print("  Falling back to dall-e-3...")
    response = requests.post(
        "https://api.openai.com/v1/images/generations",
        headers=headers,
        json={
            "model": "dall-e-3",
            "prompt": prompt,
            "n": 1,
            "size": "1792x1024",
            "quality": "standard",
            "response_format": "b64_json"
        }
    )

    if response.status_code != 200:
        raise Exception(f"Image API error: {response.status_code} - {response.text}")

    result = response.json()
    return {
        "b64_json": result["data"][0]["b64_json"],
        "revised_prompt": result["data"][0].get("revised_prompt", prompt)
    }


def save_image(b64_data: str, slug: str, save_to_blog: bool = True) -> dict:
    """Save the generated image to disk."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{slug}.png"

    local_path = IMAGES_DIR / filename
    image_data = base64.b64decode(b64_data)
    with open(local_path, "wb") as f:
        f.write(image_data)

    result = {
        "local_path": str(local_path),
        "filename": filename
    }

    if save_to_blog:
        BLOG_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        blog_path = BLOG_ASSETS_DIR / filename
        with open(blog_path, "wb") as f:
            f.write(image_data)
        result["blog_path"] = str(blog_path)
        result["astro_import"] = f"../../assets/blog/{filename}"

    return result


def generate_blog_image(
    title: str,
    slug: str,
    keywords: list[str],
    use_ai_prompt: bool = True,
    save_to_astro: bool = True,
) -> dict:
    """Generate a complete blog hero image for a post."""
    api_key = get_openai_client()

    if use_ai_prompt:
        prompt = generate_image_prompt_with_ai(title, keywords, api_key)
    else:
        prompt = create_fallback_prompt(title, keywords)

    print(f"  Image prompt: {prompt[:100]}...")

    image_result = generate_image_with_logo_reference(prompt, api_key)
    save_result = save_image(image_result["b64_json"], slug, save_to_blog=save_to_astro)

    return {
        "prompt": prompt,
        "revised_prompt": image_result["revised_prompt"],
        **save_result
    }


def main():
    """Test image generation."""
    import argparse

    parser = argparse.ArgumentParser(description="Generate blog hero images")
    parser.add_argument("--title", default="How AI Transforms Lead Response",
                        help="Blog post title")
    parser.add_argument("--slug", default="test-image",
                        help="URL slug for the image filename")
    parser.add_argument("--keywords", nargs="+",
                        default=["AI", "automation", "lead response"],
                        help="Keywords for the image")
    parser.add_argument("--no-ai-prompt", action="store_true",
                        help="Use simple prompt instead of AI-refined prompt")

    args = parser.parse_args()

    print("=" * 60)
    print("SEO Heist - Image Generator")
    print("=" * 60)
    print(f"\nTitle: {args.title}")
    print(f"Slug: {args.slug}")
    print(f"Keywords: {args.keywords}")

    try:
        result = generate_blog_image(
            title=args.title,
            slug=args.slug,
            keywords=args.keywords,
            use_ai_prompt=not args.no_ai_prompt
        )

        print("\n" + "=" * 60)
        print("Image Generated Successfully!")
        print("=" * 60)
        print(f"Prompt used: {result['prompt']}")
        print(f"Revised prompt: {result['revised_prompt'][:100]}...")
        print(f"Local path: {result['local_path']}")
        if result.get('blog_path'):
            print(f"Blog path: {result['blog_path']}")
            print(f"Frontmatter: heroImage: '{result['astro_import']}'")

    except Exception as e:
        print(f"\nError: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
