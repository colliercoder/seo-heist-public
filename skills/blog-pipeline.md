# Blog Pipeline - Full SEO Content to Deploy

End-to-end blog content pipeline: research → write → validate → commit → deploy.

ARGUMENTS: Topic or keyword to write about (optional — will pick from ideas if not provided)

---

## What This Does

Chains together the full blog workflow:
1. Pick topic (from SEO research or user input)
2. Run `/seo-heist` to generate the post
3. Validate the content
4. Commit to your blog repo
5. Push to trigger auto-deploy

---

## Prerequisites

Before running this skill:
- `BRAND_REFERENCE.md` is filled out with your brand's positioning
- `sitemap_scraper.py` `COMPETITORS` dict has competitor sitemaps
- `ANTHROPIC_API_KEY` and `OPENAI_KEY` are set
- Your blog repo path is configured (via `ASTRO_BLOG_DIR` env var or in `astro_publisher.py`)

If any of these are missing, stop and tell the user.

---

## Process

### Step 1: Pick Topic

If user provided a topic via ARGUMENTS, use that.

Otherwise, check available content ideas:
```bash
cat data/enriched/top_content_ideas.csv 2>/dev/null || python3 title_extractor.py
```

Also check what's already published to avoid duplicates:
```bash
ls "$ASTRO_BLOG_DIR" 2>/dev/null || ls ../my-astro-blog/src/content/blog/
```

Present top 3-5 ideas to user and let them pick.

### Step 2: Generate Content

Run the `/seo-heist` skill for the selected topic. This handles:
- Reading `BRAND_REFERENCE.md`
- Parallel research with 3 sub-agents
- Writing 1500-2000 word article
- Generating charts (if data helps)
- Generating hero image
- Saving to the blog content directory
- Running the validation agent

### Step 3: Preview Locally

```bash
cd "$(dirname "$ASTRO_BLOG_DIR")/../.."  # Up to your blog repo root
npm run dev
# Preview at http://localhost:4321/blog/<slug>
```

Tell the user to check the preview. If they want changes, make them.

### Step 4: Commit to Repository

```bash
cd "$(dirname "$ASTRO_BLOG_DIR")/../.."  # Up to your blog repo root

git add src/content/blog/<slug>.md
git add src/assets/blog/<slug>*.png 2>/dev/null

git commit -m "blog: Add <title>

SEO-optimized blog post targeting <primary keyword>.
Generated via blog pipeline."
```

### Step 5: Push to Deploy

```bash
git push origin main
```

If your blog is on Render/Vercel/Netlify, it will auto-deploy on push.

### Step 6: Post-Deploy Verification

Tell the user:

```markdown
## Blog Post Published

**Title:** <title>
**URL:** https://your-domain.com/blog/<slug>
**Status:** Deploying (auto-deploy on push)

### Verify After Deploy:
- [ ] Visit the post URL
- [ ] Check hero image renders correctly
- [ ] Check charts render (if any)
- [ ] Check internal links work
- [ ] Check CTA button works
- [ ] Verify on mobile

### SEO Checklist:
- [ ] Title under 60 characters
- [ ] Meta description 150-160 characters
- [ ] Primary keyword in first paragraph
- [ ] Brand mentioned in first 2-3 paragraphs
- [ ] At least 1 comparison table
- [ ] CTA links to your brand's domain
```

---

## Batch Mode

To generate multiple posts:

```
/blog-pipeline 3
```

This will:
1. Pick 3 topics from content ideas
2. Generate all 3 sequentially
3. Commit all together
4. Push once for single deploy

---

## Quick Reference

| Step | Time | Tool |
|------|------|------|
| Pick topic | 30 sec | Content ideas CSV |
| Research | Parallel agents | WebSearch, WebFetch |
| Write content | Sequential | Main agent |
| Generate image | 30 sec | image_generator.py |
| Validate | Sub-agent | Validation prompt |
| Commit + push | 10 sec | Git |
| Deploy | Auto | Your host (Render/Vercel/Netlify) |
