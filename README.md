# SEO Heist Kit

Automated SEO blog pipeline you can fork, tweak, and run for your own brand.

Scrape competitor sitemaps → extract content ideas → generate AI blog posts with hero images and charts → publish to your Astro blog. Runs on a schedule via GitHub Actions or locally via CLI.

Based on Jake Ward's "SEO Heist" strategy that generated 490K monthly traffic from 1,800 articles.

---

## What You're Forking

```
┌──────────────────────────────────────────────────────────────┐
│  1. SCRAPE     → Pull competitors' sitemaps                  │
│  2. EXTRACT    → Parse titles, keywords, categorize, score   │
│  3. GENERATE   → Claude writes a fresh 1,500–2,000 word post │
│  4. IMAGE      → DALL-E / gpt-image hero image               │
│  5. CHARTS     → Optional matplotlib charts                  │
│  6. PUBLISH    → Drop markdown + assets into your Astro blog │
└──────────────────────────────────────────────────────────────┘
```

You get:

- Python pipeline (`run_heist.py` and friends)
- Two **Claude Code skills** (`skills/seo-heist.md`, `skills/blog-pipeline.md`) to drive the pipeline from the Claude Code CLI
- GitHub Actions workflow that runs the pipeline 2x/day
- `BRAND_REFERENCE.md` template — your positioning doc that makes the generated content sound like *you* instead of AI slop

---

## Quickstart

### 1. Fork / clone

```bash
git clone https://github.com/YOUR_USER/seo-heist.git
cd seo-heist
pip install -r requirements.txt
```

### 2. Tell the kit about your brand

Edit these files in order. Each has comments marking the sections to change.

| File | What to edit |
|---|---|
| `BRAND_REFERENCE.md` | Your positioning doc — who you are, competitors, voice, pricing. Single most important file. |
| `sitemap_scraper.py` | The `COMPETITORS` dict at the top — which sitemaps to mine for ideas. |
| `brand_reference.py` | `BRAND_NAME`, `BRAND_LOGO_DESCRIPTION`, `BRAND_COLORS`, `COMPETITOR_LOGOS` — used for hero images. |
| `content_generator.py` | `BRAND_CONTEXT`, `INTERNAL_LINKS` — used for post content. |
| `title_extractor.py` | `niche_keywords` and `industry_keywords` in `calculate_priority()` — biases the scorer toward your niche. |

### 3. Point it at your Astro blog

The pipeline writes posts and images into your Astro blog directory. Defaults assume a sibling directory called `my-astro-blog/` (so your folder layout is `parent/seo-heist/` + `parent/my-astro-blog/`). Override via env vars if your layout differs:

```bash
export ASTRO_BLOG_DIR=/path/to/your-blog/src/content/blog
export ASTRO_ASSETS_DIR=/path/to/your-blog/src/assets
export BLOG_ASSETS_DIR=/path/to/your-blog/src/assets/blog
```

If you're on WordPress, Ghost, or another platform: the publisher is one file (`astro_publisher.py`). Copy that pattern for your own target and wire it into `run_heist.py`.

### 4. Set API keys

```bash
cp .env.example .env
# then edit .env and fill in your keys
```

Or export them directly:

```bash
export ANTHROPIC_API_KEY=sk-ant-...    # Claude (content generation)
export OPENAI_KEY=sk-...                # OpenAI (hero images)
```

### 5. Run it

```bash
# Full pipeline (scrape + extract + generate + publish)
python run_heist.py --count 3

# Interactive mode (you approve each image and post before publishing)
python run_heist.py --step interactive --count 1

# Individual steps
python run_heist.py --step scrape
python run_heist.py --step extract
python run_heist.py --step generate --count 5
python run_heist.py --step publish --count 5

# Dry run (preview without publishing)
python run_heist.py --count 3 --dry-run
```

---

## Claude Code Skills (Optional but Nice)

