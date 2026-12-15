# Retro Relay Anime Browser — Anime Edition

**Current development status (November 28, 2026):** 0.2 Alpha EXE and installer successfully built and registered on Windows 10; 0.3 Alpha visual gallery source ZIP prepared for testing. The Anime browser is separate from Gaming Edition in the same GitHub repository.

## 0.2 Alpha — Windows installation confirmed

- Windows automated tests: **9/9 passed**.
- PyInstaller compiled RetroRelayAnimeBrowser.exe and Inno Setup compiled RetroRelayAnimeBrowser-Setup-0.2.0-alpha.exe.
- Windows registered Retro Relay Anime Browser 0.2 Alpha (0.2.0-alpha) in C:\Program Files\Retro Relay Anime Browser\.
- Gaming Edition Preview 2 and Preview 3 installations remained separately registered.
- **Manual in-app GUI validation and public GitHub Releases upload are not yet confirmed.**

## 0.4.1 Alpha — Illustrated backgrounds and US/Japan studio directory (December 8, 2026)

0.4.1 fixes a key 0.4 limitation: themes previously applied mainly color palettes, with no artwork visible unless a user selected a local wallpaper. The new **0.4.1 source package** adds original illustrated scenery for all 30 presets, automatically visible behind the browser's Anime Home page. User-provided personal wallpapers remain available.

Added separate visual directories for **Japanese anime studios**, **Japanese manga/anime publishers**, **United States anime distributors**, and **US manga publishers**. Each appears on the homepage, sidebar and discovery dialog and links to official websites. These are curated company directories, not an exhaustive or live anime database.

- 41/41 Python unit tests passed and Python syntax validation passed in the packaging environment.
- Source ZIP: `RetroRelayAnimeBrowser_0_4_1_Backgrounds_Studios.zip` in development conversation.
- Windows EXE, GUI artwork, studio links, and Inno Setup installer **still require testing**.
- Suggested Windows workspace: `C:\RRAnimeBrowser041`. The configured installer is `RetroRelayAnimeBrowser-Setup-0.4.1-alpha.exe` with the Anime 0.4 installation identity, not Gaming Edition.
- Original scenic backgrounds are bundled in code. The package does **not** bundle copyrighted character artwork or official anime wallpapers; people can choose their own legally usable images.

