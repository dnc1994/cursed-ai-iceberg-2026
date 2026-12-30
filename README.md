# The cursed AI iceberg

An iceberg of true, strange things about AI models, as of December 2026. After [The Cursed Computer Iceberg Meme](https://suricrasia.online/iceberg/) by Blackle Mori.

A static page with no build step and no dependencies.

- `public/index.html`: the page. Entries live in the `tiers` array as `[label, link, explanation, style]`, where style is optional (`m` for code, `i` for italic).
- `public/t0.jpg` to `t8.jpg`: one background slice per tier.
- `render.py`: draws the slices. Needs `numpy scipy pillow`; run it from the repo root.

## Suggest an entry

Pull requests are welcome: new entries, better links, corrections, or arguments that something sits at the wrong depth.

Add a line to the right tier in the `tiers` array in `public/index.html`:

    ['label on the iceberg','https://link-to-the-source','One sentence on what it is and why it is strange.'],

- It should be true, and the link should back it up. Prefer the original paper, post or report over coverage of it.
- Keep the label short and a little cryptic. The explanation does the explaining.
- Depth is about how few people know it, not how important it is.
- For arXiv and Wikipedia, use the `X('2502.17424')` and `W('Page_title')` helpers.

## Run locally

    python3 -m http.server -d public

## Deploy on Cloudflare

- **Workers**: connect the repo, leave the build command empty and use `npx wrangler deploy`. `wrangler.jsonc` points at `public/`.
- **Pages**: connect the repo, leave the build command empty and set the output directory to `public`.
