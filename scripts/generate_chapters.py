#!/usr/bin/env python3
"""
Parse The Channel of Power markdown (from pandoc) and generate individual chapter HTML files.
Also generates read.html (chapter listing page).
"""

import re
import os
import math

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{chapter_title} — {part_name} — The Branchlore</title>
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
    <div class="reading-part">{part_label}</div>
    <h1 class="reading-title">{chapter_title}</h1>
    <p class="reading-meta">{read_time} min read</p>
  </div>

  <article class="reading-body">
{body_html}
  </article>

  <nav class="chapter-nav">
    {prev_link}
    <a href="../read.html">All chapters</a>
    {next_link}
  </nav>

  <button class="mode-toggle" onclick="document.body.classList.toggle('light-mode')" aria-label="Toggle light mode">☀</button>

  <footer class="site-footer">
    <div class="footer-brand">The Branchlore</div>
    <div class="footer-copy">All stories © Kanchan Ghosh</div>
  </footer>
</body>
</html>"""


def slugify(text):
    text = text.lower().strip()
    text = re.sub(r'[^a-z0-9\s-]', '', text)
    text = re.sub(r'[\s]+', '-', text)
    return text


def estimate_read_time(text):
    words = len(text.split())
    return max(1, math.ceil(words / 230))


def get_first_sentence(text):
    text = text.strip()
    m = re.match(r'^(.+?[.!?])\s', text)
    if m:
        return m.group(1)[:150]
    return text[:150]


def parse_chapters(md_text):
    """Parse the markdown into parts and chapters."""
    parts = []
    current_part = None
    current_chapter = None

    lines = md_text.split('\n')
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        # Skip author info at the top
        if line.startswith('**Kanchan') or line.startswith('[**') or line == '**Leeds**' or line == '**THE CHANNEL OF POWER**':
            i += 1
            continue

        # Detect Part headings (format: **Part One: Name**)
        part_match = re.match(r'\*\*Part\s+(One|Two|Three):\s*(.+?)\*\*', line)
        if part_match:
            part_num = {'One': 1, 'Two': 2, 'Three': 3}[part_match.group(1)]
            part_name = part_match.group(2).strip()
            current_part = {
                'num': part_num,
                'name': part_name,
                'label': f"Part {part_match.group(1)}: {part_name}",
                'chapters': []
            }
            parts.append(current_part)
            i += 1
            continue

        # Detect "End of Part" markers — use them to set up the NEXT part
        end_match = re.match(r'\*\*End of Part (One|Two|Three)', line)
        if end_match:
            ended = {'One': 1, 'Two': 2, 'Three': 3}[end_match.group(1)]
            # Pre-create next part based on known structure
            if ended == 1:
                current_part = {
                    'num': 2, 'name': 'Sand Castle in the Sand',
                    'label': 'Part Two: Sand Castle in the Sand', 'chapters': []
                }
                parts.append(current_part)
            elif ended == 2:
                current_part = {
                    'num': 3, 'name': 'The Seal of Love',
                    'label': 'Part Three: The Seal of Love', 'chapters': []
                }
                parts.append(current_part)
            i += 1
            continue

        # Detect standalone "Part 2" or "Part 3" markers (skip them, already handled)
        if re.match(r'^Part\s+\d+\\?$', line):
            i += 1
            continue

        # Detect chapter headings
        ch_match = re.match(r'\*\*Chapter\s+(\d+)\s*---\s*(.+?)\*\*', line)
        if not ch_match:
            ch_match = re.match(r'\*\*(Epilogue)\*\*', line)

        if ch_match:
            # Flush previous chapter's buffer
            if current_chapter is not None and current_chapter.get('_buf'):
                current_chapter['paragraphs'].append(' '.join(current_chapter['_buf']))
                current_chapter['_buf'] = []
            if ch_match.group(1) == 'Epilogue':
                ch_num = 'E'
                ch_title = 'Epilogue'
            else:
                ch_num = int(ch_match.group(1))
                ch_title = ch_match.group(2).strip()

            current_chapter = {
                'num': ch_num,
                'title': ch_title,
                'paragraphs': []
            }
            if current_part:
                current_part['chapters'].append(current_chapter)
            i += 1
            continue

        # Collect paragraph content — join wrapped lines, split on blank lines
        if current_chapter is not None:
            if line:
                # Clean up escaped quotes and markdown artifacts
                line = line.replace("\\'", "'")
                line = line.replace("\\\"", '"')
                line = re.sub(r'\\$', '', line)  # trailing backslashes
                # Append to current paragraph buffer
                if not hasattr(current_chapter, '_buf'):
                    current_chapter['_buf'] = []
                current_chapter['_buf'].append(line)
            else:
                # Blank line = end of paragraph
                if hasattr(current_chapter, '_buf') and current_chapter.get('_buf'):
                    current_chapter['paragraphs'].append(' '.join(current_chapter['_buf']))
                    current_chapter['_buf'] = []

        i += 1

    return parts


def para_to_html(text):
    """Convert a paragraph of markdown to HTML."""
    # Check if it's dialogue (starts with a quote)
    is_dialogue = text.startswith('"') or text.startswith('"')

    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    # Italic
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # Em dashes
    text = text.replace('---', '—')

    css_class = ' class="dialogue"' if is_dialogue else ''
    return f'    <p{css_class}>{text}</p>'


def generate_files(parts, output_dir):
    """Generate all chapter HTML files and the read.html listing."""
    os.makedirs(output_dir, exist_ok=True)

    all_chapters = []  # flat list for prev/next nav

    for part in parts:
        for ch in part['chapters']:
            ch_num_str = 'epilogue' if ch['num'] == 'E' else f"{ch['num']:02d}"
            slug = f"{part['num']}-{ch_num_str}-{slugify(ch['title'])}"
            filename = f"{slug}.html"

            all_chapters.append({
                'part': part,
                'chapter': ch,
                'slug': slug,
                'filename': filename,
                'text': '\n'.join(ch['paragraphs']),
                'read_time': estimate_read_time('\n'.join(ch['paragraphs'])),
                'first_sentence': get_first_sentence('\n'.join(ch['paragraphs']))
            })

    # Generate chapter HTML files
    for idx, entry in enumerate(all_chapters):
        body_html = '\n'.join(para_to_html(p) for p in entry['chapter']['paragraphs'])

        ch = entry['chapter']
        if ch['num'] == 'E':
            ch_label = "Epilogue"
        else:
            ch_label = f"Chapter {ch['num']}"

        prev_link = ''
        next_link = ''
        if idx > 0:
            prev_link = f'<a href="{all_chapters[idx-1]["filename"]}">← {all_chapters[idx-1]["chapter"]["title"]}</a>'
        else:
            prev_link = '<span></span>'

        if idx < len(all_chapters) - 1:
            next_link = f'<a href="{all_chapters[idx+1]["filename"]}">{all_chapters[idx+1]["chapter"]["title"]} →</a>'
        else:
            next_link = '<span></span>'

        html = TEMPLATE.format(
            chapter_title=f"{ch_label} — {ch['title']}" if ch['num'] != 'E' else ch['title'],
            part_name=entry['part']['label'],
            part_label=entry['part']['label'],
            description=entry['first_sentence'],
            read_time=entry['read_time'],
            body_html=body_html,
            prev_link=prev_link,
            next_link=next_link,
        )

        filepath = os.path.join(output_dir, entry['filename'])
        with open(filepath, 'w') as f:
            f.write(html)
        print(f"  ✓ {entry['filename']} ({entry['read_time']} min)")

    # Generate read.html
    generate_read_html(parts, all_chapters, os.path.dirname(output_dir))

    print(f"\n  {len(all_chapters)} chapters generated.")
    return all_chapters


def generate_read_html(parts, all_chapters, site_dir):
    """Generate the read.html chapter listing page."""
    parts_html = []

    for part in parts:
        part_id = f"part-{'one' if part['num']==1 else 'two' if part['num']==2 else 'three'}"
        chapters_html = []

        for entry in all_chapters:
            if entry['part']['num'] != part['num']:
                continue
            ch = entry['chapter']
            if ch['num'] == 'E':
                label = "Epilogue"
            else:
                label = f"Chapter {ch['num']} — {ch['title']}"

            chapters_html.append(f"""      <li class="chapter-item">
        <a href="chapters/{entry['filename']}" class="chapter-link">
          <span class="chapter-name">{label}</span>
          <span class="chapter-time">{entry['read_time']} min</span>
        </a>
      </li>""")

        part_word = {1: 'One', 2: 'Two', 3: 'Three'}[part['num']]
        total_time = sum(e['read_time'] for e in all_chapters if e['part']['num'] == part['num'])

        parts_html.append(f"""    <div class="part-group" id="{part_id}">
      <h2 class="part-title">Part {part_word}: {part['name']}</h2>
      <p class="part-subtitle">{len([e for e in all_chapters if e['part']['num']==part['num']])} chapters · {total_time} min total</p>
      <ul class="chapter-list">
{chr(10).join(chapters_html)}
      </ul>
    </div>""")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Read — The Branchlore</title>
  <meta name="description" content="Read The Channel of Power — all chapters, all three parts.">
  <link rel="stylesheet" href="css/style.css">
</head>
<body>
  <nav class="site-nav">
    <a href="index.html" class="nav-brand">The Branchlore</a>
    <button class="nav-toggle" onclick="document.querySelector('.nav-links').classList.toggle('open')" aria-label="Menu">☰</button>
    <ul class="nav-links">
      <li><a href="index.html">Home</a></li>
      <li><a href="universe.html">Universe</a></li>
      <li><a href="read.html" class="active">Read</a></li>
      <li><a href="lore.html">Lore</a></li>
      <li><a href="about.html">About</a></li>
    </ul>
  </nav>

  <div class="reading-header">
    <div class="reading-part">The Channel of Power</div>
    <h1 class="reading-title">Read</h1>
    <p class="reading-meta">The complete trilogy</p>
  </div>

  <section class="section-narrow">
{chr(10).join(parts_html)}
  </section>

  <footer class="site-footer">
    <div class="footer-brand">The Branchlore</div>
    <div class="footer-copy">All stories © Kanchan Ghosh</div>
  </footer>
</body>
</html>"""

    filepath = os.path.join(site_dir, 'read.html')
    with open(filepath, 'w') as f:
        f.write(html)
    print(f"  ✓ read.html")


if __name__ == '__main__':
    import subprocess
    # Convert docx to markdown
    result = subprocess.run(
        ['pandoc', '-t', 'markdown', '/mnt/user-data/uploads/THE_CHANNEL_OF_POWER.docx'],
        capture_output=True, text=True
    )
    md_text = result.stdout

    parts = parse_chapters(md_text)
    print(f"Found {len(parts)} parts:")
    for p in parts:
        print(f"  Part {p['num']}: {p['name']} ({len(p['chapters'])} chapters)")

    print("\nGenerating chapters...")
    generate_files(parts, '/home/claude/branchlore/chapters')
