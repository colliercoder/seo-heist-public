#!/usr/bin/env python3
"""
SEO Heist - Brand Reference for Image Generation
Creates RELEVANT, MEANINGFUL images - not generic AI slop.

EDIT THIS FILE to match your brand:
  - BRAND_NAME + BRAND_LOGO_DESCRIPTION: how DALL-E should render your logo
  - BRAND_COLORS: your hex palette
  - COMPETITOR_LOGOS: add logos of tools you compare against
  - The visual approach rules at the bottom of SMART_PROMPT_TEMPLATE
"""

# EDIT THIS — your brand name (appears in image prompts)
BRAND_NAME = "YOUR_BRAND"

# EDIT THIS — exact visual description of your logo for DALL-E to recreate
# Be specific: colors (hex), shape, typography. The more detail, the better the result.
BRAND_LOGO_DESCRIPTION = (
    'The word "YOUR_BRAND" in clean white sans-serif text, with a simple geometric '
    'icon to the left (e.g., a stylized letter mark in #3B82F6 blue). The icon is '
    'minimal, modern, and recognizable at small sizes.'
)

# EDIT THIS — your brand colors (hex)
BRAND_COLORS = {
    "primary": "#3B82F6",      # Blue
    "accent": "#06B6D4",       # Cyan
    "background": "#0a0a0b",   # Dark
}

# Image style base (clean, professional, but RELEVANT)
BASE_STYLE = f"""
Style requirements:
- Clean, professional illustration style
- Dark gradient background ({BRAND_COLORS['background']} to #1a1a2e)
- Primary ({BRAND_COLORS['primary']}) and accent ({BRAND_COLORS['accent']}) color highlights
- 16:9 aspect ratio (1792x1024)
- No text overlays
"""

# EDIT THIS — logos of tools/competitors you compare against
# These descriptions tell DALL-E how to render them accurately.
COMPETITOR_LOGOS = {
    # Example entries — REPLACE with your actual competitor list
    "competitor-one": 'Competitor One: their logo description here (colors, shape, text)',
    "competitor-two": 'Competitor Two: their logo description here',
    # Add more as needed...
}

# Platforms commonly mentioned in tech content (safe to keep or trim)
PLATFORM_LOGOS = {
    "openai": "OpenAI logo (black spiral/flower)",
    "anthropic": "Anthropic logo (orange sun/burst)",
    "google": "Google logo (multicolored G)",
    "microsoft": "Microsoft logo (blue 4-pane window)",
    "microsoft 365": "Microsoft 365 logo (colorful 4-square grid)",
    "zapier": "Zapier logo (orange Z lightning bolt)",
    "make": "Make.com logo (purple)",
    "n8n": "n8n logo (orange workflow node)",
    "slack": "Slack logo (colorful hashtag)",
    "hubspot": "HubSpot logo (orange sprocket)",
    "salesforce": "Salesforce logo (blue cloud)",
    "notion": "Notion logo (black text with divider)",
    "airtable": "Airtable logo (red/orange blocks)",
}

# Smart prompt template that creates RELEVANT images
SMART_PROMPT_TEMPLATE = f"""You are an expert at creating DALL-E prompts for blog hero images.

CRITICAL RULES:
1. For articles about specific companies/tools: USE THEIR ACTUAL LOGOS as character heads
2. Keep bodies SIMPLE - stick figures or minimal cartoon bodies
3. The logos should be RECOGNIZABLE - describe them accurately
4. Dark background ({BRAND_COLORS['background']}), primary ({BRAND_COLORS['primary']}) and accent ({BRAND_COLORS['accent']}) colors
5. NO generic robots, NO abstract shapes, NO "AI slop"

ARTICLE INFO:
Title: {{title}}
Keywords: {{keywords}}
Topic category: {{category}}

LOGO REFERENCE (use these exact descriptions):

**{BRAND_NAME} (THIS IS OUR BRAND - ALWAYS FEATURE PROMINENTLY):**
- {BRAND_LOGO_DESCRIPTION}
- This is THE MAIN CHARACTER in every image - make it LARGE and CENTRAL.

COMPETITORS (our brand beats all of these):
""" + "\n".join(f"- {desc}" for desc in COMPETITOR_LOGOS.values()) + f"""

COMMON TECH PLATFORMS:
""" + "\n".join(f"- {desc}" for desc in PLATFORM_LOGOS.values()) + f"""

CRITICAL: THIS IS {BRAND_NAME}'S BLOG. {BRAND_NAME} MUST BE THE HERO OF EVERY IMAGE.

VISUAL APPROACH BY CATEGORY:

1. **Partnership/Integration articles**:
   - {BRAND_NAME} logo prominently in center or foreground
   - Partner logo smaller or beside {BRAND_NAME}

2. **Comparison articles (X vs Y)**:
   - {BRAND_NAME} featured as the WINNER or in the superior position
   - Competitors shown smaller or in defeated/lesser position

3. **How-to/Tutorial articles**:
   - {BRAND_NAME} logo prominently displayed as the solution
   - Simple arrows showing the process flowing TO {BRAND_NAME}

4. **List articles (Top 10, Best X)**:
   - {BRAND_NAME} in the #1 position on a podium
   - Or {BRAND_NAME} crown/trophy with other logos around it

5. **AI/Automation articles**:
   - {BRAND_NAME} logo as the central brain/hub
   - Automation symbols radiating FROM {BRAND_NAME}

6. **Product/feature articles**:
   - {BRAND_NAME} logo integrated with relevant imagery
   - {BRAND_NAME} as THE solution

OUTPUT FORMAT:
Write a DALL-E prompt that:
1. Names the SPECIFIC logos to include (describe them accurately)
2. Uses SIMPLE stick figure or minimal bodies (not complex robots)
3. Shows them in a clear action (shaking hands, connecting, comparing)
4. Specifies: dark background, primary/accent color scheme, clean minimal style

FORBIDDEN (will result in AI slop):
- "Robots" or "robotic characters"
- "Futuristic" or "high-tech"
- "Flowing data" or "digital streams"
- "Abstract" or "conceptual"
- "Glowing orbs" or "energy"
"""


