#!/usr/bin/env python3
"""
SEO Heist - AI Content Generator
Generates SEO-optimized blog posts with proper structure for ranking.

EDIT THIS FILE to match your brand:
  - BRAND_CONTEXT: your brand voice + target audience + services
  - INTERNAL_LINKS: your own blog's related posts
  - EXTERNAL_SOURCES: authoritative sites relevant to your niche
"""

import json
import os
import re
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from typing import Optional
import anthropic

DATA_DIR = Path(__file__).parent / "data"
OUTPUT_DIR = Path(__file__).parent / "generated"

# EDIT THIS — brand voice + audience + services
# This gets prepended to every content generation prompt.
# Be specific. Generic = generic content. Opinionated = content that sounds like YOU.
BRAND_CONTEXT = """
You are writing blog content for YOUR_BRAND (your-domain.com), [one-line product description].

Brand Voice:
- Professional but approachable
- Technical expertise without being condescending
- Results-focused with real examples
- Concise paragraphs (2-4 sentences max)
- Use "we" when referring to the company, "you" when addressing readers

Target Audience:
- [Primary audience segment 1]
- [Primary audience segment 2]
- [Primary audience segment 3]

Services we offer:
- [Service 1]
- [Service 2]
- [Service 3]
"""

# EDIT THIS — internal links to YOUR existing blog posts (rotate through these)
INTERNAL_LINKS = [
    {"text": "example topic one", "url": "/blog/example-topic-one"},
    {"text": "example topic two", "url": "/blog/example-topic-two"},
    {"text": "example topic three", "url": "/blog/example-topic-three"},
]

# External authoritative sources to link to (safe defaults — trim or extend as needed)
EXTERNAL_SOURCES = [
    {"domain": "openai.com", "topics": ["AI", "GPT", "language models", "ChatGPT"]},
    {"domain": "anthropic.com", "topics": ["Claude", "AI safety", "AI assistants"]},
    {"domain": "gartner.com", "topics": ["enterprise", "market research", "trends"]},
    {"domain": "mckinsey.com", "topics": ["business", "strategy", "consulting"]},
    {"domain": "hbr.org", "topics": ["business", "management", "leadership"]},
    {"domain": "forbes.com", "topics": ["business", "technology", "entrepreneurs"]},
    {"domain": "techcrunch.com", "topics": ["startups", "technology", "funding"]},
]


@dataclass
class GeneratedPost:
    """Represents a generated blog post."""
    title: str
    slug: str
    meta_description: str
    content: str
    keywords: list[str]
    word_count: int
    generated_at: str
    source_idea: dict
    key_takeaways: list[str]

    def to_dict(self) -> dict:
        return {
            'title': self.title,
            'slug': self.slug,
            'meta_description': self.meta_description,
            'content': self.content,
            'keywords': self.keywords,
            'word_count': self.word_count,
            'generated_at': self.generated_at,
            'source_idea': self.source_idea,
            'key_takeaways': self.key_takeaways
        }


def load_content_ideas() -> list[dict]:
    """Load content ideas from enriched data."""
    ideas_path = DATA_DIR / "enriched" / "content_ideas.json"
    with open(ideas_path) as f:
        return json.load(f)


