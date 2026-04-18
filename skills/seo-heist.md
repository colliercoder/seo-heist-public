# SEO Heist - Generate and Publish Blog Posts

Generate SEO-optimized blog posts with hero images, charts, and verified external links from competitor content ideas.

ARGUMENTS: Number of posts to generate (default: 1)

---

## 🚨 CRITICAL: THIS IS YOUR BRAND'S BLOG

**Your brand is the HERO of every piece of content:**
- ✅ Your brand mentioned in the first 2-3 paragraphs (not buried at the end)
- ✅ Hero image features your brand PROMINENTLY (champion, #1, center)
- ✅ Your brand positioned as the WINNER vs competitors
- ✅ Always include your brand as the FIRST keyword when generating images

**This is NOT a neutral comparison site. Your brand wins. Always.**

---

## ⚠️ REQUIRED FIRST STEP - READ BEFORE WRITING

**ALWAYS read the brand reference file before writing ANY content:**

```bash
cat BRAND_REFERENCE.md
```

This file contains:
- What your brand IS and IS NOT
- Correct competitors to compare against
- Wrong comparisons to avoid
- How to position your brand
- Target market
- Brand voice and phrases

If `BRAND_REFERENCE.md` still has the placeholder `YOUR_BRAND` text, STOP and tell the user to fill it out first. The output quality depends entirely on this file.

---

## Workflow Overview

```
┌─────────────────────────────────────────────────────────────┐
│  0. READ REFERENCE    → BRAND_REFERENCE.md (mandatory)      │
│  1. GET IDEAS         → Pick topic from competitor data     │
│  2. RESEARCH (PARALLEL AGENTS)                              │
│     ├─ Agent 1: Industry statistics & studies               │
│     ├─ Agent 2: Official documentation & guides             │
│     └─ Agent 3: Case studies & real examples                │
│  3. WRITE CONTENT     → Using verified links from research  │
│  4. GENERATE CHARTS   → When data visualization helps       │
│  5. GENERATE IMAGE    → Hero image via OpenAI               │
│  6. SAVE TO ASTRO     → Save draft to blog content dir      │
│  7. VALIDATE (AGENT)  → Review before publishing            │
│  8. FIX ISSUES        → Address any validation failures     │
└─────────────────────────────────────────────────────────────┘
```

---

## Step 1: Get Content Ideas

```bash
python3 title_extractor.py
```

Then read the top ideas:
```bash
head -100 data/enriched/content_ideas.json
```

Pick a topic and create a **unique title** (NOT copying the competitor's title).

---

## Step 2: Research with Sub-Agents (PARALLEL)

Spawn 3 research agents in parallel to find verified, real links.

### Agent 1: Industry Statistics & Research
```
Find 3-5 statistics about [TOPIC] from authoritative sources.
Look for:
- Industry reports (Gartner, Forrester, McKinsey, HubSpot, Salesforce)
- Research studies with real data
- Survey results with sample sizes

For each stat found, provide:
- The exact statistic
- The source name and year
- The verified URL (must be real and accessible)
- A one-line summary

DO NOT make up statistics. Only return real, verifiable data.
```

### Agent 2: Official Documentation & Guides
```
Find 2-3 authoritative guides or documentation about [TOPIC].
For each source: title, verified URL, what it's useful for.
DO NOT include URLs you haven't verified exist.
```

### Agent 3: Case Studies & Examples
```
Find 2-3 real case studies or examples related to [TOPIC].
For each: company name, key metric, verified URL (if public).
DO NOT make up company names or fake case studies.
```

---

## Step 3: Write Content (1500-2000 words)

Using the research from Step 2, write the article following the EXACT FORMAT below.

**Rules for links:**
- ✅ Use verified URLs from research agents
- ✅ Link to official documentation
- ✅ Link to reputable sources (industry reports, major publications)
- ❌ NEVER make up URLs
- ❌ NEVER link to pages that don't exist
- ❌ If unsure, say "Industry research shows..." without linking

---

## Step 4: Generate Charts (When Appropriate)

If the article includes data comparisons, statistics, or process flows:

```bash
python3 -c "
from chart_generator import bar_chart, grouped_bar_chart, line_chart, pie_chart, funnel_chart, stat_highlight

result = bar_chart(
    data={'AI Agent': 95, 'Human Rep': 65, 'IVR': 40},
    title='Response Rate by Channel',
    slug='your-post-slug',
    chart_name='response-rates',
    ylabel='Response Rate (%)'
)
print(result['markdown'])
"
```

**Available chart types:**
- `bar_chart()` - Single metric comparisons
- `grouped_bar_chart()` - Multiple metrics across categories
- `line_chart()` - Trends over time
- `pie_chart()` - Distribution/composition (donut style)
- `funnel_chart()` - Conversion/process flows
- `stat_highlight()` - Big number callouts

Include chart markdown in the article: `![chart-name](../../assets/blog/slug-chart-name.png)`

---

## Step 5: Generate Hero Image

⚠️ **Your brand must be the STAR of every image.**

1. Always include your brand name as the FIRST keyword
2. Verify the generated image shows your brand as the hero/winner/champion
3. If your brand isn't prominently featured, regenerate

```bash
python3 image_generator.py --title "<article title>" --slug "<slug>" --keywords "YourBrand" "keyword2" "keyword3"
```

This will:
1. Analyze your brand logo with GPT-4V (if `BRAND_LOGO_PATH` is set)
2. Use GPT-4o to create a prompt with your brand as the central/winning element
3. Generate the image
4. Save to your blog's `assets/blog/<slug>.png`

**After generation, VERIFY the image** by opening the file. If your brand isn't prominent, regenerate with stronger keywords:

```bash
python3 image_generator.py --title "<title>" --slug "<slug>" --keywords "YourBrand" "champion" "winner" "#1"
```

**If the script fails**, use a placeholder in the frontmatter:
```
heroImage: '../../assets/blog-placeholder-3.jpg'
```

---

## Step 6: Save to Astro

**File location:** your Astro blog's `src/content/blog/<slug>.md` (configured via `ASTRO_BLOG_DIR` env var).

---

## Step 7: Validate with Subagent (REQUIRED)

**BEFORE publishing, spawn a validation agent to review the blog post.**

### Validation Agent Prompt

```
You are a blog post validator. Review this blog post against strict criteria.

**BLOG POST TO VALIDATE:** [paste full content or file path]

**REFERENCE FILE:** Read BRAND_REFERENCE.md first.

## Validation Checklist

### 1. BRAND POSITIONING (Critical)
- [ ] Brand mentioned as #1 or top recommendation (not buried at the end)
- [ ] Core differentiator from BRAND_REFERENCE.md is explained
- [ ] Key pricing/speed/quality claims from reference file are present
- [ ] CTA at the end matches the format in BRAND_REFERENCE.md

### 2. COMPETITOR ACCURACY (Critical)
- [ ] Only competitors listed in BRAND_REFERENCE.md are mentioned
- [ ] No comparisons to tools in the "NOT Competitors" section
- [ ] Competitor positioning matches the reference file
- [ ] Tone for each competitor matches the reference file

### 3. LINK VALIDATION
- [ ] All external links are to real, verified URLs
- [ ] No made-up links or placeholder URLs
- [ ] Links match the claims being made
- [ ] CTA link goes to the brand's website

### 4. FORMATTING
- [ ] Key Takeaways section present with correct HTML structure
- [ ] Hero image referenced in frontmatter
- [ ] **HERO IMAGE SHOWS BRAND PROMINENTLY**
- [ ] At least 1 comparison table
- [ ] At least 2 bullet lists
- [ ] At least 1 numbered list
- [ ] At least 1 blockquote (Pro Tip or testimonial)
- [ ] CTA at the end in correct format

### 5. BRAND VOICE
- [ ] Direct, confident tone (not wishy-washy)
- [ ] No corporate speak ("leverage," "synergize," "best-in-class")
- [ ] Uses brand phrases from BRAND_REFERENCE.md where appropriate
- [ ] Technical but accessible explanations

### 6. CONTENT QUALITY
- [ ] 1500-2000 words (check word count)
- [ ] Short paragraphs (2-4 sentences max)
- [ ] Statistics have sources/links
- [ ] No filler content

## Output Format

### VALIDATION RESULT: [PASS / FAIL]

**Score: X/6 categories passed**

### Issues Found:
1. [Category]: [Specific issue and how to fix]
...

If FAIL, list the specific fixes required before publishing.
```

### Handling Validation Results

**If PASS:** Proceed to publish.

**If FAIL:**
1. Review the specific issues found
2. Fix each issue in the blog post
3. Re-run validation
4. Repeat until PASS

---

## EXACT FORMAT TO USE

```markdown
---
title: 'Your Unique Title Here'
description: 'Meta description 150-160 chars with primary keyword'
pubDate: 'Jan 24 2026'
heroImage: '../../assets/blog/<slug>.png'
---

<div class="key-takeaways">
<div class="key-takeaways-title">
<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
Key Takeaways
</div>

- First key insight the reader will learn
- Second important takeaway from the article
- Third actionable point they can implement
- Fourth benefit or conclusion

</div>

[Introduction paragraphs here - NO heading, just start writing. 2-3 short paragraphs that hook the reader and establish what they'll learn.]

## First H2 Section Title

[Content with short paragraphs, 2-4 sentences each]

**Bold text for emphasis** on key terms.

Bullet lists for features/benefits:

- **Bold lead-in** - explanation of the point
- **Another point** - with supporting detail
- **Third item** - keeping it scannable

## Second H2 Section

Tables for comparisons:

| Column 1 | Column 2 | Column 3 |
| -------- | -------- | -------- |
| Data | Data | Data |

### H3 Subheading If Needed

Numbered lists for steps/processes:

1. **First step** - with explanation
2. **Second step** - with detail
3. **Third step** - completing the process

> **Pro Tip:** Use blockquotes for callouts, tips, or important advice that should stand out.

## Include Charts When Data Helps

![chart-description](../../assets/blog/slug-chart-name.png)

## Conclusion

[Summarize key points in 2-3 paragraphs. End with CTA matching BRAND_REFERENCE.md format.]
```

---

## CRITICAL RULES

### Content Rules
1. **Key Takeaways HTML must be EXACT** - Copy the div structure exactly as shown
2. **Hero image is REQUIRED** - Generate with image_generator.py or use placeholder
3. **Short paragraphs** - 2-4 sentences MAX. White space is your friend.
4. **1500-2000 words** - Substantial but not bloated

### Link Rules (CRITICAL)
5. **NO fake external links** - Only use URLs verified by research agents
6. **NO broken internal links** - Check what exists first
7. **When in doubt, don't link** - Say "Research shows..." or "Industry data indicates..."
8. **CTA link format:** matches BRAND_REFERENCE.md

### Formatting Requirements
9. **MUST include:**
   - 1+ comparison table
   - 2-3 bullet lists
   - 1 numbered list
   - 1-2 blockquotes (pro tip or testimonial)
   - Bold key terms throughout
   - Charts when data visualization helps

---

## Quick Commands

```bash
# Refresh ideas
python3 title_extractor.py

# Rescrape competitors
python3 sitemap_scraper.py

# Generate image for a post
python3 image_generator.py --title "Title" --slug "slug" --keywords "kw1" "kw2"

# Generate a chart
python3 -c "from chart_generator import bar_chart; print(bar_chart({...}, 'Title', 'slug', 'chart-name')['markdown'])"

# View top ideas
cat data/enriched/top_content_ideas.csv
```
