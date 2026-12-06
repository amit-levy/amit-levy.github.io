# amitlevy.me

Personal academic site, served by GitHub Pages.

## How the site is built

All content (bio, book, reviews, media, publications, in English, Hebrew,
German and Arabic) lives in one file: `tools/content.json`.

After editing it, rebuild everything with:

    python3 tools/build_site.py

That writes:

- the current design at the site root: `index.html`, `he.html`, `de.html`, `ar.html`
  (styles in `style.css`, behaviour in `site.js`);
- the previous design, kept as a hidden backup, in `classic/`
  (amitlevy.me/classic/, not indexed by search engines, not linked from the site).
  Its page frames are `tools/classic/index.html` and `tools/classic/he.html`;
  German and Arabic are produced from the English frame by `tools/build_lang.py`.

Don't edit the generated `.html` files by hand: the next build overwrites them.
