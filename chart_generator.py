#!/usr/bin/env python3
"""
SEO Heist - Chart Generator
Generates beautiful, on-brand charts for blog posts.

EDIT the COLORS dict to match your brand palette.
EDIT BLOG_ASSETS_DIR (or set the BLOG_ASSETS_DIR env var) to point at your
blog's image folder.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path
from typing import Optional
import json

# Output directory
CHARTS_DIR = Path(__file__).parent / "generated_charts"

# EDIT THIS — where your blog publisher expects chart images.
# Default matches image_generator.py so images and charts land in the same place.
BLOG_ASSETS_DIR = Path(
    os.environ.get(
        "BLOG_ASSETS_DIR",
        str(Path(__file__).parent.parent / "my-astro-blog" / "src" / "assets" / "blog"),
    )
)

# Brand colors
COLORS = {
    'bg': '#0a0a0b',
    'bg_card': '#18181b',
    'primary': '#3B82F6',
    'secondary': '#06B6D4',
    'accent': '#8B5CF6',
    'success': '#10B981',
    'warning': '#F59E0B',
    'danger': '#EF4444',
    'text': '#EDEDED',
    'text_muted': '#A1A1AA',
    'border': '#27272a',
    'grid': '#27272a',
}

# Color palette for multiple data series
PALETTE = [
    '#3B82F6',  # blue
    '#06B6D4',  # cyan
    '#8B5CF6',  # purple
    '#10B981',  # green
    '#F59E0B',  # amber
    '#EF4444',  # red
    '#EC4899',  # pink
]


def setup_brand_style():
    """Configure matplotlib with brand styling (edit COLORS above to customize)."""
    plt.rcParams.update({
        # Figure
        'figure.facecolor': COLORS['bg'],
        'figure.edgecolor': COLORS['bg'],
        'figure.figsize': (10, 6),
        'figure.dpi': 150,

        # Axes
        'axes.facecolor': COLORS['bg'],
        'axes.edgecolor': COLORS['border'],
        'axes.labelcolor': COLORS['text'],
        'axes.titlecolor': COLORS['text'],
        'axes.titlesize': 16,
        'axes.titleweight': 'bold',
        'axes.labelsize': 12,
        'axes.spines.top': False,
        'axes.spines.right': False,

        # Grid
        'axes.grid': True,
        'grid.color': COLORS['grid'],
        'grid.alpha': 0.3,
        'grid.linestyle': '--',

        # Ticks
        'xtick.color': COLORS['text_muted'],
        'ytick.color': COLORS['text_muted'],
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,

        # Legend
        'legend.facecolor': COLORS['bg_card'],
        'legend.edgecolor': COLORS['border'],
        'legend.fontsize': 10,
        'legend.labelcolor': COLORS['text'],

        # Text
        'text.color': COLORS['text'],
        'font.family': 'sans-serif',
        'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],

        # Saving
        'savefig.facecolor': COLORS['bg'],
        'savefig.edgecolor': COLORS['bg'],
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.3,
    })


def save_chart(fig, slug: str, chart_name: str) -> dict:
    """Save chart to both local and blog directories."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    BLOG_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{slug}-{chart_name}.png"

    # Save locally
    local_path = CHARTS_DIR / filename
    fig.savefig(local_path, dpi=150)

    # Save to blog assets
    blog_path = BLOG_ASSETS_DIR / filename
    fig.savefig(blog_path, dpi=150)

    plt.close(fig)

    return {
        'local_path': str(local_path),
        'blog_path': str(blog_path),
        'markdown': f'![{chart_name}](../../assets/blog/{filename})',
    }