[Reference: Shueisha](https://www.shueisha.co.jp/en/), [Studio Pierrot](https://en.pierrot.jp/), [Kyoto Animation](https://www.kyotoanimation.co.jp/en/), [MAPPA](https://www.mappa.co.jp/en/), [VIZ Media](https://www.viz.com/).

---

## 0.4–0.9 visual customization roadmap (December 8, 2026)

The [0.4–0.9 Visual Roadmap](VISUAL_ROADMAP_0_4_TO_0_9.md) is now available. The **0.4 development source ZIP** includes an early 0.5 Anime Theme Studio preview: 30 named color presets (Tenchi Muyo! featured), searchable themes by decade/genre, one-click random, and a personal wallpaper selector. **38/38 local unit tests passed**, but Windows GUI/installer testing and a public release remain pending. The other 0.5–0.9 deliverables are roadmap work, not released features. No copyrighted character artwork is bundled in the theme presets.

---

## 0.3.4 Alpha — Visual image reliability repair (November 28, 2026)

The 0.3.3 Windows application still displayed missing imagery for some official Watch/Shop providers. A 0.3.4 development source ZIP was prepared in the development conversation; **not yet Windows-tested or published in Releases**.

- Provider metadata now accepts publicly hosted HTTPS image CDN assets advertised by the actual official site, rather than rejecting all images not on the store's own hostname. Private/local/IP hosts, unsafe URLs and redirects are blocked; image responses must have supported content types and stay within data-size limits.
- Every Watch, Figures, Clothing and DVD/Blu-ray card has an immediately rendered **category-styled visual fallback** carrying the actual company name; it is not a made-up product photo.
- If a main preview image fails, the app attempts an advertised official-site icon before falling back to favicon.ico.
- Existing anime seasonal poster and date listings, sidebar/home company links, browser import and settings are retained.
- **32/32 local pure-Python tests pass**, and Python syntax validation passed; real Windows image downloads, Qt GUI and installer remain to be tested.

Windows setup: extract `RetroRelayAnimeBrowser_0_3_4_Visual_Repair.zip` into `C:\RRAnimeBrowser034` then run `Build_Anime_Alpha.ps1`, launch `dist\RetroRelayAnimeBrowser.exe`, verify all visual categories, and only then run `Build_Anime_Installer.ps1`. Installer filename: `RetroRelayAnimeBrowser-Setup-0.3.4-alpha.exe`. This stays on the Anime 0.3 install lineage and does not change Gaming Edition. No public release is claimed.

---
## 0.3.3 Alpha — Company Icons in Home, Sidebar and Watch/Shop Cards (November 28, 2026)

Development package: `RetroRelayAnimeBrowser_0_3_3_Company_Icons.zip` is available in the development conversation (not uploaded as repo source or a release).

- **Homepage:** small company website icons immediately next to the brand names. All listed stores and streaming providers have an icon position, with readable initials badge as fallback.
- **Sidebar:** expanded from a short provider list to all 13 Watch/Shop destinations, plus Anime Calendar. Official-domain favicon requests update the icons when available; initials remain when blocked.
- **Watch/Shop cards:** an icon next to each company name, separate from the larger preview image.
- Keeps the existing Spring 2027 anime posters, 0.3.1 metadata fallback, and 0.3.2 provider cards.
- Icon downloads limited to the provider's own HTTPS host; no third-party logo proxy or claim of licensing/affiliation. Not every site exposes a working favicon.
- **28/28 local unit tests passed**, and Python syntax compilation passed. **Windows GUI and installer validation pending.**

### Windows validation

Extract the downloadable ZIP to `C:\RRAnimeBrowser033`; run `Build_Anime_Alpha.ps1`; then launch `dist\RetroRelayAnimeBrowser.exe` to verify logo rendering beside all names, Sidebar and Watch/Shop cards. The 0.3.3 Inno Setup script outputs `RetroRelayAnimeBrowser-Setup-0.3.3-alpha.exe` and retains the separate VisualAlpha03 app identity for update-in-place of that branch. Do not install until the EXE passes UI checks. No public 0.3.3 release has been published.

---

## 0.3.2 Alpha — Official Watch & Shop Visual Gallery Repair (November 28, 2026)

User feedback: Spring 2027 anime poster images and upcoming title information are now visible; however the Watch, Figures, Clothing and DVD/Blu-ray tabs remained text-only or apparently blank. **This is a 0.3 repair, not the 0.4 milestone.**

A new source ZIP `RetroRelayAnimeBrowser_0_3_2_Provider_Galleries.zip` is supplied in the development conversation. Its changes:

- Separate card galleries for **Watch legally**, **Figures & Japan imports**, **Clothing & merchandise**, and **DVD / Blu-ray / 4K**.
- Best-effort preview images from each listed official website's publicly advertised metadata (`og:image`), falling back to its official favicon or a nonblank branded placeholder.
- Separate actionable cards that open the official provider website, not duplicates of the seasonal anime gallery.
- HTTPS same-provider-host checks and bounded downloads; no automatic scraping of product galleries or third-party CDNs.
- Spring 2027 seasonal posters, release metadata, AniList/Jikan fallback, search and bookmarks remain intact.
- **24/24 local tests passed** and Python syntax validation passed.
- **Windows image connectivity, GUI and installer are still unverified**. Do not claim every retailer product photo is available: per-product photo feeds require authorized integrations.

Windows QA: extract ZIP to `C:\RRAnimeBrowser032`, run `Build_Anime_Alpha.ps1`, start `dist\RetroRelayAnimeBrowser.exe`, open Anime Calendar and inspect all four provider tabs. After GUI checks, run `Build_Anime_Installer.ps1` to create `RetroRelayAnimeBrowser-Setup-0.3.2-alpha.exe`, using the existing Anime 0.3 app identity (not the Gaming Edition AppId). Neither 0.3.2 source nor a public installer release has been uploaded to GitHub; this is milestone documentation only.

---
## 0.3.1 Alpha — Catalog and Image Repair (November 28, 2026)

The user reports that the 0.3 Windows application installs and opens, but shows **no anime artwork and no upcoming title/date listings**. Keep this under the 0.3 milestone, not 0.4.

A complete 0.3.1 repair source ZIP was prepared in the development conversation. Changes:

- Load Fall 2026 listings automatically when Anime Calendar opens; shortcut to Spring 2027.
- Try the AniList GraphQL API first and Jikan's unofficial MyAnimeList-derived seasonal API as fallback if AniList fails or returns no titles.
- Permit known AniList artwork CDN hosts plus Jikan-provided `cdn.myanimelist.net` image URLs.
- Render release dates accurately, including year/month when available and explicit TBA for unknown date parts.
- Expose source title counts and meaningful HTTP/network errors rather than a silent empty catalog.
- Retain 12-at-a-time card loading, detail posters, separate Anime Edition profile and all Gaming Edition installations.
- Versioned development installer `RetroRelayAnimeBrowser-Setup-0.3.1-alpha.exe` retains the 0.3 app identity for an in-place 0.3-only update.
- **19/19 tests passed locally and Python modules compiled**; Windows runtime API/image behavior and packaged installer are not yet verified.

**Testing:** Extract `RetroRelayAnimeBrowser_0_3_1_Catalog_Image_Repair.zip` to `C:\RRAnimeBrowser031`, run `Build_Anime_Alpha.ps1`, test the `dist\RetroRelayAnimeBrowser.exe` gallery and inspect source/error messages, then build `Build_Anime_Installer.ps1` after confirming GUI behavior. Jikan and AniList availability and image rights cannot be guaranteed; no artwork has been bundled. No public 0.3.1 release has been published.

---
## 0.3 Alpha — Visual Anime Update integrated into development source

- Seasonal AniList query now includes official catalog cover and banner metadata.
- Visual 3-column poster gallery; cards display artwork/title/release/format.
- Larger selected-poster detail view, description, AniList details link.
- Batch loading (12 cards per step); async image requests and bounded 60 MiB cache.
- Restricts artwork requests to known AniList CDN HTTPS hosts, limits decoded image payload and provides missing-image placeholders.
- Existing anime-only browser functions and bookmark/search settings retained.
- **14/14 development unit tests pass**, Python syntax validation passes.
- Windows build and manual GUI tests are **still pending for 0.3**. Source ZIP: RetroRelayAnimeBrowser_0_3_Visual_Update.zip supplied in the development conversation; no GitHub binary release is claimed.

### Test 0.3 on Windows

1. Extract the new ZIP to C:\RRAnimeBrowser03.
2. Run Build_Anime_Alpha.ps1 in that directory with PowerShell.
3. Start dist\RetroRelayAnimeBrowser.exe and check image gallery, link handling, provider settings and independence from Gaming Edition.
4. After manual testing, run Build_Anime_Installer.ps1; the installer is version 0.3.0-alpha with a new side-by-side development installation identity.

Close 0.2 Alpha before launching 0.3, since the two Anime alpha builds share an Anime-specific settings/profile namespace. The Gaming browser uses a separate profile.

---

## Earlier planning notes

**Status (November 28, 2026): 0.2 Alpha source milestone prepared; Windows EXE and installer still require build and GUI testing.** Gaming Edition remains unchanged.

This is a **separate anime-only QtWebEngine application** under the same repository, not another feature embedded in Gaming Edition.

## 0.1 Alpha starter — implemented locally

- Independent application name, Qt Settings namespace, WebEngine profile, cache and bookmarks from Gaming Edition
- Dedicated anime homepage, tabs, navigation, search, anime sidebar and Anime Calendar action
- On-demand seasonal AniList metadata with Spring 2027 selected; official streaming, Japanese figures/clothing, and Blu-ray retailer directories
- Local-only bookmarks import from user-selected HTML and compatible Chromium JSON, with confirmation and duplicate checks
- No Twitch, Kick, indie-gaming dashboard, or gaming edition installation changes
- Python syntax check passed; **5/5 alpha unit tests passed locally** (not a Windows GUI test)
- Download the generated `RetroRelayAnimeBrowser_0_1_Alpha_Starter.zip` from the development conversation to build on Windows. The source is not yet published in this repo as runnable code.

## 0.2 Alpha — current development milestone (November 28, 2026)

A separate **0.2 Alpha development ZIP** has been prepared for Windows testing. It builds on the 0.1 anime-only application and adds:

- User-selectable search provider (DuckDuckGo or Brave Search) saved in Anime Edition's own settings
- Dedicated Inno Setup 7 installer script using a distinct Anime Edition AppId, x64 installation mode, independent shortcuts and uninstall entry
- Build-time safeguard requiring developer confirmation that the standalone EXE was manually tested before compiling the installer
- Nine passing local unit tests (five original + four new) and Python syntax validation

**Verification status:** Windows EXE and installer have **not yet been built or manually tested in this milestone**. The package is not a public release; it has not been uploaded to GitHub Releases. The local development ZIP contains source, tests and build scripts, and should be extracted to `C:\RRAnimeBrowser02` to protect the 0.1 workspace. Run `Build_Anime_Alpha.ps1` in the new folder, test the EXE, then run `Build_Anime_Installer.ps1`. Preserve Gaming Edition and its installed profiles.

## Windows development procedure

1. Extract the provided ZIP into `C:\RRAnimeBrowser`.
2. Run `powershell -NoProfile -ExecutionPolicy Bypass -File "C:\RRAnimeBrowser\Build_Anime_Alpha.ps1"`.
3. If the tests and PyInstaller succeed, launch `C:\RRAnimeBrowser\dist\RetroRelayAnimeBrowser.exe`.
4. Verify the window, tabs, all sidebar links, Spring 2027 refresh (including error handling), and bookmarks import.
5. Build a distinct Anime Edition installer **only after** Windows testing. Do not replace the Gaming Edition installer.

## Feature boundaries

Anime 0.1 is a proof-of-concept browser edition. Streaming links and shops are third-party destinations, not affiliated or guaranteed inventory feeds. Anime dates can be tentative. Manga, notifications, watchlists, richer privacy settings, and DVD/merchandise announcement feeds remain future development.

VPN remains a 2027 evaluation. Security review, browser-engine updates and clean Windows testing are needed before broad distribution.

## Repository release naming

Use `anime-v0.1.0-alpha` (future release tag), `RetroRelayAnimeBrowser.exe` and `RetroRelayAnimeBrowser-Setup-0.1.0-alpha.exe`, without renaming or removing existing Gaming Edition releases.