def analyze_title_for_category(title: str, keywords: list[str]) -> str:
    """Analyze the title to determine the best visual approach."""
    title_lower = title.lower()

    if any(word in title_lower for word in ['integration', 'integrates', 'connects', 'partnership', '+']):
        return "partnership/integration"

    if any(word in title_lower for word in ['vs', 'versus', 'compared', 'comparison', 'better', 'difference']):
        return "comparison"

    if any(word in title_lower for word in ['how to', 'guide', 'tutorial', 'step', 'setup', 'configure']):
        return "how-to/tutorial"

    if any(word in title_lower for word in ['top', 'best', 'ways', 'tips', 'strategies', 'reasons']):
        return "list/collection"

    if any(word in title_lower for word in ['ai', 'artificial intelligence', 'automat', 'bot', 'agent']):
        return "ai/automation"

    if any(word in title_lower for word in ['grow', 'scale', 'revenue', 'business', 'success', 'increase']):
        return "business/growth"

    return "general"


def get_visual_elements(title: str, keywords: list[str]) -> str:
    """Extract specific visual elements that should be in the image."""
    elements = []
    title_lower = title.lower()

    # Always include your brand
    elements.append(f"{BRAND_NAME} logo - FEATURED PROMINENTLY")

    # Detect competitors / platforms mentioned in the title
    all_logos = {**COMPETITOR_LOGOS, **PLATFORM_LOGOS}
    for key, visual in all_logos.items():
        if key in title_lower:
            elements.append(visual)

    # Detect concepts
    concepts = {
        'lead': 'sales funnel or lead capture',
        'appointment': 'calendar with booking',
        'schedule': 'calendar interface',
        'email': 'email envelope or inbox',
        'crm': 'customer database/cards',
        'workflow': 'connected workflow steps',
        'automation': 'automated process symbol',
    }

    for concept, visual in concepts.items():
        if concept in title_lower:
            elements.append(visual)

    return ', '.join(elements)


def generate_smart_prompt(title: str, keywords: list[str]) -> str:
    """Generate the context for GPT to create a smart image prompt."""
    category = analyze_title_for_category(title, keywords)
    visual_elements = get_visual_elements(title, keywords)

    brand_instruction = f"""

MANDATORY: This is {BRAND_NAME}'s blog. The {BRAND_NAME} logo ({BRAND_LOGO_DESCRIPTION}) MUST be the most prominent element in the image. {BRAND_NAME} is the hero, the winner, the main character. All other logos should be secondary or shown as competitors that {BRAND_NAME} beats."""

    return SMART_PROMPT_TEMPLATE.format(
        title=title,
        keywords=', '.join(keywords[:8]),
        category=category
    ) + f"\n\nSPECIFIC ELEMENTS DETECTED: {visual_elements}" + brand_instruction


def create_fallback_prompt(title: str, keywords: list[str]) -> str:
    """Create a decent fallback prompt if GPT isn't available."""
    category = analyze_title_for_category(title, keywords)
    visual_elements = get_visual_elements(title, keywords)
    bg = BRAND_COLORS['background']

    prompts = {
        "partnership/integration": f"Simple illustration: {visual_elements} as circular heads on minimal stick figure bodies, shaking hands. Clean flat design, dark background ({bg}), subtle primary and accent color glow. No robots, no abstract shapes.",
        "comparison": f"Split-screen illustration with logos ({visual_elements}) on opposite sides, facing each other. Clean minimal style, dark background, primary on left, accent on right.",
        "how-to/tutorial": f"Simple illustration showing {visual_elements} with arrow steps around it. Flat design, numbered steps 1-2-3, dark background with primary color accents.",
        "list/collection": f"Grid of logos ({visual_elements}) arranged neatly on dark background. Clean flat design with subtle highlights. Simple and professional.",
        "ai/automation": f"Simple illustration: a gear/cog icon with {visual_elements} integrated. Flat minimal style, dark background, primary and accent color accents. No complex robots.",
        "business/growth": f"Simple upward arrow or bar chart with {visual_elements}. Flat minimal style, dark background, primary and accent gradient on the growth elements.",
        "general": f"Clean flat illustration featuring {visual_elements}. Minimal style with dark background ({bg}) and primary/accent color accents. Simple and professional, no abstract shapes.",
    }

    return prompts.get(category, prompts["general"])
