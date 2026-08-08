#!/usr/bin/env python3
"""
Convert a plain text file into a Branchlore chapter HTML page.

Usage:
  python3 new_chapter.py story.txt --title "The Return" --part "Part One: The Invading Branches" --slug "1-16-the-return"

Or for a standalone story (not part of the trilogy):
  python3 new_chapter.py story.txt --title "The Wandmaker's Daughter" --part "Standalone" --slug "wandmakers-daughter"

The text file should be plain paragraphs separated by blank lines.
Lines that are only "---" or "***" become scene breaks.
Lines starting with " (smart quotes) or " are treated as dialogue.
"""

import argparse
import math
import os
import re

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} — The Branchlore</title>
  <meta name="description" content="{description}">
  <link rel="stylesheet" href="../css/style.css">
</head>
<body>
  <nav class="site-nav">
    <a href="../index.html" class="nav-brand">The Branchlore</a>
    <button class="nav-toggle" onclick="document.querySelector('.nav-links').classList.toggle('open')" aria-label="Menu">☰</button>
    <ul class="nav-links">
      <li><a href="../index.html">Home</a></li>
      <li><a href="../universe.html">Universe</a></li>
      <li><a href="../read.html" class="active">Read</a></li>
      <li><a href="../lore.html">Lore</a></li>
      <li><a href="../about.html">About</a></li>
    </ul>
  </nav>

  <div class="reading-header">
    <div class="reading-part">{part}</div>
    <h1 class="reading-title">{title}</h1>
    <p class="reading-meta">{read_time} min read</p>
  </div>

  <article class="reading-body">
{body}
  </article>

  <nav class="chapter-nav">
    <span></span>
    <a href="../read.html">All chapters</a>
    <span></span>
  </nav>

  <button class="mode-toggle" onclick="document.body.classList.toggle('light-mode')" aria-label="Toggle light mode">☀</button>

  <footer class="site-footer">
    <div class="footer-brand">The Branchlore</div>
    <div class="footer-copy">All stories © Kanchan Ghosh</div>
  </footer>
</body>
</html>"""


def text_to_html(text):
    paragraphs = []
    current = []

    for line in text.split('\n'):
        line = line.strip()
        if not line:
            if current:
                paragraphs.append(' '.join(current))
                current = []
        elif line in ('---', '***', '* * *'):
            if current:
                paragraphs.append(' '.join(current))
                current = []
            paragraphs.append('SCENE_BREAK')
        else:
            current.append(line)

    if current:
        paragraphs.append(' '.join(current))

    html_parts = []
    for p in paragraphs:
        if p == 'SCENE_BREAK':
            html_parts.append('    <p class="scene-break">· · ·</p>')
        else:
            is_dialogue = p.startswith('"') or p.startswith('\u201c')
            cls = ' class="dialogue"' if is_dialogue else ''
            # Convert -- to em dash
            p = p.replace(' -- ', ' — ').replace('--', '—')
            html_parts.append(f'    <p{cls}>{p}</p>')

    return '\n'.join(html_parts)


def main():
    parser = argparse.ArgumentParser(description='Convert text to Branchlore chapter HTML')
    parser.add_argument('input', help='Path to text file')
    parser.add_argument('--title', required=True, help='Chapter/story title')
    parser.add_argument('--part', default='Standalone', help='Part name (e.g. "Part One: The Invading Branches")')
    parser.add_argument('--slug', required=True, help='URL slug (e.g. "1-16-the-return")')
    parser.add_argument('--output', default=None, help='Output directory (default: ../chapters/)')
    args = parser.parse_args()

    with open(args.input, 'r') as f:
        text = f.read()

    body = text_to_html(text)
    words = len(text.split())
    read_time = max(1, math.ceil(words / 230))

    # First sentence for description
    first = text.strip().split('.')[0][:150] if text.strip() else args.title

    html = TEMPLATE.format(
        title=args.title,
        part=args.part,
        description=first,
        read_time=read_time,
        body=body,
    )

    out_dir = args.output or os.path.join(os.path.dirname(__file__), '..', 'chapters')
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f'{args.slug}.html')

    with open(out_path, 'w') as f:
        f.write(html)

    print(f'✓ {out_path} ({read_time} min read, {words} words)')
    print(f'  Add a link to this in read.html or index.html manually.')


if __name__ == '__main__':
    main()
