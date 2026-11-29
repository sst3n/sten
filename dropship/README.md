# Dropshipping workspace

This folder holds the dropshipping store. Everything is plain files, so it can
be versioned and edited in a Claude session.

| Folder | What goes in it |
| --- | --- |
| [`products/`](products/) | One JSON file per product: supplier, costs, price, copy, status |
| [`stores/`](stores/) | One JSON file per store: platform, policies, which products it sells |
| [`ads/`](ads/) | Static ad creatives as HTML, rendered to PNG with `ads/render.mjs` |

## Flow

1. Add a product: copy `products/_template.json` to `products/<slug>.json`.
2. Attach it to a store by adding the slug to `products` in `stores/<store>.json`.
3. Make ads: copy files from `ads/templates/` into `ads/<slug>/` and edit the text.
4. Render the ads to PNG: `node dropship/ads/render.mjs <slug>`.
5. Post them organically (Metricool) or upload them to Ads Manager, then record
   the results in the product's `ads` list.
