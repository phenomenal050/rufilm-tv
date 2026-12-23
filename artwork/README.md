# RuFilmTV — private artwork catalog

41 TV programs, 123 user-supplied images from RuFilmTV-Artwork.zip. WebP, source aspect preserved, no artificial enlargement. The archive is not published publicly and image rights have not been independently verified.

- `catalog.json` maps titles and aliases to three independent relative artwork paths.
- `images/<id>/poster.webp` (target 2:3, 720 × 1080 minimum)
- `images/<id>/landscape.webp` (target 16:9, 1280 × 720 minimum)
- `images/<id>/backdrop.webp` (target 16:9, 1920 × 1080 minimum)

All paths are actual files. All observed sizes and SHA-256 hashes are recorded. 28 images are below the source minimum, 35 have an aspect ratio more than 2.5% away from their target. Do not stretch; use fit/contain for posters or controlled crop for banners/backdrops. Flag low-resolution backgrounds rather than falsely upscaling. Use strict title/alias plus channel matching, never arbitrary fuzzy matches. Ignore old review-only candidate URLs. Private library only; not a public CDN. App code, player and stable branches unchanged.