def bar_chart(
    data: dict[str, float],
    title: str,
    slug: str,
    chart_name: str = "bar-chart",
    xlabel: str = "",
    ylabel: str = "",
    horizontal: bool = False,
    show_values: bool = True,
    color: Optional[str] = None,
) -> dict:
    """
    Create a beautiful bar chart.

    Args:
        data: Dict of {label: value}
        title: Chart title
        slug: Blog post slug (for filename)
        chart_name: Name for this specific chart
        xlabel: X-axis label
        ylabel: Y-axis label
        horizontal: If True, create horizontal bar chart
        show_values: If True, show values on bars
        color: Bar color (defaults to primary blue)

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots()

    labels = list(data.keys())
    values = list(data.values())
    bar_color = color or COLORS['primary']

    if horizontal:
        bars = ax.barh(labels, values, color=bar_color, height=0.6)
        ax.set_xlabel(ylabel)  # Swapped for horizontal
        ax.set_ylabel(xlabel)
        if show_values:
            for bar, val in zip(bars, values):
                ax.text(val + max(values) * 0.02, bar.get_y() + bar.get_height()/2,
                       f'{val:,.0f}' if isinstance(val, (int, float)) and val > 100 else f'{val}',
                       va='center', color=COLORS['text'], fontsize=10)
    else:
        bars = ax.bar(labels, values, color=bar_color, width=0.6)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        if show_values:
            for bar, val in zip(bars, values):
                ax.text(bar.get_x() + bar.get_width()/2, val + max(values) * 0.02,
                       f'{val:,.0f}' if isinstance(val, (int, float)) and val > 100 else f'{val}',
                       ha='center', color=COLORS['text'], fontsize=10)

    ax.set_title(title, pad=20)

    # Style the spines
    ax.spines['bottom'].set_color(COLORS['border'])
    ax.spines['left'].set_color(COLORS['border'])

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def grouped_bar_chart(
    data: dict[str, dict[str, float]],
    title: str,
    slug: str,
    chart_name: str = "grouped-bar-chart",
    xlabel: str = "",
    ylabel: str = "",
) -> dict:
    """
    Create a grouped bar chart for comparisons.

    Args:
        data: Dict of {group: {category: value}}
              e.g., {"AI Agent": {"Speed": 95, "Cost": 80}, "Human": {"Speed": 60, "Cost": 40}}
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots()

    groups = list(data.keys())
    categories = list(data[groups[0]].keys())
    n_groups = len(groups)
    n_categories = len(categories)

    x = np.arange(n_categories)
    width = 0.8 / n_groups

    for i, group in enumerate(groups):
        values = [data[group][cat] for cat in categories]
        offset = (i - n_groups/2 + 0.5) * width
        bars = ax.bar(x + offset, values, width, label=group, color=PALETTE[i % len(PALETTE)])

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend(loc='upper right')

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def line_chart(
    data: dict[str, list[float]],
    x_labels: list[str],
    title: str,
    slug: str,
    chart_name: str = "line-chart",
    xlabel: str = "",
    ylabel: str = "",
    show_points: bool = True,
) -> dict:
    """
    Create a line chart for trends over time.

    Args:
        data: Dict of {series_name: [values]}
        x_labels: Labels for x-axis
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots()

    x = np.arange(len(x_labels))

    for i, (name, values) in enumerate(data.items()):
        color = PALETTE[i % len(PALETTE)]
        ax.plot(x, values, color=color, linewidth=2.5, label=name)
        if show_points:
            ax.scatter(x, values, color=color, s=50, zorder=5)

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title, pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(x_labels)

    if len(data) > 1:
        ax.legend(loc='upper left')

    # Add subtle gradient fill under lines
    for i, (name, values) in enumerate(data.items()):
        color = PALETTE[i % len(PALETTE)]
        ax.fill_between(x, values, alpha=0.1, color=color)

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def pie_chart(
    data: dict[str, float],
    title: str,
    slug: str,
    chart_name: str = "pie-chart",
    show_percentages: bool = True,
) -> dict:
    """
    Create a pie/donut chart.

    Args:
        data: Dict of {label: value}
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart
        show_percentages: Show percentage labels

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots()

    labels = list(data.keys())
    values = list(data.values())
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(values))]

    # Create donut chart (more modern look)
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colors,
        autopct='%1.0f%%' if show_percentages else '',
        startangle=90,
        wedgeprops={'width': 0.6, 'edgecolor': COLORS['bg'], 'linewidth': 2},
        textprops={'color': COLORS['text'], 'fontsize': 11},
    )

    # Style percentage labels
    for autotext in autotexts:
        autotext.set_color(COLORS['text'])
        autotext.set_fontweight('bold')

    ax.set_title(title, pad=20, fontsize=16, fontweight='bold')

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def comparison_chart(
    items: list[dict],
    title: str,
    slug: str,
    chart_name: str = "comparison-chart",
) -> dict:
    """
    Create a visual comparison chart (like a feature matrix).

    Args:
        items: List of dicts with 'name', 'score', and optional 'subtitle'
               e.g., [{"name": "AI Agent", "score": 95, "subtitle": "24/7 availability"}]
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots(figsize=(10, max(4, len(items) * 0.8)))

    names = [item['name'] for item in items]
    scores = [item['score'] for item in items]
    subtitles = [item.get('subtitle', '') for item in items]

    # Sort by score descending
    sorted_data = sorted(zip(names, scores, subtitles), key=lambda x: x[1], reverse=True)
    names, scores, subtitles = zip(*sorted_data)

    y_pos = np.arange(len(names))

    # Create gradient colors based on score
    colors = [COLORS['primary'] if s >= 70 else COLORS['secondary'] if s >= 50 else COLORS['text_muted']
              for s in scores]

    bars = ax.barh(y_pos, scores, color=colors, height=0.6)

    # Add score labels
    for bar, score in zip(bars, scores):
        ax.text(score + 2, bar.get_y() + bar.get_height()/2,
               f'{score}%', va='center', color=COLORS['text'], fontweight='bold')

    ax.set_yticks(y_pos)
    ax.set_yticklabels(names)
    ax.set_xlim(0, 110)
    ax.set_xlabel('Score')
    ax.set_title(title, pad=20)

    # Add subtitles
    for i, (name, subtitle) in enumerate(zip(names, subtitles)):
        if subtitle:
            ax.text(-2, i, subtitle, ha='right', va='center',
                   color=COLORS['text_muted'], fontsize=9)

    ax.invert_yaxis()

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def funnel_chart(
    stages: list[tuple[str, float]],
    title: str,
    slug: str,
    chart_name: str = "funnel-chart",
) -> dict:
    """
    Create a funnel chart for conversion/process visualization.

    Args:
        stages: List of (stage_name, value) tuples, ordered top to bottom
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    fig, ax = plt.subplots(figsize=(10, 6))

    n_stages = len(stages)
    max_val = stages[0][1]

    for i, (name, value) in enumerate(stages):
        # Calculate width as proportion of max
        width = value / max_val

        # Calculate positions
        left = (1 - width) / 2
        bottom = 1 - (i + 1) / n_stages
        height = 0.9 / n_stages

        # Color gradient from primary to secondary
        color_ratio = i / (n_stages - 1) if n_stages > 1 else 0
        color = PALETTE[i % len(PALETTE)]

        # Draw bar
        rect = mpatches.FancyBboxPatch(
            (left, bottom), width, height,
            boxstyle="round,pad=0.01,rounding_size=0.02",
            facecolor=color, edgecolor=COLORS['bg'], linewidth=2
        )
        ax.add_patch(rect)

        # Add label
        ax.text(0.5, bottom + height/2, f'{name}\n{value:,.0f}',
               ha='center', va='center', color='white', fontweight='bold', fontsize=11)

    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_title(title, pad=20)
    ax.axis('off')

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


