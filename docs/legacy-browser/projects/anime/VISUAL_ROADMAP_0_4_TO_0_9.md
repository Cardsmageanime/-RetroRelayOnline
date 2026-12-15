# Anime Edition — Visual Design Roadmap (0.4–0.9)

**Updated December 8, 2026.** Retro Relay Anime Browser is a separate Windows product within this same repository. Its development source ZIP is prepared in the ChatGPT development conversation; the installer still needs Windows validation. Gaming Edition remains unchanged.

## 0.4 Alpha — Visual foundation and early Theme Studio (source ready, Windows test pending)

Based on Anime Edition 0.3.4 Visual Repair. New tested implementation:

- 30 named anime-theme presets spanning the 1990s–2020s, including **Tenchi Muyo!** (featured/default), Naruto, Dragon Ball Z, Bleach, Demon Slayer, Rosario + Vampire, and Toonami-era favorites
- Custom **Anime Theme Studio** picker filtering by title, decade and genre
- One-click **Random Theme** 🎲 button that avoids the current preset
- Immediate color styling of the browser's toolbar, tabs, sidebar, dialogs, and custom homepage; original palette interpretations only
- Personal PNG/JPEG/WebP wallpaper selection (limited size), saved choice, removal option; settings persist independently of Gaming Edition
- Existing seasonal poster and release-date galleries plus Watch/Shop images and icons preserved
- Python source syntax checks pass and **38/38 unit tests pass locally**; Windows GUI and installer are not yet verified

Development ZIP: `RetroRelayAnimeBrowser_0_4_Theme_Foundation.zip` in the conversation. Extract to `C:\RRAnimeBrowser04`; run `Build_Anime_Alpha.ps1`, manually verify, then run `Build_Anime_Installer.ps1`. Side-by-side 0.4 test installer identity: `RetroRelayAnimeBrowser.VisualAlpha04`. Installer `RetroRelayAnimeBrowser-Setup-0.4.0-alpha.exe` is not yet compiled or released. The theme chooser is an **early 0.5 feature preview**, not a completed 0.5 release.

## Planned editions

| Version | Workstream | Acceptance goal |
|---|---|---|
| **0.4** | Anime-distinct UI foundation, poster and provider imagery reliability | Visually distinct homepage/sidebar, functioning existing galleries |
| **0.5** | Full anime themes and one-click switching | Searchable, saved themes; random; local wallpapers; regional preferences |
| **0.6** | 1990s–2026 title coverage, genres, Toonami-era discovery | Search/filter catalog by year and genre without trying to pre-download every title |
| **0.7** | High-res cover art, media detail view, caching | Accurate art, licensing-aware media, graceful fallback, performant layout |
| **0.8** | Personalization and accessibility | Adjustable font sizes, layout density, icons, contrast, keyboard navigation |
| **0.9** | Windows beta stabilization | Installer, profile migration, isolated app identity, security, regressions, US/Japan testing |

## Naming and licensing policy

Anime titles in a preset are **identifiers for fan-style color palettes**, not licensed themes. The application does not bundle copyrighted character images or logos. Users may select their own legally usable wallpapers. Any distribution of official key art, screenshots, characters or logo assets as included themes requires appropriate permissions or licenses, even if the browser is free. Affiliate partnerships and sponsorships can be commercial uses. Do not claim authorization by anime studios or official distributors. AniList usage must comply with its published API terms; do not hoard or bulk-mirror its catalog. No promise can be made that every anime ever produced is in an automatically updated library.

Regional planning: user wants **US and Japan** selections for titles from the early 1990s to **2026**. The theme library may show the series' period and anime country of origin, but region-specific streaming rights require provider information and cannot be presumed.
