# Stores

One file per store, named `<store>.json`. Copy `_template.json` to start.

`products` lists product slugs from `../products/`. Policies are short drafts
here; the live versions belong in the store platform itself.

Never put passwords, API keys or tokens in these files. Platform access goes
through the store's own connector (for example Shopify via AnythingMCP).