def stat_highlight(
    stats: list[dict],
    title: str,
    slug: str,
    chart_name: str = "stats",
) -> dict:
    """
    Create a stat highlight graphic (big numbers with labels).

    Args:
        stats: List of dicts with 'value', 'label', and optional 'sublabel'
               e.g., [{"value": "95%", "label": "Customer Satisfaction", "sublabel": "+12% vs last year"}]
        title: Chart title
        slug: Blog post slug
        chart_name: Name for this chart

    Returns:
        Dict with file paths and markdown
    """
    setup_brand_style()

    n_stats = len(stats)
    fig, axes = plt.subplots(1, n_stats, figsize=(4 * n_stats, 3))

    if n_stats == 1:
        axes = [axes]

    for i, (ax, stat) in enumerate(zip(axes, stats)):
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)

        # Big value
        ax.text(0.5, 0.55, stat['value'], ha='center', va='center',
               fontsize=36, fontweight='bold', color=PALETTE[i % len(PALETTE)])

        # Label
        ax.text(0.5, 0.25, stat['label'], ha='center', va='center',
               fontsize=12, color=COLORS['text'])

        # Sublabel
        if stat.get('sublabel'):
            ax.text(0.5, 0.1, stat['sublabel'], ha='center', va='center',
                   fontsize=10, color=COLORS['text_muted'])

        ax.axis('off')

    fig.suptitle(title, fontsize=16, fontweight='bold', y=1.02)

    plt.tight_layout()

    return save_chart(fig, slug, chart_name)


