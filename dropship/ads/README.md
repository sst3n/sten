# Ads

Static ad creatives. Each ad is a small HTML file that is rendered to a PNG.

```
ads/
  templates/          starting points, one per format
  <product-slug>/     the ads for one product (HTML + rendered PNGs)
  render.mjs          HTML → PNG renderer
```

Each HTML file declares its size in a meta tag:

```html
<meta name="ad-size" content="1080x1080">
```

| Template | Size | Use |
| --- | --- | --- |
| `square.html` | 1080×1080 | Feed posts (Instagram, Facebook) |
| `story.html` | 1080×1920 | Stories, Reels and TikTok covers |
| `pin.html` | 1000×1500 | Pinterest |

## Render

```bash
node dropship/ads/render.mjs example-product
```

This writes a `.png` next to every `.html` in `ads/example-product/`. Run it
with no argument to render every product folder.

Name the files after what they test, for example `square-pain-hook.html` or
`story-discount-offer.html`, so the results are easy to compare.