The `skills/` folder has two slash-commands for the [Claude Code CLI](https://claude.com/claude-code):

- **`/seo-heist`** — generate a single blog post end-to-end (research → write → image → charts → validate)
- **`/blog-pipeline`** — full pipeline with git commit + push for auto-deploy

Install them:

```bash
./install-skills.sh
```

This symlinks `skills/seo-heist.md` and `skills/blog-pipeline.md` into `~/.claude/commands/`. Now from any Claude Code session you can run `/seo-heist` or `/blog-pipeline 3`.

---

## GitHub Actions (Automation)

The workflow at `.github/workflows/seo-heist.yml` runs the pipeline **twice daily Mon–Sat**. To enable it on your fork:

1. Go to repo → Settings → Secrets and variables → Actions
2. Add these secrets:
   - `CLAUDE_CODE_OAUTH_TOKEN` — get this by running `/install-github-app` in Claude Code (uses your Claude Max subscription)
   - `ANTHROPIC_API_KEY` — if you prefer API-key auth over OAuth
   - `OPENAI_KEY` — for hero image generation

The workflow scrapes, picks a topic, asks Claude Code to write the post against your `BRAND_REFERENCE.md`, and commits the result. If your Astro repo is the same repo, Render/Vercel/Netlify will auto-deploy on push.

---

## File Layout

```
seo-heist/
├── BRAND_REFERENCE.md       # Your positioning doc (EDIT THIS)
├── run_heist.py             # Main orchestrator
├── interactive_heist.py     # Interactive mode with approvals
├── sitemap_scraper.py       # Scrapes competitor sitemaps (EDIT COMPETITORS)
├── title_extractor.py       # Parses titles, scores ideas
├── content_generator.py     # Claude → blog post (EDIT BRAND_CONTEXT)
├── image_generator.py       # OpenAI → hero image
├── chart_generator.py       # matplotlib → SVG/PNG charts
├── brand_reference.py       # Visual brand config for images
├── astro_publisher.py       # Writes markdown into your Astro blog
├── skills/
│   ├── seo-heist.md         # Claude Code skill: /seo-heist
│   └── blog-pipeline.md     # Claude Code skill: /blog-pipeline
├── install-skills.sh        # Symlinks skills into ~/.claude/commands/
├── .github/workflows/
│   └── seo-heist.yml        # Scheduled automation
├── requirements.txt
└── data/                    # Populated on first run (scraped sitemaps, ideas)
    └── enriched/
        └── content_ideas.json
```

---

## Environment Variables

| Variable | Required for | What it is |
|---|---|---|
| `ANTHROPIC_API_KEY` | Content generation | Claude API key |
| `OPENAI_KEY` *or* `OPENAI_API_KEY` | Images | OpenAI API key |
| `CLAUDE_CODE_OAUTH_TOKEN` | GitHub Actions | From `/install-github-app` in Claude Code |
| `ASTRO_BLOG_DIR` | Publishing | Override default Astro `content/blog/` path |
| `ASTRO_ASSETS_DIR` | Publishing | Override default Astro `assets/` path |
| `BLOG_ASSETS_DIR` | Images + charts | Where to write hero images and chart PNGs |
| `BRAND_LOGO_PATH` | Logo-aware images | Path to your brand logo PNG (GPT-4V uses it as a reference) |

---

## How the Priority Scorer Works

`title_extractor.py` scores every scraped URL so the most valuable topics are generated first. The default scorer gives points for:

- AI/automation keywords (`+10`)
- Business/pricing keywords (`+5`)
- Comparison keywords — `vs`, `alternative`, `best` (`+10`)
- How-to keywords (`+8`)
- Recent posts (`+5` to `+10`)

To bias toward *your* niche, edit `niche_keywords` and `industry_keywords` in `calculate_priority()`. Add the terms your buyers search for.

---

## Tips

- **Write `BRAND_REFERENCE.md` like an opinionated human.** Generic = generic content. The more specific your positioning, the better the output.
- **Start in interactive mode.** Run `python run_heist.py --step interactive --count 1` a few times before turning on the automation. You'll catch prompt issues fast.
- **Scrape competitors who rank for your keywords.** Sitemap URLs go in `COMPETITORS`.
- **Don't be afraid to trim the kit.** Delete files you don't use. Change the scorer. Swap the publisher.

---

## Credit

Inspired by Jake Ward's [SEO Heist](https://x.com/jakezward/status/1710485913464029634) strategy and extended with Claude + DALL-E for fully automated generation.

Licensed MIT — fork it, sell it, change it, ship it.
