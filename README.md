# hexbyte

The website for Hexbyte Labs, for [hexbytelabs.com](https://hexbytelabs.com). It is a portfolio: a homepage, an About page with the Hexbyte brand sheet, and a case study for each product.

It is plain HTML, CSS and a little JavaScript, with no build step and no dependencies. Everything in `public/` is served as is.

```bash
python3 -m http.server --directory public   # http://localhost:8000
```

To host it on Laravel Forge, create a static site from this repo with `/public` as the web directory.

## Files

- `index.html`, `about/`, `work/fibermade/` and `work/novelize/` are the pages.
- `site.css` styles every page. `brand-sheet.css` styles the Hexbyte brand sheet on the About page.
- `process.js` draws the winding line on the homepage, `colorways.js` draws the squares in the Fibermade case study, and `copy.js` runs the copy buttons on the brand sheets.
- `logo/` holds the Hexbyte logo files.

## Adding a case study

Copy `work/novelize/`, change the content, and add a theme next to `.nov` in `site.css` with the product's own colors and typefaces. Then add it to "The work" on the homepage and to the "Next" links at the end of the other case studies.

This repo used to hold the orc, util and ink Claude Code plugins. They are in the git history up to commit `07b05c8`.
