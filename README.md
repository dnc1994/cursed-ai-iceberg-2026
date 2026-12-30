# The cursed AI iceberg

An iceberg of true, strange things about AI models, as of December 2026. After [The Cursed Computer Iceberg Meme](https://suricrasia.online/iceberg/) by Blackle Mori.

A static page with no build step and no dependencies.

- `public/index.html`: the page. Entries live in the `tiers` array as `[label, link, explanation, style]`, where style is optional (`m` for code, `i` for italic).
- `public/t0.jpg` to `t8.jpg`: one background slice per tier.
- `render.py`: draws the slices. Needs `numpy scipy pillow`; run it from the repo root.

## Run locally

    python3 -m http.server -d public

## Deploy on Cloudflare

- **Workers**: connect the repo, leave the build command empty and use `npx wrangler deploy`. `wrangler.jsonc` points at `public/`.
- **Pages**: connect the repo, leave the build command empty and set the output directory to `public`.
