# hexbyte

The website for Hexbyte Labs, served at [hexbytelabs.com](https://hexbytelabs.com).

It is one static page with no build step and no dependencies. Everything in `public/` is served as is.

```bash
python3 -m http.server --directory public   # http://localhost:8000
```

To host it on Laravel Forge, create a static site from this repo with `/public` as the web directory.

This repo used to hold the orc, util and ink Claude Code plugins. They are in the git history up to commit `07b05c8`.