def generate_blog_post(idea: dict, client: anthropic.Anthropic) -> GeneratedPost:
    """Generate a full blog post from a content idea."""

    original_title = idea['original_title']
    suggested_angle = idea['suggested_angles'][0] if idea['suggested_angles'] else original_title
    keywords = ', '.join(idea['keywords'][:10])
    category = idea['category']

    prompt = f"""Write a comprehensive, SEO-optimized blog post based on this topic:

Original competitor title: {original_title}
Suggested angle: {suggested_angle}
Target keywords: {keywords}
Category: {category}

CRITICAL REQUIREMENTS FOR SEO SUCCESS:

1. TITLE: Create a NEW, UNIQUE, compelling title (NOT a copy of the original)
   - Include primary keyword near the beginning
   - Make it curiosity-inducing or benefit-focused
   - Keep under 60 characters if possible

2. KEY TAKEAWAYS: Write 3-4 bullet points summarizing the main value
   - Each should be a complete, valuable insight
   - Start with action verbs or clear benefits

3. CONTENT STRUCTURE (1500-2000 words):

   ## Introduction (2-3 paragraphs)
   - Hook the reader with a problem or surprising fact
   - Establish credibility and what they'll learn
   - NO heading for intro - just start with the content

   ## [Descriptive H2 Heading with Keyword]
   Content with short paragraphs (2-4 sentences each)

   ### [H3 Subheading if needed]
   More detailed content

   ## [Another H2 Section]
   Continue pattern...

   ## Conclusion
   - Summarize key points
   - Strong call-to-action for your brand

4. LINKING STRATEGY:
   - Include 2-3 INTERNAL links using this format: [anchor text](/blog/related-post-slug)
   - Include 2-3 EXTERNAL links to authoritative sources (OpenAI, Gartner, Forbes, etc.)
   - Make links natural within the content, not forced

5. RICH FORMATTING (USE THESE - they make posts readable and engaging):

   **Tables** - Use for ANY comparison, pricing, features, or data
   **Bullet Lists** - For features, benefits, non-sequential items
   **Numbered Lists** - For steps, processes, rankings
   **Blockquotes** - For testimonials, callouts, pro tips
   **Bold text** - For key terms, product names, important concepts
   **Short paragraphs** - 2-4 sentences MAX. White space is your friend.

6. MUST INCLUDE AT LEAST:
   - 1 comparison table (features, pricing, or options)
   - 2-3 bullet lists
   - 1 numbered list (for steps/process)
   - 1 blockquote (testimonial or pro tip)
   - Multiple **bold** key terms throughout

7. SEO ELEMENTS:
   - Use target keywords naturally 3-5 times
   - Include related/semantic keywords
   - Write for humans first, search engines second

Format your response as JSON with these fields:
- title: The blog post title (under 60 chars)
- slug: URL-friendly slug (lowercase, hyphens, no special chars)
- meta_description: 150-160 character meta description with primary keyword
- key_takeaways: Array of 3-4 takeaway strings
- content: The full blog post content in Markdown format (NO title heading - start with intro)
- keywords: List of 5-10 keywords actually used in the content

Return ONLY the JSON object, no other text."""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {
                "role": "user",
                "content": BRAND_CONTEXT + "\n\n" + prompt
            }
        ]
    )

    response_text = message.content[0].text

    json_match = re.search(r'\{[\s\S]*\}', response_text)
    if json_match:
        response_json = json.loads(json_match.group())
    else:
        raise ValueError("Could not parse JSON from response")

    content = response_json.get('content', '')
    word_count = len(content.split())

    return GeneratedPost(
        title=response_json.get('title', suggested_angle),
        slug=response_json.get('slug', ''),
        meta_description=response_json.get('meta_description', ''),
        content=content,
        keywords=response_json.get('keywords', idea['keywords']),
        word_count=word_count,
        generated_at=datetime.now().isoformat(),
        source_idea=idea,
        key_takeaways=response_json.get('key_takeaways', [])
    )


def save_generated_post(post: GeneratedPost):
    """Save generated post to file."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    json_path = OUTPUT_DIR / f"{post.slug}.json"
    with open(json_path, 'w') as f:
        json.dump(post.to_dict(), f, indent=2)

    md_path = OUTPUT_DIR / f"{post.slug}.md"
    with open(md_path, 'w') as f:
        f.write(f"# {post.title}\n\n")
        f.write(f"**Meta Description:** {post.meta_description}\n\n")
        f.write(f"**Keywords:** {', '.join(post.keywords)}\n\n")
        f.write(f"**Word Count:** {post.word_count}\n\n")
        if post.key_takeaways:
            f.write("**Key Takeaways:**\n")
            for takeaway in post.key_takeaways:
                f.write(f"- {takeaway}\n")
            f.write("\n")
        f.write("---\n\n")
        f.write(post.content)

    return json_path, md_path


def generate_batch(ideas: list[dict], count: int = 5) -> list[GeneratedPost]:
    """Generate multiple blog posts."""
    client = anthropic.Anthropic()
    generated = []

    for i, idea in enumerate(ideas[:count]):
        print(f"\n[{i+1}/{count}] Generating: {idea['original_title'][:50]}...")

        try:
            post = generate_blog_post(idea, client)
            json_path, md_path = save_generated_post(post)
            generated.append(post)
            print(f"  ✓ Generated: {post.title}")
            print(f"  ✓ Words: {post.word_count}")
            print(f"  ✓ Saved: {md_path}")
        except Exception as e:
            print(f"  ✗ Error: {e}")
            continue

    return generated


def main():
    """Main entry point."""
    print("=" * 60)
    print("SEO Heist - AI Content Generator")
    print("=" * 60)

    if not os.environ.get('ANTHROPIC_API_KEY'):
        print("\n⚠️  ANTHROPIC_API_KEY not set in environment")
        print("Set it with: export ANTHROPIC_API_KEY=your-key-here")
        return

    ideas = load_content_ideas()
    print(f"\nLoaded {len(ideas)} content ideas")

    print("\nTop 5 content ideas to generate:")
    for i, idea in enumerate(ideas[:5], 1):
        print(f"  {i}. [{idea['priority']}] {idea['original_title'][:60]}...")

    print("\n" + "=" * 60)
    print("Generating Blog Posts...")
    print("=" * 60)

    generated = generate_batch(ideas, count=3)

    print("\n" + "=" * 60)
    print("Generation Complete!")
    print("=" * 60)
    print(f"Generated {len(generated)} blog posts")
    print(f"Output directory: {OUTPUT_DIR}")

    total_words = sum(p.word_count for p in generated)
    print(f"Total words generated: {total_words}")


if __name__ == "__main__":
    main()
