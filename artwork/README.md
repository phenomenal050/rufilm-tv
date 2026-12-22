# RuFilmTV — TV artwork catalog

Separate artwork branch. This is a **research index**, not a live image provider. The catalog covers the 33 shows checked during the December 2026 audit. Links and dimensions describe candidates only; rights and the suitability of the images have not been confirmed.

## Files and formats

- `catalog.json`: title, channel, aliases, 3 artwork slots, candidate source, observed dimensions, permission status.
- `images/<id>/poster.webp`: portrait 2:3; minimum 720 × 1080.
- `images/<id>/landscape.webp`: horizontal 16:9; minimum 1280 × 720; preferred 1920 × 1080.
- `images/<id>/backdrop.webp`: distinct full-screen background; minimum 1920 × 1080, preferably 3840 × 2160.

Image paths in `expected_path` are planned paths, not existing files. No externally sourced images are committed. Add only original or authorized files; record license/provenance and set the `asset` field to a verified relative path when ready. Review-only URLs must not be used by the app as image URLs or downloaded automatically. Media-Guide TV's terms: https://media-guide.tv/terms .

## Integration contract

Normalize case and punctuation, including ё/е, and strip episode date / number after identifying a program. Resolve titles by exact normalized title or alias and check the channel when available. Do not use fuzzy cross-channel matches automatically. The application must ignore candidates with null asset and use existing TMDB/TVMaze and catalog fallback. Poster, landscape and backdrop are independent slots: never stretch a portrait into a backdrop. Cache authorized artwork asynchronously and independently from UI rendering. On failure, use the existing catalog fallback.

The Gallery app, APK build, main and beta branches are unchanged.
