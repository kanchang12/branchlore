# The Branchlore

Static site for GitHub Pages.

## Structure

```
index.html        — Home page
universe.html     — World, characters, magic system
read.html         — Chapter listing
lore.html         — Blog/world-building posts
about.html        — About the author
css/style.css     — All styles
images/hero.png   — Hero image
chapters/         — Individual chapter HTML files
scripts/          — Tools for adding new content
```

## Adding a new chapter

1. Write your chapter as a plain text file (paragraphs separated by blank lines)
2. Run:
   ```
   python3 scripts/new_chapter.py my-chapter.txt \
     --title "The Storm" \
     --part "Part One: The Invading Branches" \
     --slug "1-01-the-storm"
   ```
3. Add a link to it in `read.html`
4. Push to GitHub

## Hosting on GitHub Pages

1. Create a repo (e.g. `thebranchlore`)
2. Push this folder to the `main` branch
3. Go to Settings → Pages → Source: Deploy from branch → `main` / `root`
4. Your site is live at `https://yourusername.github.io/thebranchlore`
5. Optional: point a custom domain (thebranchlore.com) via Settings → Pages → Custom domain