# Example usage and testing
if __name__ == "__main__":
    slug = "test-charts"

    print("Generating test charts...")

    # Bar chart
    result = bar_chart(
        data={"AI Agent": 95, "Human Rep": 65, "IVR System": 40, "Voicemail": 20},
        title="Lead Response Rate by Channel",
        slug=slug,
        chart_name="response-rate",
        ylabel="Response Rate (%)",
    )
    print(f"Bar chart: {result['markdown']}")

    # Grouped bar
    result = grouped_bar_chart(
        data={
            "AI Agent": {"Speed": 95, "Cost Efficiency": 85, "Availability": 100, "Consistency": 98},
            "Human Rep": {"Speed": 60, "Cost Efficiency": 40, "Availability": 45, "Consistency": 70},
        },
        title="AI Agent vs Human Representative",
        slug=slug,
        chart_name="ai-vs-human",
        ylabel="Score",
    )
    print(f"Grouped bar: {result['markdown']}")

    # Line chart
    result = line_chart(
        data={
            "With AI": [100, 250, 480, 720, 950],
            "Without AI": [100, 130, 165, 200, 240],
        },
        x_labels=["Month 1", "Month 2", "Month 3", "Month 4", "Month 5"],
        title="Lead Conversion Growth",
        slug=slug,
        chart_name="growth",
        ylabel="Conversions",
    )
    print(f"Line chart: {result['markdown']}")

    # Pie chart
    result = pie_chart(
        data={"Qualified Leads": 45, "Appointments Booked": 30, "Follow-up Needed": 15, "Not Interested": 10},
        title="Lead Outcome Distribution",
        slug=slug,
        chart_name="outcomes",
    )
    print(f"Pie chart: {result['markdown']}")

    # Funnel chart
    result = funnel_chart(
        stages=[
            ("Calls Made", 1000),
            ("Answered", 450),
            ("Qualified", 270),
            ("Appointment Set", 135),
            ("Closed Deal", 54),
        ],
        title="Outbound Sales Funnel",
        slug=slug,
        chart_name="funnel",
    )
    print(f"Funnel chart: {result['markdown']}")

    # Stats highlight
    result = stat_highlight(
        stats=[
            {"value": "95%", "label": "Answer Rate", "sublabel": "vs 23% industry avg"},
            {"value": "< 1min", "label": "Response Time", "sublabel": "24/7 availability"},
            {"value": "3.2x", "label": "ROI", "sublabel": "within 90 days"},
        ],
        title="AI Voice Agent Performance",
        slug=slug,
        chart_name="performance-stats",
    )
    print(f"Stats: {result['markdown']}")

    print("\nAll test charts generated!")
