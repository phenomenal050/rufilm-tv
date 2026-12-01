# RuFilmTV Native TV — UI specification

Status: implementation baseline for `experiment/native-tv`.
This document is a design/engineering contract, not a claim that the native UI is already implemented.

## Product direction

Build a genuinely native Android TV interface inspired by selected concept 7:
- charcoal / near-black background;
- restrained violet accent;
- clean typography and generous spacing;
- compact navigation;
- poster cards as the primary content surface;
- no oversized hero/background poster;
- no "Continue watching" row until reliable playback-position persistence exists.

Preserve the existing RuFilmTV 4.0.0 product structure and playback behavior. Do not replace the existing stable app or change `main`, `beta`, or `experiment/mpv-beta79`.

## Primary navigation

The native shell must expose these six destinations, in this order:
1. Главная
2. Фильмы
3. Сериалы
4. Мультфильмы
5. ТВ
6. Трейлеры

Search and Settings remain accessible as utility actions and must not displace these six destinations.

## Existing 4.0.0 navigation and live site mapping

The exported 4.0.0 `MainActivity.java` confirms the six current destinations and routes:
- Главная → `/`
- Фильмы → `/films`
- Сериалы → `/serials`
- Мультфильмы → `/cartoon`
- ТВ → `/tv-show`
- Трейлеры → `/trailers`

The current app already has these six labels in its native navigation bar, while the page content itself is rendered in a WebView. The native migration must preserve the routes and replace the content presentation incrementally.

The live `/films` and `/all-video` pages expose the original site filter groups. The category group includes the content types (films, series, cartoons, TV programmes and trailers); country, genre and year groups provide real linked values. `/all-video` is the site's all-content listing. Preserve the site's actual link destinations/selection semantics rather than inventing local filter IDs.

## Catalog filter model

For catalog destinations that support the filters, preserve the original site's concepts:
- Все видео
- Категории
- Страна
- Жанры
- Год

Filters should be compact chips / dropdown panels, navigable with Android TV D-pad. The selected values must be visible, removable/resettable, and applied to the actual catalog query/data source. Do not show filter controls that are not backed by a working source query.

The filter UI must support:
- opening a filter;
- moving through available values with D-pad;
- selecting one or more values according to the source's actual semantics;
- applying / clearing selections;
- preserving the current catalog destination while filters are changed.

Exact filter value lists and single-/multi-select behavior must be taken from the existing RuFilmTV/site implementation, not guessed.

## Screen behavior

### Главная
- compact top bar with RuFilmTV identity, search and settings;
- visible entry points to the six primary destinations;
- curated poster rows only when their data source is verified;
- no fake "Continue watching" or invented progress bars;
- no large background/hero poster.

### Фильмы / Сериалы / Мультфильмы
- poster grid/list optimized for 10-foot viewing;
- catalog filters described above where supported;
- clear loading, empty and error states;
- D-pad focus must remain visible and predictable.

### ТВ
- preserve the existing TV section's real channel/content behavior;
- do not represent it as a film catalog unless the current source does so.

### Трейлеры
- preserve the existing trailer destination and its real content behavior;
- playback handoff must be verified before wiring it to the native player.

## TV interaction requirements

- D-pad Up/Down/Left/Right and Select must work throughout the shell.
- Back returns from filter panels/details to the previous logical screen.
- Focus is restored to the invoking card/control after returning.
- Focus indicator must be obvious at viewing distance and must not rely on color alone.
- No touch-only interaction is required.
- Layout must be tested at common Android TV resolutions and on API 30 devices.

## Architecture and migration constraints

1. Keep the current 4.0.0 implementation available as the compatibility baseline.
2. Add native screens incrementally; do not remove the existing WebView/player path until equivalent behavior is proven.
3. Keep provider/site extraction separate from UI:
   - catalog/provider adapters;
   - normalized content models;
   - native UI presentation;
   - playback handoff to the already verified player path.
4. Do not hardcode demo titles as production catalog data.
5. Do not infer playback progress from launch history.
6. Keep the existing Media3, OK.ru, AllohaTV, ad-filter, updater and settings behavior intact.
7. Each migration step must build and pass targeted checks before proceeding.

## Immediate implementation sequence

1. Inspect the exact archived Android source used by the current build workflow and identify the real MainActivity, manifest, Gradle configuration, existing navigation and catalog/filter implementation.
2. Map the original six destinations and five filter concepts to concrete source methods/endpoints and document their behavior.
3. Add the native shell alongside the old entry path, initially behind a controlled development entry point.
4. Implement one catalog screen with real source data and working D-pad filters.
5. Verify navigation, source data, TV behavior and playback handoff.
6. Only then migrate the remaining destinations.

## Explicitly not included in the first UI pass

- Continue watching / resume position.
- Fake ratings, popularity, recommendations or progress.
- New provider integrations.
- Removal of existing screens or playback code.
- Changes to stable release branches.
